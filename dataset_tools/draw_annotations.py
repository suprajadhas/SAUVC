#!/usr/bin/env python3
"""
SAUVC 2027 - Visual Annotation Drawing Script

Draws proposed bounding boxes and class labels on pilot images.
Original images are NEVER modified - annotated copies are saved separately.

Six-class schema (FIXED):
0: red_ball, 1: blue_ball, 2: gate_left, 3: gate_right, 4: red_drum, 5: blue_drum
"""

from __future__ import annotations

import json
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple

import cv2
import numpy as np

# Paths
BASE = Path("outputs/reports")
PILOT_IMAGES_DIR = BASE / "pilot_images"
AUTO_PROPOSALS_DIR = BASE / "pilot_annotations" / "auto_proposals"
OUTPUT_DIR = BASE / "annotated_pilot"
OUTPUT_IMAGES_DIR = OUTPUT_DIR / "images"

# Six-class schema (FIXED - never change)
CLASS_IDS: Dict[str, int] = {
    "red_ball": 0,
    "blue_ball": 1,
    "gate_left": 2,
    "gate_right": 3,
    "red_drum": 4,
    "blue_drum": 5,
}

CLASS_NAMES: Dict[int, str] = {v: k for k, v in CLASS_IDS.items()}

# Distinct colours for each class (BGR format for OpenCV)
CLASS_COLORS: Dict[int, Tuple[int, int, int]] = {
    0: (0, 0, 255),      # red_ball - red
    1: (255, 0, 0),      # blue_ball - blue
    2: (0, 165, 255),    # gate_left - orange
    3: (0, 255, 0),      # gate_right - green
    4: (128, 0, 128),    # red_drum - purple
    5: (255, 0, 255),    # blue_drum - magenta
}

# Font settings
FONT = cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE = 0.5
FONT_THICKNESS = 1
BOX_THICKNESS = 3
LABEL_PADDING = 5


def load_auto_proposals() -> Dict[str, List[Dict[str, Any]]]:
    """Load all auto proposal YOLO label files."""
    proposals: Dict[str, List[Dict[str, Any]]] = {}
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
) -> Tuple[int, int, int, int]:
    """Convert YOLO normalized bbox to pixel coordinates."""
    x_min = int((x_center - w / 2) * img_w)
    y_min = int((y_center - h / 2) * img_h)
    x_max = int((x_center + w / 2) * img_w)
    y_max = int((y_center + h / 2) * img_h)
    # Clamp to image bounds
    x_min = max(0, min(img_w, x_min))
    y_min = max(0, min(img_h, y_min))
    x_max = max(0, min(img_w, x_max))
    y_max = max(0, min(img_h, y_max))
    return x_min, y_min, x_max, y_max


def draw_annotation(
    image: np.ndarray,
    ann: Dict[str, Any],
    img_w: int,
    img_h: int,
    is_uncertain: bool = False,
) -> None:
    """Draw a single annotation on the image."""
    x_min, y_min, x_max, y_max = yolo_to_pixel_bbox(
        ann["x_center"], ann["y_center"], ann["width"], ann["height"], img_w, img_h
    )
    class_id = ann["class_id"]
    class_name = ann["class_name"]
    color = CLASS_COLORS.get(class_id, (128, 128, 128))

    # Draw bounding box
    cv2.rectangle(image, (x_min, y_min), (x_max, y_max), color, BOX_THICKNESS)

    # Prepare label text
    label = f"{class_name} (ID {class_id})"
    if is_uncertain:
        label += " UNVERIFIED"

    # Draw label background
    (label_w, label_h), _ = cv2.getTextSize(label, FONT, FONT_SCALE, FONT_THICKNESS)
    label_y = y_min - 10 if y_min - 10 > label_h else y_min + label_h + 10
    cv2.rectangle(
        image,
        (x_min, label_y - label_h - LABEL_PADDING),
        (x_min + label_w + LABEL_PADDING * 2, label_y + LABEL_PADDING),
        color,
        -1,  # filled
    )
    cv2.rectangle(
        image,
        (x_min, label_y - label_h - LABEL_PADDING),
        (x_min + label_w + LABEL_PADDING * 2, label_y + LABEL_PADDING),
        (0, 0, 0),
        1,
    )

    # Draw label text
    cv2.putText(
        image,
        label,
        (x_min + LABEL_PADDING, label_y - LABEL_PADDING // 2),
        FONT,
        FONT_SCALE,
        (255, 255, 255),
        FONT_THICKNESS,
    )


def draw_image_info(
    image: np.ndarray,
    file_name: str,
    annotation_count: int,
    is_negative: bool,
    img_w: int,
    img_h: int,
) -> None:
    """Draw image filename and annotation count info at top-left."""
    info_lines = [
        f"File: {file_name}",
        f"Size: {img_w}x{img_h}",
        f"Annotations: {annotation_count}",
        f"Status: {'NEGATIVE / NO TARGET DETECTED' if is_negative else 'UNVERIFIED AUTOMATIC PROPOSALS'}",
    ]

    y_offset = 30
    for i, line in enumerate(info_lines):
        y = y_offset + i * 25
        # Background
        (text_w, text_h), _ = cv2.getTextSize(line, FONT, 0.6, 2)
        cv2.rectangle(image, (10, y - text_h - 5), (20 + text_w, y + 5), (0, 0, 0), -1)
        cv2.rectangle(image, (10, y - text_h - 5), (20 + text_w, y + 5), (255, 255, 255), 1)
        cv2.putText(image, line, (15, y - 5), FONT, 0.6, (0, 255, 0), 2)


def draw_all_annotations() -> Dict[str, Any]:
    """Draw annotations on all pilot images."""
    proposals = load_auto_proposals()
    
    OUTPUT_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    
    report: Dict[str, Any] = {
        "version": "1.0",
        "total_images": 0,
        "total_annotations_drawn": 0,
        "class_distribution": {name: 0 for name in CLASS_IDS.keys()},
        "images": [],
        "errors": [],
        "missing_images": [],
    }
    
    # Get all pilot images sorted
    image_files = sorted(PILOT_IMAGES_DIR.glob("*.png"))
    
    for img_path in image_files:
        stem = img_path.stem
        img_annots = proposals.get(stem, [])
        
        image = cv2.imread(str(img_path))
        if image is None:
            report["errors"].append(f"Could not load image: {img_path.name}")
            report["missing_images"].append(img_path.name)
            continue
        
        img_h, img_w = image.shape[:2]
        is_negative = len(img_annots) == 0
        
        # Draw each annotation
        for ann in img_annots:
            draw_annotation(image, ann, img_w, img_h, is_uncertain=True)
            report["total_annotations_drawn"] += 1
            cid = ann["class_id"]
            cname = CLASS_NAMES.get(cid, f"unknown_{cid}")
            report["class_distribution"][cname] = report["class_distribution"].get(cname, 0) + 1
        
        # Draw image info overlay
        draw_image_info(image, img_path.name, len(img_annots), is_negative, img_w, img_h)
        
        # Save annotated copy
        output_path = OUTPUT_IMAGES_DIR / img_path.name
        cv2.imwrite(str(output_path), image)
        
        report["total_images"] += 1
        report["images"].append({
            "file_name": img_path.name,
            "sample_id": stem,
            "annotation_count": len(img_annots),
            "is_negative": is_negative,
            "width": img_w,
            "height": img_h,
        })
    
    return report


def create_class_legend() -> None:
    """Create class_legend.txt with class IDs and names."""
    lines = []
    lines.append("SAUVC 2027 - Six-Class Schema (FIXED)")
    lines.append("=" * 50)
    lines.append("")
    lines.append("Class ID | Class Name   | BGR Colour")
    lines.append("-" * 45)
    for name, cid in sorted(CLASS_IDS.items(), key=lambda x: x[1]):
        color = CLASS_COLORS[cid]
        lines.append(f"{cid:8d} | {name:12s} | BGR({color[0]}, {color[1]}, {color[2]})")
    lines.append("")
    lines.append("Colour codes (OpenCV BGR):")
    lines.append("  Red_ball (0):    Red")
    lines.append("  Blue_ball (1):   Blue")
    lines.append("  Gate_left (2):   Orange")
    lines.append("  Gate_right (3):  Green")
    lines.append("  Red_drum (4):    Purple")
    lines.append("  Blue_drum (5):   Magenta")
    lines.append("")
    lines.append("All annotations are UNVERIFIED automatic proposals.")
    lines.append("Human review required before use in training.")
    
    legend_path = OUTPUT_DIR / "class_legend.txt"
    legend_path.write_text("\n".join(lines), encoding="utf-8")


def create_annotation_summary(report: Dict[str, Any]) -> None:
    """Create annotation_summary.json with per-image and per-class counts."""
    summary = {
        "version": "1.0",
        "total_images": report["total_images"],
        "total_annotations_drawn": report["total_annotations_drawn"],
        "class_distribution": report["class_distribution"],
        "images": report["images"],
        "errors": report["errors"],
        "missing_images": report["missing_images"],
    }
    summary_path = OUTPUT_DIR / "annotation_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, default=str)


def create_contact_sheet(
    images: List[Dict[str, Any]],
    output_path: Path,
    title: str,
    cols: int = 5,
    thumb_w: int = 320,
    thumb_h: int = 240,
) -> None:
    """Create a contact sheet from a list of image info dicts."""
    if not images:
        # Create empty contact sheet
        sheet = np.zeros((thumb_h + 60, thumb_w * cols + 20, 3), dtype=np.uint8)
        cv2.putText(sheet, title, (20, 40), FONT, 1.0, (255, 255, 255), 2)
        cv2.putText(sheet, "No images", (20, 80), FONT, 0.7, (200, 200, 200), 1)
        cv2.imwrite(str(output_path), sheet)
        return
    
    rows = (len(images) + cols - 1) // cols
    sheet_h = rows * (thumb_h + 70) + 50
    sheet_w = cols * (thumb_w + 10)
    sheet = np.zeros((sheet_h, sheet_w, 3), dtype=np.uint8)
    
    # Title
    cv2.putText(sheet, title, (10, 30), FONT, 1.0, (255, 255, 255), 2)
    
    for idx, img_info in enumerate(images):
        row = idx // cols
        col = idx % cols
        x = 10 + col * (thumb_w + 10)
        y = 50 + row * (thumb_h + 70)
        
        # Load and resize thumbnail
        img_path = PILOT_IMAGES_DIR / img_info["file_name"]
        img = cv2.imread(str(img_path))
        if img is None:
            continue
        thumb = cv2.resize(img, (thumb_w, thumb_h))
        
        # Draw annotations on thumbnail
        stem = Path(img_info["file_name"]).stem
        img_annots = load_auto_proposals().get(stem, [])
        img_h_orig, img_w_orig = img.shape[:2]
        is_negative = len(img_annots) == 0
        for ann in img_annots:
            draw_annotation(thumb, ann, img_w_orig, img_h_orig, is_uncertain=True)
        
        # Place thumbnail on sheet using actual thumbnail dimensions
        th, tw = thumb.shape[:2]
        sheet[y:y + th, x:x + tw] = thumb
        
        # Draw info text below thumbnail
        info_y = y + thumb_h + 15
        cv2.putText(sheet, Path(img_info["file_name"]).name, (x, info_y), FONT, 0.4, (255, 255, 255), 1)
        count_text = f"Annots: {img_info['annotation_count']}"
        if img_info["is_negative"]:
            count_text += " | NEGATIVE"
        cv2.putText(sheet, count_text, (x, info_y + 15), FONT, 0.4, (0, 255, 0), 1)
    
    cv2.imwrite(str(output_path), sheet)


def create_all_contact_sheets() -> None:
    """Create main contact sheet and per-class contact sheets."""
    images_info = []
    for img_path in sorted(PILOT_IMAGES_DIR.glob("*.png")):
        stem = img_path.stem
        img_annots = load_auto_proposals().get(stem, [])
        is_negative = len(img_annots) == 0
        images_info.append({
            "file_name": img_path.name,
            "sample_id": stem,
            "annotation_count": len(img_annots),
            "is_negative": is_negative,
            "annotations": img_annots,
        })
    
    # Main contact sheet (all images)
    create_contact_sheet(
        images_info,
        OUTPUT_DIR / "contact_sheet.jpg",
        "SAUVC 2027 - All 70 Pilot Images (Annotated)",
        cols=7,
        thumb_w=200,
        thumb_h=150,
    )
    
    # Per-class contact sheets
    class_groups = {
        "golf_balls": ("red_ball", "blue_ball"),
        "gate_posts": ("gate_left", "gate_right"),
        "drums": ("red_drum", "blue_drum"),
        "negatives": None,  # Special case: images with 0 annotations
    }
    
    for group_name, classes in class_groups.items():
        if classes is None:
            # Negative images
            group_images = [i for i in images_info if i["is_negative"]]
        else:
            group_images = []
            for i in images_info:
                for ann in i["annotations"]:
                    if ann["class_name"] in classes:
                        group_images.append(i)
                        break
        
        create_contact_sheet(
            group_images,
            OUTPUT_DIR / f"contact_sheet_{group_name}.jpg",
            f"SAUVC 2027 - {group_name.replace('_', ' ').title()}",
            cols=6,
            thumb_w=220,
            thumb_h=165,
        )


def main() -> None:
    print("=== SAUVC 2027 - Visual Annotation Drawing ===")
    print()
    
    report = draw_all_annotations()
    
    create_class_legend()
    create_annotation_summary(report)
    create_all_contact_sheets()
    
    print(f"\n=== Annotation Drawing Complete ===")
    print(f"Total images processed: {report['total_images']}")
    print(f"Total annotations drawn: {report['total_annotations_drawn']}")
    print(f"Errors: {len(report['errors'])}")
    print(f"Missing images: {len(report['missing_images'])}")
    print(f"\nClass distribution:")
    for name, count in sorted(report["class_distribution"].items(), key=lambda x: CLASS_IDS.get(x[0], 99)):
        print(f"  {name} (ID {CLASS_IDS[name]}): {count}")
    print(f"\nOutput directory: {OUTPUT_DIR}")
    print(f"  Images: {OUTPUT_IMAGES_DIR}")
    print(f"  Contact sheet: {OUTPUT_DIR / 'contact_sheet.jpg'}")
    print(f"  Class legend: {OUTPUT_DIR / 'class_legend.txt'}")
    print(f"  Annotation summary: {OUTPUT_DIR / 'annotation_summary.json'}")


if __name__ == "__main__":
    main()
