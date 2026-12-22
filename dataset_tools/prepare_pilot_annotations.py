#!/usr/bin/env python3
"""
Prepare local pilot annotation data for the 70 downloaded images.

Prepares YOLO-format labels with:
- Drums: metadata colour mapping → red_drum (ID 4) or blue_drum (ID 5)
- Golf balls: existing bboxes as candidates, needs visual colour verification
- Gates: existing bboxes as region references, needs component-level annotation
- Negative images: preserved as valid negative samples

All annotations include verification status flags.
Does NOT perform manual visual verification - that requires human review.
"""

from __future__ import annotations

import json
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Set

# Paths
SELECTION_PATH = Path("outputs/reports/pilot_image_selection.json")
DOWNLOAD_REPORT_PATH = Path("outputs/reports/pilot_download_report.json")
PILOT_IMAGES_DIR = Path("outputs/reports/pilot_images")
METADATA_JSONL = Path.home() / ".cache" / "huggingface" / "hub" / "datasets--jack-www--sauvc-v1" / "snapshots" / "3bb650d06862e1c4e41548f4e304447333511671" / "metadata.jsonl"
METADATA_CACHE_BASE = Path.home() / ".cache" / "huggingface" / "hub" / "datasets--jack-www--sauvc-v1"

# Output paths
OUTPUT_DIR = Path("outputs/reports/pilot_annotations")
YOLO_LABELS_DIR = OUTPUT_DIR / "labels"
ANNOTATION_REPORT_PATH = Path("outputs/reports/pilot_annotation_report.json")

# Six-class schema (fixed)
CLASS_IDS: Dict[str, int] = {
    "red_ball": 0,
    "blue_ball": 1,
    "gate_left": 2,
    "gate_right": 3,
    "red_drum": 4,
    "blue_drum": 5,
}


def load_selection() -> Dict[str, Any]:
    """Load the pilot image selection."""
    with open(SELECTION_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_metadata_jsonl() -> Dict[str, Dict[str, Any]]:
    """Load metadata.jsonl records keyed by sample_id."""
    records: Dict[str, Dict[str, Any]] = {}
    with open(METADATA_JSONL, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                sample_id = rec.get("sample_id", "")
                records[sample_id] = rec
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
            sample_id = data.get("sample_id", json_file.stem)
            records[sample_id] = data
        except Exception:
            continue
    return records


def coco_to_yolo_bbox(bbox: List[float], img_w: int, img_h: int) -> List[float]:
    """Convert COCO [x, y, w, h] to YOLO [x_center, y_center, w, h] normalized."""
    x, y, w, h = bbox
    x_center = (x + w / 2.0) / img_w
    y_center = (y + h / 2.0) / img_h
    w_norm = w / img_w
    h_norm = h / img_h
    return [round(x_center, 6), round(y_center, 6), round(w_norm, 6), round(h_norm, 6)]


def get_drum_colour_from_metadata(sample_id: str, metadata_cache: Dict[str, Dict[str, Any]],
                                   instance_id: int) -> str:
    """Get drum colour from per-image metadata JSON by instance_id."""
    meta_data = metadata_cache.get(sample_id)
    if meta_data is None:
        return "unknown"
    for inst in meta_data.get("world_instances", []):
        if inst.get("instance_id") == instance_id:
            colour = inst.get("color")
            return colour if colour else "unknown"
    return "unknown"


def prepare_annotations() -> Dict[str, Any]:
    """Prepare pilot annotations for all 70 images."""
    selection = load_selection()
    metadata_jsonl = load_metadata_jsonl()
    metadata_cache = load_metadata_cache()

    output_dir = OUTPUT_DIR
    yolo_dir = YOLO_LABELS_DIR
    yolo_dir.mkdir(parents=True, exist_ok=True)

    report: Dict[str, Any] = {
        "total_images": 0,
        "successfully_annotated": 0,
        "failed_images": 0,
        "class_distribution": {name: 0 for name in CLASS_IDS.keys()},
        "verification_status": {
            "verified_from_metadata": 0,   # drums with colour from metadata
            "needs_visual_verification": 0, # golf balls, gates needing component split
            "negative_confirmed": 0,
        },
        "images": [],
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
                "annotations": [],
                "verification_notes": [],
            }

            if is_negative:
                # Negative image - no annotations, just preserve
                img_report["verification_notes"].append("Negative image - no objects, preserved as valid negative")
                report["verification_status"]["negative_confirmed"] += 1
                report["images"].append(img_report)
                report["total_images"] += 1
                report["successfully_annotated"] += 1
                continue

            # Get annotations from metadata.jsonl
            jsonl_rec = metadata_jsonl.get(sample_id)
            if jsonl_rec is None:
                img_report["verification_notes"].append("ERROR: No metadata.jsonl record found")
                report["failed_images"] += 1
                report["images"].append(img_report)
                report["total_images"] += 1
                continue

            objs = jsonl_rec.get("objects", {})
            categories = objs.get("category", [])
            bboxes = objs.get("bbox_xywh", [])
            instance_ids = objs.get("instance_id", [])
            object_ids = objs.get("object_id", [])

            yolo_lines: List[str] = []

            for i, cat in enumerate(categories):
                bbox = bboxes[i] if i < len(bboxes) else [0, 0, 0, 0]
                iid = instance_ids[i] if i < len(instance_ids) else None
                oid = object_ids[i] if i < len(object_ids) else "unknown"

                # Convert to YOLO format
                yolo_bbox = coco_to_yolo_bbox(bbox, img_w, img_h)

                if cat == "drum":
                    # Use metadata colour to propose red_drum/blue_drum
                    colour = get_drum_colour_from_metadata(sample_id, metadata_cache, iid)
                    if colour == "red":
                        class_id = CLASS_IDS["red_drum"]
                        class_name = "red_drum"
                        verification = "metadata_colour_verified"
                    elif colour == "blue":
                        class_id = CLASS_IDS["blue_drum"]
                        class_name = "blue_drum"
                        verification = "metadata_colour_verified"
                    else:
                        class_id = None
                        class_name = "drum_unverified"
                        verification = "needs_visual_colour_verification"

                    if class_id is not None:
                        yolo_lines.append(f"{class_id} {yolo_bbox[0]} {yolo_bbox[1]} {yolo_bbox[2]} {yolo_bbox[3]}")
                        report["class_distribution"][class_name] += 1
                        report["verification_status"]["verified_from_metadata"] += 1
                    else:
                        report["verification_status"]["needs_visual_verification"] += 1

                    img_report["annotations"].append({
                        "class": class_name,
                        "class_id": class_id,
                        "bbox_coco": bbox,
                        "bbox_yolo": yolo_bbox,
                        "instance_id": iid,
                        "object_id": oid,
                        "metadata_colour": colour,
                        "verification": verification,
                    })

                elif cat == "golf_ball":
                    # Candidate for red_ball/blue_ball, needs visual verification
                    class_id = None
                    class_name = "golf_ball_unverified"
                    verification = "needs_visual_colour_verification"

                    img_report["annotations"].append({
                        "class": class_name,
                        "class_id": class_id,
                        "bbox_coco": bbox,
                        "bbox_yolo": yolo_bbox,
                        "instance_id": iid,
                        "object_id": oid,
                        "metadata_colour": "not_available",
                        "verification": verification,
                    })
                    report["verification_status"]["needs_visual_verification"] += 1

                elif cat == "gate":
                    # Region reference, needs component-level annotation
                    class_id = None
                    class_name = "gate_needs_component_split"
                    verification = "needs_component_level_annotation"

                    img_report["annotations"].append({
                        "class": class_name,
                        "class_id": class_id,
                        "bbox_coco": bbox,
                        "bbox_yolo": yolo_bbox,
                        "instance_id": iid,
                        "object_id": oid,
                        "metadata_colour": "not_available",
                        "verification": verification,
                    })
                    report["verification_status"]["needs_visual_verification"] += 1

                else:
                    # flare, marker, pinger - not target classes, preserve but don't assign
                    img_report["annotations"].append({
                        "class": cat,
                        "class_id": None,
                        "bbox_coco": bbox,
                        "bbox_yolo": yolo_bbox,
                        "instance_id": iid,
                        "object_id": oid,
                        "metadata_colour": "not_applicable",
                        "verification": "non_target_class_preserved",
                    })

            # Write YOLO label file
            stem = Path(file_name).stem
            label_path = yolo_dir / f"{stem}.txt"
            with open(label_path, "w", encoding="utf-8") as f:
                f.write("\n".join(yolo_lines))
                if yolo_lines:
                    f.write("\n")

            report["images"].append(img_report)
            report["total_images"] += 1
            report["successfully_annotated"] += 1

    return report


def main() -> None:
    report = prepare_annotations()

    print("\n=== Pilot Annotation Preparation Summary ===")
    print(f"Total images: {report['total_images']}")
    print(f"Successfully annotated: {report['successfully_annotated']}")
    print(f"Failed: {report['failed_images']}")
    print(f"\nClass distribution (verified from metadata):")
    for name, count in sorted(report["class_distribution"].items()):
        if count > 0:
            print(f"  {name} (ID {CLASS_IDS[name]}): {count}")
    print(f"\nVerification status:")
    for key, value in report["verification_status"].items():
        print(f"  {key}: {value}")

    # Save report
    ANNOTATION_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(ANNOTATION_REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\nAnnotation report saved to: {ANNOTATION_REPORT_PATH}")
    print(f"YOLO labels saved to: {YOLO_LABELS_DIR}")


if __name__ == "__main__":
    main()
