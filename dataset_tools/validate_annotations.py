#!/usr/bin/env python3
"""
SAUVC 2027 - Dataset Annotation Validation Tool (Phase 4)

Validates annotations from the jack-www/sauvc-v1 dataset.
Checks:
- Bounding box validity (within image bounds, positive width/height)
- Class validity (must be native category)
- Missing annotations (images with zero objects)
- Duplicate images
- Coordinate range validation

WITHOUT downloading the full dataset. Works with metadata.jsonl and
optionally annotations.json if available locally.

Usage:
    python dataset_tools/validate_annotations.py --metadata-jsonl <path> [--annotations-json <path>]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Native dataset categories (from rulebook_analysis.md Section 7)
NATIVE_CATEGORIES = {"gate", "drum", "marker", "flare", "golf_ball", "pinger"}

# Six target classes (NOT auto-mapped from native categories)
TARGET_CLASSES = {
    0: "red_ball",
    1: "blue_ball",
    2: "gate_left",
    3: "gate_right",
    4: "red_drum",
    5: "blue_drum",
}


def load_metadata_jsonl(path: Path) -> List[Dict[str, Any]]:
    """Load metadata.jsonl records."""
    records: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                rec["_line_num"] = line_num
                records.append(rec)
            except json.JSONDecodeError as exc:
                print(f"WARNING: Invalid JSON at line {line_num}: {exc}")
    return records


def load_annotations_json(path: Optional[Path]) -> Optional[Dict[str, Any]]:
    """Load COCO-format annotations.json if available."""
    if path is None or not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_bbox(
    bbox: List[float], img_w: int, img_h: int
) -> Tuple[bool, List[str]]:
    """Validate a single bounding box in [x, y, w, h] format."""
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


def validate_annotation_record(rec: Dict[str, Any]) -> Dict[str, Any]:
    """Validate a single metadata.jsonl annotation record."""
    result: Dict[str, Any] = {
        "file_name": rec.get("file_name", "unknown"),
        "split": rec.get("split", "unknown"),
        "layout_id": rec.get("layout_id", "unknown"),
        "negative": rec.get("negative", False),
        "valid": True,
        "errors": [],
        "warnings": [],
        "bbox_errors": [],
        "class_errors": [],
        "annotation_count": 0,
    }

    objs = rec.get("objects", {})
    if not objs:
        result["annotation_count"] = 0
        if not rec.get("negative", False):
            result["warnings"].append("Non-negative image with no objects")
        return result

    categories = objs.get("category", [])
    bboxes = objs.get("bbox_xywh", [])
    instance_ids = objs.get("instance_id", [])
    object_ids = objs.get("object_id", [])

    result["annotation_count"] = len(categories)

    img_w = rec.get("width", 0)
    img_h = rec.get("height", 0)

    # Check array lengths match
    n_cats = len(categories)
    n_bboxes = len(bboxes)
    n_instances = len(instance_ids)
    n_object_ids = len(object_ids)

    if not (n_cats == n_bboxes == n_instances == n_object_ids):
        result["errors"].append(
            f"Array length mismatch: categories={n_cats}, bboxes={n_bboxes}, "
            f"instances={n_instances}, object_ids={n_object_ids}"
        )
        result["valid"] = False

    # Validate each bbox and class
    for i in range(min(n_cats, n_bboxes)):
        cat = categories[i] if i < n_cats else "unknown"
        bbox = bboxes[i] if i < n_bboxes else []

        # Class validation
        if cat not in NATIVE_CATEGORIES:
            result["class_errors"].append(
                f"Annotation {i}: unknown category '{cat}' (object_id={object_ids[i] if i < n_object_ids else '?'})"
            )
            result["valid"] = False

        # Bbox validation
        ok, berrs = validate_bbox(bbox, img_w, img_h)
        if not ok:
            result["bbox_errors"].append(
                f"Annotation {i} (category={cat}, object_id={object_ids[i] if i < n_object_ids else '?'}): "
                + "; ".join(berrs)
            )
            result["valid"] = False

    return result


def run_validation(
    metadata_jsonl: Path, annotations_json: Optional[Path] = None
) -> Dict[str, Any]:
    """Run full validation on metadata.jsonl records."""
    records = load_metadata_jsonl(metadata_jsonl)
    coco = load_annotations_json(annotations_json)

    report: Dict[str, Any] = {
        "metadata_jsonl": str(metadata_jsonl),
        "annotations_json": str(annotations_json) if annotations_json else None,
        "total_records": len(records),
        "valid_records": 0,
        "invalid_records": 0,
        "negative_images": 0,
        "total_annotations": 0,
        "category_counts": Counter(),
        "invalid_bbox_count": 0,
        "invalid_class_count": 0,
        "records_with_errors": [],
        "duplicate_file_names": [],
        "split_distribution": Counter(),
        "layout_distribution": Counter(),
    }

    seen_file_names: Dict[str, int] = defaultdict(int)

    for rec in records:
        validation = validate_annotation_record(rec)
        fname = rec.get("file_name", "unknown")

        # Track duplicates
        seen_file_names[fname] += 1

        # Split distribution
        report["split_distribution"][rec.get("split", "unknown")] += 1

        # Layout distribution
        report["layout_distribution"][rec.get("layout_id", "unknown")] += 1

        # Negative images
        if rec.get("negative", False):
            report["negative_images"] += 1

        # Category counts
        objs = rec.get("objects", {})
        for cat in objs.get("category", []):
            report["category_counts"][cat] += 1
            report["total_annotations"] += 1

        # Collect errors
        if not validation["valid"]:
            report["invalid_records"] += 1
            report["records_with_errors"].append({
                "file_name": fname,
                "split": rec.get("split", "unknown"),
                "errors": validation["errors"],
                "bbox_errors": validation["bbox_errors"],
                "class_errors": validation["class_errors"],
                "warnings": validation["warnings"],
            })
            report["invalid_bbox_count"] += len(validation["bbox_errors"])
            report["invalid_class_count"] += len(validation["class_errors"])
        else:
            report["valid_records"] += 1

    # Find duplicates
    for fname, count in seen_file_names.items():
        if count > 1:
            report["duplicate_file_names"].append({"file_name": fname, "count": count})

    return report


def print_report(report: Dict[str, Any]) -> None:
    """Print human-readable validation report."""
    print("\n" + "=" * 60)
    print("ANNOTATION VALIDATION REPORT")
    print("=" * 60)
    print(f"Metadata file: {report['metadata_jsonl']}")
    print(f"Annotations file: {report['annotations_json']}")
    print(f"Total records: {report['total_records']}")
    print(f"Valid records: {report['valid_records']}")
    print(f"Invalid records: {report['invalid_records']}")
    print(f"Negative images: {report['negative_images']}")
    print(f"Total annotations: {report['total_annotations']}")
    print(f"Invalid bboxes: {report['invalid_bbox_count']}")
    print(f"Invalid classes: {report['invalid_class_count']}")
    print(f"Duplicate file names: {len(report['duplicate_file_names'])}")

    print("\n--- Category Distribution ---")
    for cat, count in sorted(report["category_counts"].items()):
        print(f"  {cat}: {count}")

    print("\n--- Split Distribution ---")
    for split, count in sorted(report["split_distribution"].items()):
        print(f"  {split}: {count}")

    print("\n--- Layout Distribution ---")
    for layout, count in sorted(report["layout_distribution"].items()):
        print(f"  {layout}: {count}")

    if report["records_with_errors"]:
        print(f"\n--- First 5 Records with Errors ---")
        for rec_err in report["records_with_errors"][:5]:
            print(f"  File: {rec_err['file_name']} ({rec_err['split']})")
            for e in rec_err["errors"][:3]:
                print(f"    ERROR: {e}")
            for e in rec_err["bbox_errors"][:3]:
                print(f"    BBOX ERROR: {e}")
            for e in rec_err["class_errors"][:3]:
                print(f"    CLASS ERROR: {e}")

    if report["duplicate_file_names"]:
        print(f"\n--- Duplicate Files ---")
        for dup in report["duplicate_file_names"][:5]:
            print(f"  {dup['file_name']}: {dup['count']} occurrences")

    print("\n" + "=" * 60)


def save_report(report: Dict[str, Any], path: Path) -> None:
    """Save validation report to JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    # Convert Counters to dicts for JSON serialization
    serializable = dict(report)
    serializable["category_counts"] = dict(report["category_counts"])
    serializable["split_distribution"] = dict(report["split_distribution"])
    serializable["layout_distribution"] = dict(report["layout_distribution"])
    with open(path, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2, default=str)
    print(f"\nValidation report saved to: {path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate SAUVC dataset annotations (metadata-only, no full download)"
    )
    parser.add_argument(
        "--metadata-jsonl",
        type=Path,
        required=True,
        help="Path to metadata.jsonl file",
    )
    parser.add_argument(
        "--annotations-json",
        type=Path,
        default=None,
        help="Path to COCO-format annotations.json (optional)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/reports/annotation_validation.json"),
        help="Output report path",
    )
    args = parser.parse_args()

    if not args.metadata_jsonl.exists():
        print(f"ERROR: metadata.jsonl not found: {args.metadata_jsonl}")
        sys.exit(1)

    report = run_validation(args.metadata_jsonl, args.annotations_json)
    print_report(report)
    save_report(report, args.output)


if __name__ == "__main__":
    main()
