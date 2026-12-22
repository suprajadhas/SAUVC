#!/usr/bin/env python3
"""
SAUVC 2027 - Report Generation Tool (Phase 4)

Generates comprehensive dataset reports:
- Class distribution by split and layout
- Invalid annotation reports
- Missing-label detection
- Duplicate detection
- Negative image analysis

Usage:
    python dataset_tools/generate_reports.py --metadata-jsonl <path> --validation-report <path> --mapping-report <path> --output-dir <path>
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List

TARGET_CLASSES: Dict[int, str] = {
    0: "red_ball",
    1: "blue_ball",
    2: "gate_left",
    3: "gate_right",
    4: "red_drum",
    5: "blue_drum",
}

NATIVE_CATEGORIES = {"gate", "drum", "marker", "flare", "golf_ball", "pinger"}


def load_json(path: Optional[Path]) -> Optional[Dict[str, Any]]:
    if path is None or not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_metadata_jsonl(path: Path) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return records


def generate_class_distribution_report(
    records: List[Dict[str, Any]],
    mapping_report: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Generate class distribution by native category and split."""
    native_by_split: Dict[str, Counter] = defaultdict(Counter)
    native_by_layout: Dict[str, Counter] = defaultdict(Counter)
    colour_by_category: Dict[str, Counter] = defaultdict(Counter)

    for rec in records:
        split = rec.get("split", "unknown")
        layout = rec.get("layout_id", "unknown")
        objs = rec.get("objects", {})
        categories = objs.get("category", [])
        object_ids = objs.get("object_id", [])

        for cat in categories:
            native_by_split[split][cat] += 1
            native_by_layout[layout][cat] += 1

    report: Dict[str, Any] = {
        "native_by_split": {k: dict(v) for k, v in native_by_split.items()},
        "native_by_layout": {k: dict(v) for k, v in native_by_layout.items()},
        "colour_by_category": {k: dict(v) for k, v in colour_by_category.items()},
    }

    if mapping_report:
        report["target_class_counts"] = mapping_report.get("target_class_counts", {})
        report["derivable_count"] = mapping_report.get("derivable_count", 0)
        report["requires_annotation_count"] = mapping_report.get("requires_annotation_count", 0)

    return report


def generate_invalid_annotation_report(
    validation_report: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Generate report of invalid annotations."""
    if validation_report is None:
        return {"error": "No validation report provided"}

    return {
        "invalid_records": validation_report.get("invalid_records", 0),
        "invalid_bbox_count": validation_report.get("invalid_bbox_count", 0),
        "invalid_class_count": validation_report.get("invalid_class_count", 0),
        "duplicate_file_names": validation_report.get("duplicate_file_names", []),
        "records_with_errors": validation_report.get("records_with_errors", []),
    }


def generate_missing_label_report(
    labels_dir: Optional[Path] = None,
    images_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Detect images missing label files."""
    missing: List[str] = []
    if images_dir is None or not images_dir.exists():
        return {"error": "Images directory not provided", "missing_count": 0, "missing_files": []}

    for img_file in images_dir.iterdir():
        if img_file.suffix.lower() in (".png", ".jpg", ".jpeg"):
            label_file = img_file.with_suffix(".txt")
            if not label_file.exists():
                missing.append(str(img_file))

    return {
        "missing_count": len(missing),
        "missing_files": missing[:50],  # Limit output
    }


def generate_duplicate_report(
    validation_report: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Generate duplicate file report."""
    if validation_report is None:
        return {"error": "No validation report provided"}
    return {
        "duplicate_count": len(validation_report.get("duplicate_file_names", [])),
        "duplicates": validation_report.get("duplicate_file_names", []),
    }


def generate_negative_image_report(
    records: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Analyze negative images (zero annotations)."""
    negative_by_split: Dict[str, int] = defaultdict(int)
    negative_by_layout: Dict[str, int] = defaultdict(int)
    total_negative = 0

    for rec in records:
        if rec.get("negative", False):
            total_negative += 1
            negative_by_split[rec.get("split", "unknown")] += 1
            negative_by_layout[rec.get("layout_id", "unknown")] += 1

    return {
        "total_negative": total_negative,
        "negative_by_split": dict(negative_by_split),
        "negative_by_layout": dict(negative_by_layout),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate comprehensive dataset reports"
    )
    parser.add_argument(
        "--metadata-jsonl",
        type=Path,
        required=True,
        help="Path to metadata.jsonl file",
    )
    parser.add_argument(
        "--validation-report",
        type=Path,
        default=None,
        help="Path to annotation validation report JSON",
    )
    parser.add_argument(
        "--mapping-report",
        type=Path,
        default=None,
        help="Path to class mapping report JSON",
    )
    parser.add_argument(
        "--images-dir",
        type=Path,
        default=None,
        help="Directory containing images (for missing-label detection)",
    )
    parser.add_argument(
        "--labels-dir",
        type=Path,
        default=None,
        help="Directory containing YOLO label files",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/reports"),
        help="Output directory for reports",
    )
    args = parser.parse_args()

    if not args.metadata_jsonl.exists():
        print(f"ERROR: metadata.jsonl not found: {args.metadata_jsonl}")
        sys.exit(1)

    records = load_metadata_jsonl(args.metadata_jsonl)
    validation = load_json(args.validation_report)
    mapping = load_json(args.mapping_report)

    args.output_dir.mkdir(parents=True, exist_ok=True)

    # Generate all reports
    class_dist = generate_class_distribution_report(records, mapping)
    invalid_ann = generate_invalid_annotation_report(validation)
    missing_labels = generate_missing_label_report(args.labels_dir, args.images_dir)
    duplicates = generate_duplicate_report(validation)
    negative = generate_negative_image_report(records)

    # Save individual reports
    reports = {
        "class_distribution.json": class_dist,
        "invalid_annotations.json": invalid_ann,
        "missing_labels.json": missing_labels,
        "duplicates.json": duplicates,
        "negative_images.json": negative,
    }

    for fname, data in reports.items():
        out_path = args.output_dir / fname
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        print(f"Report saved: {out_path}")

    # Print summary
    print("\n" + "=" * 60)
    print("REPORT GENERATION SUMMARY")
    print("=" * 60)
    print(f"Records processed: {len(records)}")
    print(f"Invalid annotations: {invalid_ann.get('invalid_records', 'N/A')}")
    print(f"Missing labels: {missing_labels.get('missing_count', 'N/A')}")
    print(f"Duplicates: {duplicates.get('duplicate_count', 'N/A')}")
    print(f"Negative images: {negative.get('total_negative', 'N/A')}")
    print("=" * 60)


if __name__ == "__main__":
    main()
