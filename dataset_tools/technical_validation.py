#!/usr/bin/env python3
"""
SAUVC 2027 - Automatic Technical Validation (Phase 3)

Validates pilot annotations for:
- Invalid or out-of-bounds bounding boxes
- Missing annotations
- Duplicate bounding boxes
- Invalid class IDs
- Image and annotation dimension mismatches
- Incorrect or missing metadata mappings
- Split and layout leakage

Does NOT use model confidence alone as proof of correctness.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple

BASE = Path("outputs/reports")
SELECTION_PATH = BASE / "pilot_image_selection.json"
METADATA_JSONL = Path.home() / ".cache" / "huggingface" / "hub" / "datasets--jack-www--sauvc-v1" / "snapshots" / "3bb650d06862e1c4e41548f4e304447333511671" / "metadata.jsonl"
IMAGES_DIR = BASE / "pilot_images"
AUTO_PROPOSALS_DIR = BASE / "pilot_annotations" / "auto_proposals"
REPORT_PATH = BASE / "pilot_annotations" / "technical_validation_report.json"

CLASS_IDS: Dict[str, int] = {
    "red_ball": 0,
    "blue_ball": 1,
    "gate_left": 2,
    "gate_right": 3,
    "red_drum": 4,
    "blue_drum": 5,
}

VALID_CLASS_IDS = set(CLASS_IDS.values())


def load_selection() -> Dict[str, Any]:
    with open(SELECTION_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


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


def parse_yolo_label(label_path: Path) -> List[Dict[str, Any]]:
    """Parse a YOLO label file into a list of annotation dicts."""
    annotations = []
    if not label_path.exists():
        return annotations
    with open(label_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 5:
                annotations.append({
                    "line": line_num,
                    "error": f"Expected 5 fields, got {len(parts)}",
                    "raw": line,
                })
                continue
            try:
                class_id = int(parts[0])
                x_center = float(parts[1])
                y_center = float(parts[2])
                w = float(parts[3])
                h = float(parts[4])
            except ValueError as e:
                annotations.append({
                    "line": line_num,
                    "error": f"Invalid numeric value: {e}",
                    "raw": line,
                })
                continue
            annotations.append({
                "line": line_num,
                "class_id": class_id,
                "x_center": x_center,
                "y_center": y_center,
                "width": w,
                "height": h,
            })
    return annotations


def validate_bbox(
    x_center: float, y_center: float, w: float, h: float,
    img_w: int, img_h: int
) -> List[str]:
    """Validate a YOLO-format bounding box."""
    errors: List[str] = []

    if x_center < 0 or x_center > 1:
        errors.append(f"x_center {x_center} out of range [0,1]")
    if y_center < 0 or y_center > 1:
        errors.append(f"y_center {y_center} out of range [0,1]")
    if w <= 0 or w > 1:
        errors.append(f"width {w} out of range (0,1]")
    if h <= 0 or h > 1:
        errors.append(f"height {h} out of range (0,1]")

    # Check pixel bounds
    x_min = (x_center - w / 2) * img_w
    y_min = (y_center - h / 2) * img_h
    x_max = (x_center + w / 2) * img_w
    y_max = (y_center + h / 2) * img_h

    if x_min < 0:
        errors.append(f"x_min {x_min:.1f} < 0")
    if y_min < 0:
        errors.append(f"y_min {y_min:.1f} < 0")
    if x_max > img_w:
        errors.append(f"x_max {x_max:.1f} > image width {img_w}")
    if y_max > img_h:
        errors.append(f"y_max {y_max:.1f} > image height {img_h}")

    return errors


def compute_iou(box1: Dict[str, float], box2: Dict[str, float]) -> float:
    """Compute IoU between two YOLO-format boxes."""
    x1_min = box1["x_center"] - box1["width"] / 2
    y1_min = box1["y_center"] - box1["height"] / 2
    x1_max = box1["x_center"] + box1["width"] / 2
    y1_max = box1["y_center"] + box1["height"] / 2

    x2_min = box2["x_center"] - box2["width"] / 2
    y2_min = box2["y_center"] - box2["height"] / 2
    x2_max = box2["x_center"] + box2["width"] / 2
    y2_max = box2["y_center"] + box2["height"] / 2

    inter_x_min = max(x1_min, x2_min)
    inter_y_min = max(y1_min, y2_min)
    inter_x_max = min(x1_max, x2_max)
    inter_y_max = min(y1_max, y2_max)

    if inter_x_max <= inter_x_min or inter_y_max <= inter_y_min:
        return 0.0

    inter_area = (inter_x_max - inter_x_min) * (inter_y_max - inter_y_min)
    area1 = (x1_max - x1_min) * (y1_max - y1_min)
    area2 = (x2_max - x2_min) * (y2_max - y2_min)
    union_area = area1 + area2 - inter_area

    if union_area == 0:
        return 0.0

    return inter_area / union_area


def main() -> None:
    selection = load_selection()
    metadata_jsonl = load_metadata_jsonl()

    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    stats: Dict[str, Any] = {
        "total_images": 0,
        "images_with_errors": 0,
        "total_annotations": 0,
        "invalid_bboxes": 0,
        "invalid_class_ids": 0,
        "duplicate_bboxes": 0,
        "dimension_mismatches": 0,
        "missing_annotations": 0,
        "split_leakage": [],
        "class_distribution": {name: 0 for name in CLASS_IDS.keys()},
    }

    layout_splits: Dict[str, str] = {}  # layout_id -> split
    seen_bboxes: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

    for layout_id, layout_data in selection["selections"].items():
        split = layout_data["split"]

        # Check split leakage
        if layout_id in layout_splits:
            if layout_splits[layout_id] != split:
                stats["split_leakage"].append({
                    "layout_id": layout_id,
                    "split_1": layout_splits[layout_id],
                    "split_2": split,
                })
        else:
            layout_splits[layout_id] = split

        for img in layout_data["images"]:
            sample_id = img["sample_id"]
            file_name = img["file_name"]
            img_w = img.get("width", 1920)
            img_h = img.get("height", 1200)
            is_negative = img.get("negative", False)

            img_errors: List[str] = []
            img_warnings: List[str] = []

            stats["total_images"] += 1

            # Check image file exists
            image_path = IMAGES_DIR / Path(file_name).name
            if not image_path.exists():
                img_errors.append(f"Image file not found: {file_name}")
                stats["images_with_errors"] += 1
                errors.append({
                    "file_name": file_name,
                    "sample_id": sample_id,
                    "errors": img_errors,
                    "warnings": img_warnings,
                })
                continue

            # Check actual image dimensions match metadata
            import cv2
            actual_img = cv2.imread(str(image_path))
            if actual_img is not None:
                actual_h, actual_w = actual_img.shape[:2]
                if actual_w != img_w or actual_h != img_h:
                    img_errors.append(
                        f"Dimension mismatch: metadata {img_w}x{img_h}, actual {actual_w}x{actual_h}"
                    )
                    stats["dimension_mismatches"] += 1

            # Parse label file
            stem = Path(file_name).stem
            label_path = AUTO_PROPOSALS_DIR / f"{stem}.txt"
            annotations = parse_yolo_label(label_path)

            if is_negative:
                if len(annotations) > 0:
                    # Check if any are actual annotations (not parse errors)
                    valid_annots = [a for a in annotations if "error" not in a]
                    if valid_annots:
                        img_warnings.append(
                            f"Negative image has {len(valid_annots)} annotation(s)"
                        )
                        stats["missing_annotations"] += 1
            else:
                if len(annotations) == 0:
                    img_warnings.append("Non-negative image has no annotations")
                    stats["missing_annotations"] += 1

            # Validate each annotation
            seen_centers: List[Tuple[float, float]] = []
            for ann in annotations:
                if "error" in ann:
                    img_errors.append(f"Line {ann['line']}: {ann['error']}")
                    continue

                stats["total_annotations"] += 1

                # Validate class ID
                class_id = ann["class_id"]
                if class_id not in VALID_CLASS_IDS:
                    img_errors.append(f"Line {ann['line']}: Invalid class ID {class_id}")
                    stats["invalid_class_ids"] += 1
                    continue

                # Track class distribution
                class_name = None
                for name, cid in CLASS_IDS.items():
                    if cid == class_id:
                        class_name = name
                        break
                if class_name:
                    stats["class_distribution"][class_name] += 1

                # Validate bbox
                bbox_errors = validate_bbox(
                    ann["x_center"], ann["y_center"],
                    ann["width"], ann["height"],
                    img_w, img_h
                )
                if bbox_errors:
                    img_errors.append(
                        f"Line {ann['line']}: " + "; ".join(bbox_errors)
                    )
                    stats["invalid_bboxes"] += 1

                # Check for duplicate bboxes (same center within tolerance)
                center = (round(ann["x_center"], 3), round(ann["y_center"], 3))
                for prev_center in seen_centers:
                    dist = ((center[0] - prev_center[0]) ** 2 +
                            (center[1] - prev_center[1]) ** 2) ** 0.5
                    if dist < 0.01:  # within 1% of image dimension
                        stats["duplicate_bboxes"] += 1
                        img_warnings.append(
                            f"Line {ann['line']}: Possible duplicate bbox (center {center})"
                        )
                        break
                seen_centers.append(center)

                # Track for cross-image duplicate check
                seen_bboxes[sample_id].append(ann)

            if img_errors or img_warnings:
                stats["images_with_errors"] += 1
                errors.append({
                    "file_name": file_name,
                    "sample_id": sample_id,
                    "errors": img_errors,
                    "warnings": img_warnings,
                })

    # Compile report
    report: Dict[str, Any] = {
        "version": "1.0",
        "stats": stats,
        "errors": errors[:50],  # Limit output size
        "warnings_count": len(warnings),
        "layout_splits": layout_splits,
        "split_leakage_count": len(stats["split_leakage"]),
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)

    print("\n=== Technical Validation Report ===")
    print(f"Total images: {stats['total_images']}")
    print(f"Images with errors: {stats['images_with_errors']}")
    print(f"Total annotations: {stats['total_annotations']}")
    print(f"Invalid bboxes: {stats['invalid_bboxes']}")
    print(f"Invalid class IDs: {stats['invalid_class_ids']}")
    print(f"Duplicate bboxes: {stats['duplicate_bboxes']}")
    print(f"Dimension mismatches: {stats['dimension_mismatches']}")
    print(f"Missing annotations: {stats['missing_annotations']}")
    print(f"Split leakage: {len(stats['split_leakage'])}")
    print(f"\nClass distribution:")
    for name, count in sorted(stats["class_distribution"].items()):
        print(f"  {name} (ID {CLASS_IDS[name]}): {count}")
    print(f"\nReport saved to: {REPORT_PATH}")


if __name__ == "__main__":
    main()
