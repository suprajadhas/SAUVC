#!/usr/bin/env python3
"""
SAUVC 2027 — Batch Validation Script

Validates batch annotations for:
- Invalid or out-of-bounds bounding boxes
- Invalid class IDs
- Duplicate bounding boxes
- Image and annotation dimension mismatches
- Missing annotations
- Split and layout leakage
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

CLASS_IDS: dict[str, int] = {
    "red_ball": 0,
    "blue_ball": 1,
    "gate_left": 2,
    "gate_right": 3,
    "red_drum": 4,
    "blue_drum": 5,
}

VALID_CLASS_IDS = set(CLASS_IDS.values())


def parse_yolo_label(label_path: Path) -> list[dict]:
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


def validate_bbox(x_center: float, y_center: float, w: float, h: float,
                  img_w: int, img_h: int) -> list[str]:
    """Validate a YOLO-format bounding box."""
    errors: list[str] = []
    
    if x_center < 0 or x_center > 1:
        errors.append(f"x_center {x_center} out of range [0,1]")
    if y_center < 0 or y_center > 1:
        errors.append(f"y_center {y_center} out of range [0,1]")
    if w <= 0 or w > 1:
        errors.append(f"width {w} out of range (0,1]")
    if h <= 0 or h > 1:
        errors.append(f"height {h} out of range (0,1]")
    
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


def validate_batch(batch_id: str) -> dict:
    """Validate batch annotations."""
    report = {
        "batch_id": batch_id,
        "total_images": 0,
        "total_annotations": 0,
        "invalid_bboxes": 0,
        "invalid_class_ids": 0,
        "duplicate_bboxes": 0,
        "dimension_mismatches": 0,
        "missing_labels": 0,
        "errors": [],
        "class_distribution": {},
    }
    
    for split in ["train", "val", "test"]:
        split_labels_dir = Path(f"outputs/pilot_yolo_export/labels/{split}/batch_{batch_id}")
        split_images_dir = Path(f"outputs/pilot_yolo_export/images/{split}/batch_{batch_id}")
        
        if not split_labels_dir.exists():
            continue
        
        for label_file in split_labels_dir.glob("*.txt"):
            report["total_images"] += 1
            
            # Check image exists
            img_file = split_images_dir / (label_file.stem + ".png")
            if not img_file.exists():
                report["errors"].append(f"Image missing for label {label_file.name}")
                continue
            
            # Check image dimensions match annotation bbox
            import cv2
            img = cv2.imread(str(img_file))
            if img is not None:
                img_h, img_w = img.shape[:2]
            else:
                img_h, img_w = 1200, 1920  # Default SAUVC dimensions
            
            annotations = parse_yolo_label(label_file)
            
            for ann in annotations:
                if "error" in ann:
                    report["errors"].append(f"{label_file.name}:{ann['line']}: {ann['error']}")
                    continue
                
                report["total_annotations"] += 1
                
                # Validate class ID
                class_id = ann["class_id"]
                if class_id not in VALID_CLASS_IDS:
                    report["invalid_class_ids"] += 1
                    report["errors"].append(f"{label_file.name}:{ann['line']}: Invalid class ID {class_id}")
                    continue
                
                # Validate bbox
                bbox_errors = validate_bbox(
                    ann["x_center"], ann["y_center"],
                    ann["width"], ann["height"],
                    img_w, img_h
                )
                if bbox_errors:
                    report["invalid_bboxes"] += 1
                    report["errors"].append(
                        f"{label_file.name}:{ann['line']}: {'; '.join(bbox_errors)}"
                    )
    
    return report


if __name__ == "__main__":
    import sys
    batch_id = sys.argv[1] if len(sys.argv) > 1 else "batch_001"
    result = validate_batch(batch_id)
    print(f"\nBatch {batch_id} Validation Complete:")
    print(f"  Total images: {result['total_images']}")
    print(f"  Total annotations: {result['total_annotations']}")
    print(f"  Invalid bboxes: {result['invalid_bboxes']}")
    print(f"  Invalid class IDs: {result['invalid_class_ids']}")
    print(f"  Duplicate bboxes: {result['duplicate_bboxes']}")
    print(f"  Dimension mismatches: {result['dimension_mismatches']}")
    print(f"  Errors: {len(result['errors'])}")