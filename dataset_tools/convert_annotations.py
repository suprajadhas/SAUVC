#!/usr/bin/env python3
"""
SAUVC 2027 - Annotation Conversion Tool (Phase 4)

Converts COCO-format annotations to YOLO format.
YOLO format: <class_id> <x_center> <y_center> <width> <height> (all normalized to [0,1])

Supports class mapping from native categories to the six target classes.
NO AUTOMATIC MAPPING - only mappings explicitly defined in the class mapping
are used. Annotations that cannot be mapped are either skipped or assigned
to an "ignore" category.

Usage:
    python dataset_tools/convert_annotations.py --coco-json <path> --class-mapping <path> --output-dir <path>
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Six target classes
TARGET_CLASSES: Dict[int, str] = {
    0: "red_ball",
    1: "blue_ball",
    2: "gate_left",
    3: "gate_right",
    4: "red_drum",
    5: "blue_drum",
}


def load_coco_json(path: Path) -> Dict[str, Any]:
    """Load COCO-format annotations.json."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_class_mapping(path: Path) -> Dict[str, int]:
    """Load class mapping from JSON file.
    
    Expected format: {"category_name": target_class_id, ...}
    Only entries with valid target class IDs (0-5) are used.
    """
    with open(path, "r", encoding="utf-8") as f:
        mapping = json.load(f)
    # Filter to valid target class IDs
    valid_mapping: Dict[str, int] = {}
    for cat, cid in mapping.items():
        if cid in TARGET_CLASSES:
            valid_mapping[cat] = cid
    return valid_mapping


def coco_bbox_to_yolo(
    bbox: List[float], img_w: int, img_h: int
) -> Optional[Tuple[float, float, float, float]]:
    """Convert COCO bbox [x, y, w, h] to YOLO [x_center, y_center, w, h] normalized."""
    if len(bbox) != 4:
        return None
    x, y, w, h = bbox
    if not all(isinstance(v, (int, float)) for v in [x, y, w, h]):
        return None
    if w <= 0 or h <= 0:
        return None
    if x < 0 or y < 0 or x + w > img_w or y + h > img_h:
        return None

    x_center = (x + w / 2.0) / img_w
    y_center = (y + h / 2.0) / img_h
    w_norm = w / img_w
    h_norm = h / img_h

    # Clamp to [0, 1]
    x_center = max(0.0, min(1.0, x_center))
    y_center = max(0.0, min(1.0, y_center))
    w_norm = max(0.0, min(1.0, w_norm))
    h_norm = max(0.0, min(1.0, h_norm))

    return (x_center, y_center, w_norm, h_norm)


def convert_coco_to_yolo(
    coco_json: Dict[str, Any],
    class_mapping: Dict[str, int],
    output_dir: Path,
    skip_unmapped: bool = True,
) -> Dict[str, Any]:
    """Convert COCO annotations to YOLO format label files."""
    output_dir.mkdir(parents=True, exist_ok=True)

    images = {img["id"]: img for img in coco_json.get("images", [])}
    annotations = coco_json.get("annotations", [])
    categories = {cat["id"]: cat["name"] for cat in coco_json.get("categories", [])}

    report: Dict[str, Any] = {
        "total_images": len(images),
        "total_annotations": len(annotations),
        "converted_annotations": 0,
        "skipped_unmapped": 0,
        "skipped_invalid_bbox": 0,
        "images_with_labels": 0,
        "images_without_labels": 0,
        "class_distribution": {name: 0 for name in TARGET_CLASSES.values()},
        "output_dir": str(output_dir),
    }

    # Group annotations by image_id
    ann_by_image: Dict[int, List[Dict[str, Any]]] = {}
    for ann in annotations:
        img_id = ann["image_id"]
        if img_id not in ann_by_image:
            ann_by_image[img_id] = []
        ann_by_image[img_id].append(ann)

    # Process each image
    for img_id, img_info in images.items():
        file_name = img_info.get("file_name", f"image_{img_id}")
        img_w = img_info.get("width", 0)
        img_h = img_info.get("height", 0)

        # Create label file name (replace image extension with .txt)
        stem = Path(file_name).stem
        label_path = output_dir / f"{stem}.txt"

        yolo_lines: List[str] = []
        has_valid_label = False

        for ann in ann_by_image.get(img_id, []):
            cat_id = ann.get("category_id")
            cat_name = categories.get(cat_id, "unknown")
            bbox = ann.get("bbox", [])

            # Look up target class ID
            target_id = class_mapping.get(cat_name)
            if target_id is None:
                if skip_unmapped:
                    report["skipped_unmapped"] += 1
                continue

            # Convert bbox
            yolo_bbox = coco_bbox_to_yolo(bbox, img_w, img_h)
            if yolo_bbox is None:
                report["skipped_invalid_bbox"] += 1
                continue

            x_center, y_center, w_norm, h_norm = yolo_bbox
            yolo_lines.append(
                f"{target_id} {x_center:.6f} {y_center:.6f} {w_norm:.6f} {h_norm:.6f}"
            )
            report["converted_annotations"] += 1
            report["class_distribution"][TARGET_CLASSES[target_id]] += 1
            has_valid_label = True

        # Write label file (even if empty for negative images)
        with open(label_path, "w", encoding="utf-8") as f:
            f.write("\n".join(yolo_lines))
            if yolo_lines:
                f.write("\n")

        if has_valid_label:
            report["images_with_labels"] += 1
        else:
            report["images_without_labels"] += 1

    return report


def generate_dataset_yaml(
    output_dir: Path,
    class_names: Dict[int, str],
    train_path: str = "train/images",
    val_path: str = "val/images",
    test_path: str = "test/images",
    nc: int = 6,
) -> Path:
    """Generate dataset.yaml for YOLO training."""
    yaml_path = output_dir.parent / "dataset.yaml" if output_dir.name == "labels" else output_dir / "dataset.yaml"
    yaml_content = f"""# SAUVC 2027 Dataset Configuration (YOLO format)
# Generated by dataset_tools/convert_annotations.py
# Class IDs must match configs/classes.yaml

nc: {nc}
names:
"""
    for i in range(nc):
        yaml_content += f"  {i}: {class_names[i]}\n"

    yaml_content += f"""
# Split paths (relative to dataset root)
train: {train_path}
val: {val_path}
test: {test_path}

# Note: Layout-aware split preservation is required.
# Do not randomly split individual images.
"""

    yaml_path.parent.mkdir(parents=True, exist_ok=True)
    with open(yaml_path, "w", encoding="utf-8") as f:
        f.write(yaml_content)
    print(f"Dataset YAML saved to: {yaml_path}")
    return yaml_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert COCO annotations to YOLO format"
    )
    parser.add_argument(
        "--coco-json",
        type=Path,
        required=True,
        help="Path to COCO-format annotations.json",
    )
    parser.add_argument(
        "--class-mapping",
        type=Path,
        required=True,
        help="Path to class mapping JSON (category_name -> target_class_id)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="Output directory for YOLO label files",
    )
    parser.add_argument(
        "--skip-unmapped",
        action="store_true",
        default=True,
        help="Skip annotations that cannot be mapped to target classes",
    )
    parser.add_argument(
        "--generate-yaml",
        action="store_true",
        help="Also generate dataset.yaml",
    )
    args = parser.parse_args()

    if not args.coco_json.exists():
        print(f"ERROR: COCO JSON not found: {args.coco_json}")
        sys.exit(1)
    if not args.class_mapping.exists():
        print(f"ERROR: Class mapping file not found: {args.class_mapping}")
        sys.exit(1)

    coco = load_coco_json(args.coco_json)
    class_mapping = load_class_mapping(args.class_mapping)

    print(f"Loaded {len(coco.get('images', []))} images, {len(coco.get('annotations', []))} annotations")
    print(f"Class mapping: {class_mapping}")

    report = convert_coco_to_yolo(coco, class_mapping, args.output_dir, args.skip_unmapped)

    print("\n--- Conversion Report ---")
    print(f"Total images: {report['total_images']}")
    print(f"Total annotations: {report['total_annotations']}")
    print(f"Converted: {report['converted_annotations']}")
    print(f"Skipped (unmapped): {report['skipped_unmapped']}")
    print(f"Skipped (invalid bbox): {report['skipped_invalid_bbox']}")
    print(f"Images with labels: {report['images_with_labels']}")
    print(f"Images without labels: {report['images_without_labels']}")
    print("\nClass distribution:")
    for name, count in sorted(report["class_distribution"].items()):
        print(f"  {name}: {count}")

    if args.generate_yaml:
        generate_dataset_yaml(args.output_dir, TARGET_CLASSES)

    # Save report
    report_path = args.output_dir / "conversion_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\nConversion report saved to: {report_path}")


if __name__ == "__main__":
    main()
