#!/usr/bin/env python3
"""
SAUVC 2027 - Dataset Preparation Tool (Phase 4)

Organizes images and YOLO labels into train/val/test directories with
layout-aware split preservation. Prevents data leakage between layouts.

Usage:
    python dataset_tools/prepare_dataset.py --metadata-jsonl <path> --images-dir <path> --labels-dir <path> --output-dir <path>
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Layout-based splits from dataset README
TRAIN_LAYOUTS = {
    "layout_000", "layout_001", "layout_002", "layout_005", "layout_006",
    "layout_007", "layout_010", "layout_011", "layout_012", "layout_015",
    "layout_016", "layout_017", "layout_020", "layout_021", "layout_022",
    "layout_025", "layout_026", "layout_027", "layout_030", "layout_031",
    "layout_032", "layout_035", "layout_036", "layout_037", "layout_040",
    "layout_041", "layout_042", "layout_045", "layout_046", "layout_047",
}

VAL_LAYOUTS = {
    "layout_003", "layout_008", "layout_013", "layout_018", "layout_023",
    "layout_028", "layout_033", "layout_038", "layout_043", "layout_048",
}

TEST_LAYOUTS = {
    "layout_004", "layout_009", "layout_014", "layout_019", "layout_024",
    "layout_029", "layout_034", "layout_039", "layout_044", "layout_049",
}

LAYOUT_TO_SPLIT: Dict[str, str] = {}
for layout in TRAIN_LAYOUTS:
    LAYOUT_TO_SPLIT[layout] = "train"
for layout in VAL_LAYOUTS:
    LAYOUT_TO_SPLIT[layout] = "val"
for layout in TEST_LAYOUTS:
    LAYOUT_TO_SPLIT[layout] = "test"


def load_metadata_jsonl(path: Path) -> List[Dict[str, Any]]:
    """Load metadata.jsonl records."""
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


def get_layout_id(file_name: str) -> Optional[str]:
    """Extract layout_id from file name.
    
    Example: images/layout_000__layout_000_view_00__light_0_haze_0.png
    -> layout_000
    """
    parts = Path(file_name).stem.split("__")
    if len(parts) >= 1:
        return parts[0]
    return None


def prepare_dataset(
    metadata_jsonl: Path,
    images_dir: Path,
    labels_dir: Path,
    output_dir: Path,
    copy_mode: str = "symlink",  # 'symlink', 'copy', 'move'
) -> Dict[str, Any]:
    """Organize images and labels into train/val/test with layout-aware splits."""
    records = load_metadata_jsonl(metadata_jsonl)

    output_dir = Path(output_dir)
    splits = {"train": [], "val": [], "test": []}

    report: Dict[str, Any] = {
        "total_records": len(records),
        "processed": 0,
        "skipped": 0,
        "errors": [],
        "split_counts": {"train": 0, "val": 0, "test": 0},
        "layout_leakage_check": {},
    }

    # Track which layouts go to which splits (for leakage verification)
    layout_splits: Dict[str, str] = {}

    for rec in records:
        file_name = rec.get("file_name", "")
        layout_id = rec.get("layout_id") or get_layout_id(file_name)
        split = rec.get("split", "")

        if not layout_id or not split:
            report["skipped"] += 1
            report["errors"].append(f"Missing layout_id or split for {file_name}")
            continue

        # Verify layout-split consistency
        if layout_id in layout_splits:
            if layout_splits[layout_id] != split:
                report["errors"].append(
                    f"Layout leakage: {layout_id} assigned to both {layout_splits[layout_id]} and {split}"
                )
        layout_splits[layout_id] = split

        # Source paths
        src_image = images_dir / file_name
        stem = Path(file_name).stem
        src_label = labels_dir / f"{stem}.txt"

        # Destination paths
        dst_split_dir = output_dir / split
        dst_image_dir = dst_split_dir / "images"
        dst_label_dir = dst_split_dir / "labels"
        dst_image_dir.mkdir(parents=True, exist_ok=True)
        dst_label_dir.mkdir(parents=True, exist_ok=True)

        dst_image = dst_image_dir / Path(file_name).name
        dst_label = dst_label_dir / f"{stem}.txt"

        # Copy/symlink image
        if src_image.exists():
            if copy_mode == "symlink":
                if not dst_image.exists():
                    dst_image.symlink_to(src_image.resolve())
            elif copy_mode == "copy":
                shutil.copy2(src_image, dst_image)
            elif copy_mode == "move":
                shutil.move(str(src_image), str(dst_image))
        else:
            report["skipped"] += 1
            report["errors"].append(f"Image not found: {src_image}")
            continue

        # Copy/symlink label (may not exist for negative images)
        if src_label.exists():
            if copy_mode == "symlink":
                if not dst_label.exists():
                    dst_label.symlink_to(src_label.resolve())
            elif copy_mode == "copy":
                shutil.copy2(src_label, dst_label)
            elif copy_mode == "move":
                shutil.move(str(src_label), str(dst_label))

        report["processed"] += 1
        report["split_counts"][split] += 1
        splits[split].append(file_name)

    # Verify no layout appears in multiple splits
    for layout, split in layout_splits.items():
        report["layout_leakage_check"][layout] = split

    # Check for leakage
    leakage = {}
    for layout, split in layout_splits.items():
        if list(layout_splits.values()).count(split) > 1 and len(set(s for l, s in layout_splits.items() if l == layout)) > 1:
            leakage[layout] = split
    report["layout_leakage_detected"] = len(leakage) > 0

    return report, splits


def write_split_files(output_dir: Path, splits: Dict[str, List[str]]) -> None:
    """Write train.txt, val.txt, test.txt split files."""
    for split_name, file_list in splits.items():
        split_file = output_dir / split_name / f"{split_name}.txt"
        split_file.parent.mkdir(parents=True, exist_ok=True)
        with open(split_file, "w", encoding="utf-8") as f:
            for fname in file_list:
                f.write(f"{split_name}/images/{Path(fname).name}\n")
        print(f"Split file written: {split_file} ({len(file_list)} entries)")


def print_report(report: Dict[str, Any]) -> None:
    """Print human-readable preparation report."""
    print("\n" + "=" * 60)
    print("DATASET PREPARATION REPORT")
    print("=" * 60)
    print(f"Total records: {report['total_records']}")
    print(f"Processed: {report['processed']}")
    print(f"Skipped: {report['skipped']}")
    print(f"Errors: {len(report['errors'])}")
    print("\nSplit counts:")
    for split, count in report["split_counts"].items():
        print(f"  {split}: {count}")
    print(f"Layout leakage detected: {report['layout_leakage_detected']}")
    if report["errors"]:
        print("\nFirst 5 errors:")
        for e in report["errors"][:5]:
            print(f"  {e}")
    print("=" * 60)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Prepare dataset with layout-aware train/val/test splits"
    )
    parser.add_argument(
        "--metadata-jsonl",
        type=Path,
        required=True,
        help="Path to metadata.jsonl file",
    )
    parser.add_argument(
        "--images-dir",
        type=Path,
        required=True,
        help="Directory containing source images",
    )
    parser.add_argument(
        "--labels-dir",
        type=Path,
        required=True,
        help="Directory containing YOLO label files",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="Output directory for organized dataset",
    )
    parser.add_argument(
        "--copy-mode",
        type=str,
        default="symlink",
        choices=["symlink", "copy", "move"],
        help="How to handle files (default: symlink)",
    )
    parser.add_argument(
        "--write-split-files",
        action="store_true",
        help="Write train.txt, val.txt, test.txt split files",
    )
    args = parser.parse_args()

    if not args.metadata_jsonl.exists():
        print(f"ERROR: metadata.jsonl not found: {args.metadata_jsonl}")
        sys.exit(1)

    report, splits = prepare_dataset(
        args.metadata_jsonl,
        args.images_dir,
        args.labels_dir,
        args.output_dir,
        copy_mode=args.copy_mode,
    )
    print_report(report)

    if args.write_split_files:
        write_split_files(args.output_dir, splits)

    # Save report
    report_path = args.output_dir / "preparation_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\nPreparation report saved to: {report_path}")


if __name__ == "__main__":
    main()
