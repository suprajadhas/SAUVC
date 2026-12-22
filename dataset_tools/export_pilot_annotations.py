#!/usr/bin/env python3
"""
SAUVC 2027 - Export Pilot Annotations to Local Outputs

Exports the existing 70 pilot images and their 353 proposed annotation proposals
into local output files:
1. Annotated images with bounding boxes, class names and class IDs
2. YOLO-format .txt annotation files for every pilot image

Original images and annotations are NOT modified.

Output structure:
outputs/
├── annotated_pilot/
│   ├── images/          (70 annotated PNG images)
│   ├── contact_sheet.jpg
│   └── annotation_summary.md
└── pilot_yolo_export/
    ├── images/
    │   ├── train/
    │   ├── val/
    │   └── test/
    ├── labels/
    │   ├── train/
    │   ├── val/
    │   └── test/
    └── data.yaml
"""

from __future__ import annotations

import json
import shutil
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

# Paths
BASE = Path("outputs/reports")
PILOT_IMAGES_DIR = BASE / "pilot_images"
AUTO_PROPOSALS_DIR = BASE / "pilot_annotations" / "auto_proposals"
SELECTION_PATH = BASE / "pilot_image_selection.json"

# Output paths
ANNOTATED_PILOT_DIR = Path("outputs/annotated_pilot")
ANNOTATED_IMAGES_DIR = ANNOTATED_PILOT_DIR / "images"
CONTACT_SHEET_PATH = ANNOTATED_PILOT_DIR / "contact_sheet.jpg"
ANNOTATION_SUMMARY_PATH = ANNOTATED_PILOT_DIR / "annotation_summary.md"

YOLO_EXPORT_DIR = Path("outputs/pilot_yolo_export")
YOLO_IMAGES_DIR = YOLO_EXPORT_DIR / "images"
YOLO_LABELS_DIR = YOLO_EXPORT_DIR / "labels"
DATA_YAML_PATH = YOLO_EXPORT_DIR / "data.yaml"

# Six-class schema (FIXED)
CLASS_IDS: dict[str, int] = {
    "red_ball": 0,
    "blue_ball": 1,
    "gate_left": 2,
    "gate_right": 3,
    "red_drum": 4,
    "blue_drum": 5,
}

CLASS_NAMES: dict[int, str] = {v: k for k, v in CLASS_IDS.items()}

# Distinct colours for each class (BGR format for OpenCV)
CLASS_COLORS: dict[int, tuple[int, int, int]] = {
    0: (0, 0, 255),       # red_ball - red
    1: (255, 0, 0),       # blue_ball - blue
    2: (0, 165, 255),     # gate_left - orange
    3: (0, 255, 0),       # gate_right - green
    4: (128, 0, 128),     # red_drum - purple
    5: (255, 0, 255),     # blue_drum - magenta
}

FONT = cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE = 0.5
FONT_THICKNESS = 1
BOX_THICKNESS = 3
LABEL_PADDING = 5


def load_selection() -> dict:
    with open(SELECTION_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_auto_proposals() -> dict[str, list[dict]]:
    """Load all auto proposal YOLO label files."""
    proposals: dict[str, list[dict]] = {}
    if not AUTO_PROPOSALS_DIR.exists():
        return proposals
    for label_file in AUTO_PROPOSALS_DIR.glob("*.txt"):
        stem = label_file.stem
        annotations = []
        with open(label_file, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                if len(parts) != 5:
                    continue
                try:
                    class_id = int(parts[0])
                    x_center = float(parts[1])
                    y_center = float(parts[2])
                    w = float(parts[3])
                    h = float(parts[4])
                except ValueError:
                    continue
                annotations.append({
                    "line": line_num,
                    "class_id": class_id,
                    "class_name": CLASS_NAMES.get(class_id, f"unknown_{class_id}"),
                    "x_center": x_center,
                    "y_center": y_center,
                    "width": w,
                    "height": h,
                })
        proposals[stem] = annotations
    return proposals


def yolo_to_pixel_bbox(
    x_center: float, y_center: float, w: float, h: float,
    img_w: int, img_h: int
) -> tuple[int, int, int, int]:
    """Convert YOLO normalized bbox to pixel coordinates."""
    x_min = int((x_center - w / 2) * img_w)
    y_min = int((y_center - h / 2) * img_h)
    x_max = int((x_center + w / 2) * img_w)
    y_max = int((y_center + h / 2) * img_h)
    x_min = max(0, min(img_w, x_min))
    y_min = max(0, min(img_h, y_min))
    x_max = max(0, min(img_w, x_max))
    y_max = max(0, min(img_h, y_max))
    return x_min, y_min, x_max, y_max


def draw_annotation(
    image: np.ndarray, ann: dict, img_w: int, img_h: int
) -> None:
    """Draw a single annotation on the image."""
    x_min, y_min, x_max, y_max = yolo_to_pixel_bbox(
        ann["x_center"], ann["y_center"], ann["width"], ann["height"], img_w, img_h
    )
    class_id = ann["class_id"]
    class_name = ann["class_name"]
    color = CLASS_COLORS.get(class_id, (128, 128, 128))

    cv2.rectangle(image, (x_min, y_min), (x_max, y_max), color, BOX_THICKNESS)

    label = f"{class_name} (ID {class_id})"
    (label_w, label_h), _ = cv2.getTextSize(label, FONT, FONT_SCALE, FONT_THICKNESS)
    label_y = y_min - 10 if y_min - 10 > label_h else y_min + label_h + 10
    cv2.rectangle(
        image,
        (x_min, label_y - label_h - LABEL_PADDING),
        (x_min + label_w + LABEL_PADDING * 2, label_y + LABEL_PADDING),
        color, -1,
    )
    cv2.rectangle(
        image,
        (x_min, label_y - label_h - LABEL_PADDING),
        (x_min + label_w + LABEL_PADDING * 2, label_y + LABEL_PADDING),
        (0, 0, 0), 1,
    )
    cv2.putText(
        image, label,
        (x_min + LABEL_PADDING, label_y - LABEL_PADDING // 2),
        FONT, FONT_SCALE, (255, 255, 255), FONT_THICKNESS,
    )


def draw_image_info(
    image: np.ndarray, file_name: str, annotation_count: int,
    is_negative: bool, img_w: int, img_h: int
) -> None:
    """Draw image filename and annotation count info."""
    info_lines = [
        f"File: {file_name}",
        f"Size: {img_w}x{img_h}",
        f"Annotations: {annotation_count}",
        f"Status: {'NEGATIVE / NO TARGET DETECTED' if is_negative else 'UNVERIFIED AUTOMATIC PROPOSALS'}",
    ]
    y_offset = 30
    for i, line in enumerate(info_lines):
        y = y_offset + i * 25
        (text_w, text_h), _ = cv2.getTextSize(line, FONT, 0.6, 2)
        cv2.rectangle(image, (10, y - text_h - 5), (20 + text_w, y + 5), (0, 0, 0), -1)
        cv2.rectangle(image, (10, y - text_h - 5), (20 + text_w, y + 5), (255, 255, 255), 1)
        cv2.putText(image, line, (15, y - 5), FONT, 0.6, (0, 255, 0), 2)


def create_contact_sheet(
    images_info: list[dict], output_path: Path, title: str,
    cols: int = 7, thumb_w: int = 200, thumb_h: int = 150
) -> None:
    """Create a contact sheet from image info dicts."""
    if not images_info:
        sheet = np.zeros((thumb_h + 60, thumb_w * cols + 20, 3), dtype=np.uint8)
        cv2.putText(sheet, title, (20, 40), FONT, 1.0, (255, 255, 255), 2)
        cv2.putText(sheet, "No images", (20, 80), FONT, 0.7, (200, 200, 200), 1)
        cv2.imwrite(str(output_path), sheet)
        return

    rows = (len(images_info) + cols - 1) // cols
    sheet_h = rows * (thumb_h + 70) + 50
    sheet_w = cols * (thumb_w + 10)
    sheet = np.zeros((sheet_h, sheet_w, 3), dtype=np.uint8)

    cv2.putText(sheet, title, (10, 30), FONT, 1.0, (255, 255, 255), 2)

    proposals = load_auto_proposals()
    for idx, img_info in enumerate(images_info):
        row = idx // cols
        col = idx % cols
        x = 10 + col * (thumb_w + 10)
        y = 50 + row * (thumb_h + 70)

        img_path = PILOT_IMAGES_DIR / img_info["file_name"]
        img = cv2.imread(str(img_path))
        if img is None:
            continue

        img_h_orig, img_w_orig = img.shape[:2]
        thumb = cv2.resize(img, (thumb_w, thumb_h))

        stem = Path(img_info["file_name"]).stem
        img_annots = proposals.get(stem, [])
        is_negative = img_info.get("negative", len(img_annots) == 0)

        for ann in img_annots:
            draw_annotation(thumb, ann, img_w_orig, img_h_orig)

        th, tw = thumb.shape[:2]
        sheet[y:y + th, x:x + tw] = thumb

        info_y = y + th + 15
        cv2.putText(sheet, Path(img_info["file_name"]).name, (x, info_y), FONT, 0.4, (255, 255, 255), 1)
        count_text = f"Annots: {img_info['annotation_count']}"
        if img_info.get("negative", False):
            count_text += " | NEGATIVE"
        cv2.putText(sheet, count_text, (x, info_y + 15), FONT, 0.4, (0, 255, 0), 1)

    cv2.imwrite(str(output_path), sheet)


def main() -> None:
    print("=== SAUVC 2027 - Export Pilot Annotations ===\n")

    selection = load_selection()
    proposals = load_auto_proposals()

    # ========================================================================
    # Step 1: Create annotated images
    # ========================================================================
    ANNOTATED_IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    all_images_info = []
    total_annotations_drawn = 0
    class_distribution = Counter()

    for layout_id, layout_data in selection["selections"].items():
        split = layout_data["split"]
        for img in layout_data["images"]:
            sample_id = img["sample_id"]
            file_name = img["file_name"]
            img_w = img.get("width", 1920)
            img_h = img.get("height", 1200)
            is_negative = img.get("negative", False)

            src_path = PILOT_IMAGES_DIR / Path(file_name).name
            image = cv2.imread(str(src_path))
            if image is None:
                print(f"WARNING: Could not load image: {src_path}")
                continue

            img_annots = proposals.get(sample_id, [])

            # Draw annotations
            for ann in img_annots:
                draw_annotation(image, ann, img_w, img_h)
                total_annotations_drawn += 1
                class_distribution[ann["class_name"]] += 1

            # Draw image info overlay
            draw_image_info(image, Path(file_name).name, len(img_annots), is_negative, img_w, img_h)

            # Save annotated copy
            dst_path = ANNOTATED_IMAGES_DIR / Path(file_name).name
            cv2.imwrite(str(dst_path), image)

            all_images_info.append({
                "file_name": Path(file_name).name,
                "sample_id": sample_id,
                "split": split,
                "layout_id": layout_id,
                "variant_id": img.get("variant_id"),
                "negative": is_negative,
                "annotation_count": len(img_annots),
                "width": img_w,
                "height": img_h,
            })

    print(f"Annotated images saved: {len(all_images_info)}")
    print(f"Total annotations drawn: {total_annotations_drawn}")

    # ========================================================================
    # Step 2: Create contact sheet and annotation_summary.md
    # ========================================================================
    create_contact_sheet(all_images_info, CONTACT_SHEET_PATH, "SAUVC 2027 - All 70 Pilot Images (Annotated)", cols=7, thumb_w=200, thumb_h=150)

    # annotation_summary.md
    summary_lines = []
    summary_lines.append("# SAUVC 2027 - Pilot Annotation Summary")
    summary_lines.append("")
    summary_lines.append("**Date:** 2026-12-15")
    summary_lines.append("**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)")
    summary_lines.append("**Pilot Size:** 70 images")
    summary_lines.append("")
    summary_lines.append("## Image Counts")
    summary_lines.append("")
    summary_lines.append(f"- Total images: {len(all_images_info)}")
    summary_lines.append(f"- Images with annotations: {sum(1 for i in all_images_info if not i['negative'])}")
    summary_lines.append(f"- Negative images: {sum(1 for i in all_images_info if i['negative'])}")
    summary_lines.append(f"- Total annotations: {total_annotations_drawn}")
    summary_lines.append("")
    summary_lines.append("## Class Distribution")
    summary_lines.append("")
    summary_lines.append("| Class | ID | Count |")
    summary_lines.append("|-------|----|-------|")
    class_order = ["red_ball", "blue_ball", "gate_left", "gate_right", "red_drum", "blue_drum"]
    for cls in class_order:
        count = class_distribution.get(cls, 0)
        cid = CLASS_IDS[cls]
        summary_lines.append(f"| {cls} | {cid} | {count} |")
    summary_lines.append("")
    summary_lines.append("## Images by Split")
    summary_lines.append("")
    summary_lines.append("| Split | Images |")
    summary_lines.append("|-------|--------|")
    split_counts = Counter()
    for i in all_images_info:
        split_counts[i["split"]] += 1
    for split in ["train", "val", "test"]:
        summary_lines.append(f"| {split} | {split_counts.get(split, 0)} |")
    summary_lines.append("")
    summary_lines.append("## Per-Image Annotation Counts")
    summary_lines.append("")
    summary_lines.append("| File | Split | Layout | Variant | Negative | Annotations |")
    summary_lines.append("|------|-------|--------|---------|----------|-------------|")
    for i in all_images_info:
        summary_lines.append(
            f"| {i['file_name']} | {i['split']} | {i['layout_id']} | {i['variant_id']} | "
            f"{'Yes' if i['negative'] else 'No'} | {i['annotation_count']} |"
        )
    ANNOTATION_SUMMARY_PATH.write_text("\n".join(summary_lines), encoding="utf-8")

    print(f"Annotated images: {len(all_images_info)}")
    print(f"Contact sheet: {CONTACT_SHEET_PATH}")
    print(f"Annotation summary: {ANNOTATION_SUMMARY_PATH}")

    # ========================================================================
    # Step 3: Create YOLO export
    # ========================================================================
    YOLO_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    YOLO_LABELS_DIR.mkdir(parents=True, exist_ok=True)

    for split in ["train", "val", "test"]:
        (YOLO_IMAGES_DIR / split).mkdir(parents=True, exist_ok=True)
        (YOLO_LABELS_DIR / split).mkdir(parents=True, exist_ok=True)

    yolo_total_annotations = 0
    yolo_class_distribution = Counter()
    yolo_split_counts = Counter()
    yolo_empty_labels = 0

    for layout_id, layout_data in selection["selections"].items():
        split = layout_data["split"]
        for img in layout_data["images"]:
            sample_id = img["sample_id"]
            file_name = img["file_name"]
            is_negative = img.get("negative", False)

            src_path = PILOT_IMAGES_DIR / Path(file_name).name
            base_name = Path(file_name).stem

            # Copy image to YOLO export
            dst_img_path = YOLO_IMAGES_DIR / split / Path(file_name).name
            shutil.copy2(str(src_path), str(dst_img_path))
            yolo_split_counts[split] += 1

            # Create label file
            img_annots = proposals.get(sample_id, [])
            label_lines = []
            for ann in img_annots:
                cx, cy, w, h = ann["x_center"], ann["y_center"], ann["width"], ann["height"]
                class_id = ann["class_id"]
                label_lines.append(f"{class_id} {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}")
                yolo_class_distribution[ann["class_name"]] += 1
                yolo_total_annotations += 1

            label_path = YOLO_LABELS_DIR / split / f"{base_name}.txt"
            with open(label_path, "w", encoding="utf-8") as f:
                f.write("\n".join(label_lines))
                if label_lines:
                    f.write("\n")

            if not label_lines:
                yolo_empty_labels += 1

    # Create data.yaml
    data_yaml_content = f"""# SAUVC 2027 - Pilot Dataset (YOLO format)
# Class IDs are fixed: red_ball=0, blue_ball=1, gate_left=2, gate_right=3, red_drum=4, blue_drum=5

nc: 6
names:
  0: red_ball
  1: blue_ball
  2: gate_left
  3: gate_right
  4: red_drum
  5: blue_drum

train: images/train
val: images/val
test: images/test
"""
    DATA_YAML_PATH.write_text(data_yaml_content, encoding="utf-8")

    print(f"\nYOLO export complete:")
    print(f"  Images copied: {sum(yolo_split_counts.values())}")
    print(f"  Train: {yolo_split_counts.get('train', 0)}")
    print(f"  Val: {yolo_split_counts.get('val', 0)}")
    print(f"  Test: {yolo_split_counts.get('test', 0)}")
    print(f"  Total annotations: {yolo_total_annotations}")
    print(f"  Empty label files (negative images): {yolo_empty_labels}")
    print(f"  Class distribution:")
    for cls in class_order:
        count = yolo_class_distribution.get(cls, 0)
        print(f"    {cls} (ID {CLASS_IDS[cls]}): {count}")
    print(f"\nOutput directories:")
    print(f"  Annotated images: {ANNOTATED_IMAGES_DIR}")
    print(f"  Contact sheet: {CONTACT_SHEET_PATH}")
    print(f"  Annotation summary: {ANNOTATION_SUMMARY_PATH}")
    print(f"  YOLO export: {YOLO_EXPORT_DIR}")


if __name__ == "__main__":
    main()
