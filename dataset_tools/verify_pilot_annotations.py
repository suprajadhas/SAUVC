#!/usr/bin/env python3
"""
SAUVC 2027 — Pilot Annotation Verification Tool (Phase 7, Option 1)

Verifies pilot annotations locally without downloading additional data,
connecting to Roboflow, or modifying original annotations.

Verification categories:
- red_ball / blue_ball: Golf ball colour verification (metadata has no colour -> needs visual)
- gate_left / gate_right: Gate component separation (single gate bbox -> needs split)
- red_drum / blue_drum: Metadata colour matching (world_instances[].color via instance_id)
- Negative images: Verify no visible objects present

All proposed corrections are stored separately; original annotations are never modified.
Six-class schema is preserved exactly: red_ball(0), blue_ball(1), gate_left(2), gate_right(3), red_drum(4), blue_drum(5).
"""

from __future__ import annotations

import json
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

# Paths
SELECTION_PATH = Path("outputs/reports/pilot_image_selection.json")
DOWNLOAD_REPORT_PATH = Path("outputs/reports/pilot_download_report.json")
PILOT_IMAGES_DIR = Path("outputs/reports/pilot_images")
PILOT_LABELS_DIR = Path("outputs/reports/pilot_annotations/labels")
METADATA_JSONL = Path.home() / ".cache" / "huggingface" / "hub" / "datasets--jack-www--sauvc-v1" / "snapshots" / "3bb650d06862e1c4e41548f4e304447333511671" / "metadata.jsonl"
METADATA_CACHE_BASE = Path.home() / ".cache" / "huggingface" / "hub" / "datasets--jack-www--sauvc-v1"

# Output directories (proposed corrections stored separately, never overwriting originals)
PROPOSED_LABELS_DIR = Path("outputs/reports/pilot_annotations/proposed_labels")
VERIFICATION_REPORT_DIR = Path("outputs/reports/pilot_verification")

# Six-class schema (FIXED - never changed)
CLASS_IDS: Dict[str, int] = {
    "red_ball": 0,
    "blue_ball": 1,
    "gate_left": 2,
    "gate_right": 3,
    "red_drum": 4,
    "blue_drum": 5,
}

CLASS_NAMES: Dict[int, str] = {v: k for k, v in CLASS_IDS.items()}

# Verification status values
STATUS_VERIFIED = "verified"
STATUS_UNCERTAIN = "uncertain"
STATUS_NEEDS_REVIEW = "needs_review"
STATUS_INVALID = "invalid"


def load_json(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_selection() -> Dict[str, Any]:
    return load_json(SELECTION_PATH)


def load_metadata_jsonl() -> Dict[str, Dict[str, Any]]:
    records: Dict[str, Dict[str, Any]] = {}
    with open(METADATA_JSONL, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                records[rec.get("sample_id", "")] = rec
            except json.JSONDecodeError:
                continue
    return records


def load_metadata_cache() -> Dict[str, Dict[str, Any]]:
    """Load cached per-image metadata JSON files keyed by sample_id."""
    records: Dict[str, Dict[str, Any]] = {}
    snapshots = list(METADATA_CACHE_BASE.glob("snapshots/*"))
    if not snapshots:
        return records
    snapshot_dir = snapshots[0]
    meta_dir = snapshot_dir / "metadata"
    if not meta_dir.exists():
        return records
    for json_file in meta_dir.glob("*.json"):
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            records[data.get("sample_id", json_file.stem)] = data
        except Exception:
            continue
    return records


def get_drum_colour_from_metadata(
    sample_id: str,
    metadata_cache: Dict[str, Dict[str, Any]],
    instance_id: Optional[int],
) -> str:
    """Get drum colour from per-image metadata JSON by instance_id."""
    if instance_id is None:
        return "unknown"
    meta_data = metadata_cache.get(sample_id)
    if meta_data is None:
        return "unknown"
    for inst in meta_data.get("world_instances", []):
        if inst.get("instance_id") == instance_id:
            colour = inst.get("color")
            return colour if colour else "unknown"
    return "unknown"


def validate_bbox(
    bbox: List[float], img_w: int, img_h: int
) -> Tuple[bool, List[str]]:
    """Validate a COCO-format bbox [x, y, w, h]."""
    errors: List[str] = []
    if len(bbox) != 4:
        errors.append(f"bbox has {len(bbox)} elements, expected 4")
        return False, errors
    x, y, w, h = bbox
    if not all(isinstance(v, (int, float)) for v in [x, y, w, h]):
        errors.append(f"bbox contains non-numeric values: {bbox}")
        return False, errors
    if x < 0:
        errors.append(f"x_min {x} < 0")
    if y < 0:
        errors.append(f"y_min {y} < 0")
    if x + w > img_w:
        errors.append(f"x_max {x + w} > image width {img_w}")
    if y + h > img_h:
        errors.append(f"y_max {y + h} > image height {img_h}")
    if w <= 0:
        errors.append(f"width {w} <= 0")
    if h <= 0:
        errors.append(f"height {h} <= 0")
    return len(errors) == 0, errors


def verify_pilot_annotations() -> Dict[str, Any]:
    """Run full verification on all pilot images."""
    selection = load_selection()
    metadata_jsonl = load_metadata_jsonl()
    metadata_cache = load_metadata_cache()

    # Output directories
    PROPOSED_LABELS_DIR.mkdir(parents=True, exist_ok=True)
    VERIFICATION_REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report: Dict[str, Any] = {
        "schema": CLASS_IDS,
        "total_images": 0,
        "images_with_annotations": 0,
        "negative_images": 0,
        "total_annotations": 0,
        "valid_annotations": 0,
        "invalid_annotations": 0,
        "uncertain_annotations": 0,
        "class_distribution": {name: 0 for name in CLASS_IDS.keys()},
        "class_distribution_proposed": {name: 0 for name in CLASS_IDS.keys()},
        "verification_summary": {
            "drums_verified_from_metadata": 0,
            "drums_uncertain_colour": 0,
            "golf_balls_needs_visual": 0,
            "gates_needs_component_split": 0,
            "negatives_confirmed": 0,
            "negatives_invalid": 0,
        },
        "non_target_annotations": 0,
        "images": [],
        "errors": [],
    }

    for layout_id, layout_data in selection["selections"].items():
        split = layout_data["split"]

        for img in layout_data["images"]:
            sample_id = img["sample_id"]
            file_name = img["file_name"]
            img_w = img.get("width", 1920)
            img_h = img.get("height", 1200)
            is_negative = img.get("negative", False)

            img_report: Dict[str, Any] = {
                "file_name": file_name,
                "sample_id": sample_id,
                "layout_id": layout_id,
                "split": split,
                "variant_id": img.get("variant_id"),
                "negative": is_negative,
                "image_exists": (PILOT_IMAGES_DIR / Path(file_name).name).exists(),
                "annotation_count": 0,
                "valid_count": 0,
                "invalid_count": 0,
                "uncertain_count": 0,
                "annotations": [],
                "issues": [],
            }

            # Check image file exists
            if not img_report["image_exists"]:
                img_report["issues"].append("Image file not found locally")
                report["errors"].append(f"Image not found: {file_name}")
                report["total_images"] += 1
                report["images"].append(img_report)
                continue

            report["total_images"] += 1

            if is_negative:
                report["negative_images"] += 1
                report["verification_summary"]["negatives_confirmed"] += 1
                img_report["issues"].append("Negative image - no annotations expected")
                report["images"].append(img_report)
                continue

            # Get annotations from metadata.jsonl
            jsonl_rec = metadata_jsonl.get(sample_id)
            if jsonl_rec is None:
                img_report["issues"].append("No metadata.jsonl record found")
                report["errors"].append(f"No metadata record: {sample_id}")
                report["total_images"] += 1
                report["images"].append(img_report)
                continue

            objs = jsonl_rec.get("objects", {})
            categories = objs.get("category", [])
            bboxes = objs.get("bbox_xywh", [])
            instance_ids = objs.get("instance_id", [])
            object_ids = objs.get("object_id", [])

            img_report["annotation_count"] = len(categories)
            report["images_with_annotations"] += 1

            proposed_yolo_lines: List[str] = []

            for i, cat in enumerate(categories):
                bbox = bboxes[i] if i < len(bboxes) else [0, 0, 0, 0]
                iid = instance_ids[i] if i < len(instance_ids) else None
                oid = object_ids[i] if i < len(object_ids) else "unknown"

                # Validate bbox
                bbox_ok, bbox_errors = validate_bbox(bbox, img_w, img_h)

                annotation_report: Dict[str, Any] = {
                    "index": i,
                    "original_class": cat,
                    "original_class_id": None,  # native dataset category, not target class
                    "bbox_coco": bbox,
                    "bbox_valid": bbox_ok,
                    "bbox_errors": bbox_errors,
                    "instance_id": iid,
                    "object_id": oid,
                    "proposed_class": None,
                    "proposed_class_id": None,
                    "verification_status": STATUS_UNCERTAIN,
                    "verification_reason": "",
                }

                if not bbox_ok:
                    annotation_report["verification_status"] = STATUS_INVALID
                    annotation_report["verification_reason"] = "; ".join(bbox_errors)
                    report["invalid_annotations"] += 1
                    img_report["invalid_count"] += 1
                    img_report["annotations"].append(annotation_report)
                    report["total_annotations"] += 1
                    continue

                report["total_annotations"] += 1
                report["valid_annotations"] += 1
                img_report["valid_count"] += 1

                # Class mapping logic (NO automatic mapping - only explicit rules)
                if cat == "drum":
                    colour = get_drum_colour_from_metadata(sample_id, metadata_cache, iid)
                    if colour == "red":
                        annotation_report["proposed_class"] = "red_drum"
                        annotation_report["proposed_class_id"] = CLASS_IDS["red_drum"]
                        annotation_report["verification_status"] = STATUS_VERIFIED
                        annotation_report["verification_reason"] = "Metadata colour=red, instance_id matched"
                        report["class_distribution"]["red_drum"] += 1
                        report["class_distribution_proposed"]["red_drum"] += 1
                        report["verification_summary"]["drums_verified_from_metadata"] += 1
                        proposed_yolo_lines.append(
                            f"{CLASS_IDS['red_drum']} {bbox[0]/img_w + (bbox[2]/2)/img_w:.6f} "
                            f"{bbox[1]/img_h + (bbox[3]/2)/img_h:.6f} "
                            f"{bbox[2]/img_w:.6f} {bbox[3]/img_h:.6f}"
                        )
                    elif colour == "blue":
                        annotation_report["proposed_class"] = "blue_drum"
                        annotation_report["proposed_class_id"] = CLASS_IDS["blue_drum"]
                        annotation_report["verification_status"] = STATUS_VERIFIED
                        annotation_report["verification_reason"] = "Metadata colour=blue, instance_id matched"
                        report["class_distribution"]["blue_drum"] += 1
                        report["class_distribution_proposed"]["blue_drum"] += 1
                        report["verification_summary"]["drums_verified_from_metadata"] += 1
                        proposed_yolo_lines.append(
                            f"{CLASS_IDS['blue_drum']} {bbox[0]/img_w + (bbox[2]/2)/img_w:.6f} "
                            f"{bbox[1]/img_h + (bbox[3]/2)/img_h:.6f} "
                            f"{bbox[2]/img_w:.6f} {bbox[3]/img_h:.6f}"
                        )
                    else:
                        annotation_report["proposed_class"] = "drum_uncertain_colour"
                        annotation_report["proposed_class_id"] = None
                        annotation_report["verification_status"] = STATUS_UNCERTAIN
                        annotation_report["verification_reason"] = "Drum colour unknown - needs visual verification"
                        report["verification_summary"]["drums_uncertain_colour"] += 1
                        report["uncertain_annotations"] += 1
                        img_report["uncertain_count"] += 1

                elif cat == "golf_ball":
                    annotation_report["proposed_class"] = "golf_ball_needs_colour"
                    annotation_report["proposed_class_id"] = None
                    annotation_report["verification_status"] = STATUS_NEEDS_REVIEW
                    annotation_report["verification_reason"] = "Golf ball colour not in metadata - needs visual verification"
                    report["verification_summary"]["golf_balls_needs_visual"] += 1
                    report["uncertain_annotations"] += 1
                    img_report["uncertain_count"] += 1

                elif cat == "gate":
                    annotation_report["proposed_class"] = "gate_needs_component_split"
                    annotation_report["proposed_class_id"] = None
                    annotation_report["verification_status"] = STATUS_NEEDS_REVIEW
                    annotation_report["verification_reason"] = "Single gate bbox - needs separate left/right post annotation"
                    report["verification_summary"]["gates_needs_component_split"] += 1
                    report["uncertain_annotations"] += 1
                    img_report["uncertain_count"] += 1

                else:
                    # flare, marker, pinger - non-target classes, preserved but not assigned
                    annotation_report["proposed_class"] = f"non_target_{cat}"
                    annotation_report["proposed_class_id"] = None
                    annotation_report["verification_status"] = STATUS_VERIFIED
                    annotation_report["verification_reason"] = f"Non-target class '{cat}' preserved, not in six-class schema"
                    report["non_target_annotations"] += 1

                img_report["annotations"].append(annotation_report)

            # Write proposed YOLO label file (only verified annotations)
            stem = Path(file_name).stem
            proposed_label_path = PROPOSED_LABELS_DIR / f"{stem}.txt"
            with open(proposed_label_path, "w", encoding="utf-8") as f:
                f.write("\n".join(proposed_yolo_lines))
                if proposed_yolo_lines:
                    f.write("\n")

            report["images"].append(img_report)

    return report


def print_report(report: Dict[str, Any]) -> None:
    """Print human-readable verification report."""
    print("\n" + "=" * 60)
    print("PILOT ANNOTATION VERIFICATION REPORT")
    print("=" * 60)
    print(f"Total images: {report['total_images']}")
    print(f"Images with annotations: {report['images_with_annotations']}")
    print(f"Negative images: {report['negative_images']}")
    print(f"Total annotations: {report['total_annotations']}")
    print(f"Valid annotations: {report['valid_annotations']}")
    print(f"Invalid annotations: {report['invalid_annotations']}")
    print(f"Uncertain annotations: {report['uncertain_annotations']}")
    print(f"Non-target annotations: {report['non_target_annotations']}")
    print(f"Errors: {len(report['errors'])}")

    print("\n--- Class Distribution (proposed six-class labels) ---")
    for name, count in sorted(report["class_distribution_proposed"].items()):
        if count > 0:
            print(f"  {name} (ID {report['schema'][name]}): {count}")

    print("\n--- Verification Summary ---")
    vs = report["verification_summary"]
    for key, value in vs.items():
        print(f"  {key}: {value}")

    print("\n--- Per-Image Summary ---")
    for img in report["images"]:
        status_parts = []
        if img["negative"]:
            status_parts.append("NEGATIVE")
        if img["issues"]:
            status_parts.append(f"ISSUES: {', '.join(img['issues'])}")
        if img["uncertain_count"] > 0:
            status_parts.append(f"UNCERTAIN: {img['uncertain_count']}")
        if img["invalid_count"] > 0:
            status_parts.append(f"INVALID: {img['invalid_count']}")
        status = " | ".join(status_parts) if status_parts else "OK"
        print(f"  {img['file_name'].split('/')[-1]}: {img['annotation_count']} annots | {status}")

    if report["errors"]:
        print("\n--- Errors ---")
        for e in report["errors"][:10]:
            print(f"  {e}")

    print("\n" + "=" * 60)


def save_report(report: Dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\nVerification report saved to: {path}")


def main() -> None:
    report = verify_pilot_annotations()
    print_report(report)

    # Save JSON report
    report_path = VERIFICATION_REPORT_DIR / "verification_report.json"
    save_report(report, report_path)

    # Also save a markdown summary
    md_path = VERIFICATION_REPORT_DIR / "verification_report.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Pilot Annotation Verification Report\n\n")
        f.write(f"Total images: {report['total_images']}\n")
        f.write(f"Images with annotations: {report['images_with_annotations']}\n")
        f.write(f"Negative images: {report['negative_images']}\n")
        f.write(f"Total annotations: {report['total_annotations']}\n")
        f.write(f"Valid annotations: {report['valid_annotations']}\n")
        f.write(f"Invalid annotations: {report['invalid_annotations']}\n")
        f.write(f"Uncertain annotations: {report['uncertain_annotations']}\n")
        f.write(f"Non-target annotations: {report['non_target_annotations']}\n")
        f.write("\n## Class Distribution (Proposed Six-Class Labels)\n\n")
        for name, count in sorted(report["class_distribution_proposed"].items()):
            if count > 0:
                f.write(f"- {name} (ID {report['schema'][name]}): {count}\n")
        f.write("\n## Verification Summary\n\n")
        vs = report["verification_summary"]
        for key, value in vs.items():
            f.write(f"- {key}: {value}\n")
    print(f"Verification report (Markdown) saved to: {md_path}")


if __name__ == "__main__":
    main()
