#!/usr/bin/env python3
"""
Generate manifest.json for the Human Annotation Review Tool.

Reads:
- outputs/reports/pilot_image_selection.json (image list, splits, layouts, categories)
- outputs/reports/pilot_annotations/labels/ (existing YOLO labels)
- outputs/reports/pilot_annotations/proposed_labels/ (proposed verified drum labels)

Writes:
- perception/annotation_review_tool/manifest.json (manifest for the browser tool)
"""

from __future__ import annotations

import json
from pathlib import Path

BASE = Path("outputs/reports")
SELECTION_PATH = BASE / "pilot_image_selection.json"
LABELS_DIR = BASE / "pilot_annotations" / "auto_proposals"
IMAGES_DIR = BASE / "pilot_images"
OUTPUT_DIR = Path("perception/annotation_review_tool")
OUTPUT_PATH = OUTPUT_DIR / "manifest.json"

CLASS_MAP = {
    0: "red_ball",
    1: "blue_ball",
    2: "gate_left",
    3: "gate_right",
    4: "red_drum",
    5: "blue_drum",
}


def parse_yolo_label(label_path: Path, img_w: int, img_h: int) -> list:
    """Parse a YOLO label file into a list of annotation dicts."""
    annotations = []
    if not label_path.exists():
        return annotations
    with open(label_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 5:
                continue
            class_id = int(parts[0])
            x_center = float(parts[1])
            y_center = float(parts[2])
            w = float(parts[3])
            h = float(parts[4])
            # Convert normalized to pixel coordinates
            x_min = (x_center - w / 2) * img_w
            y_min = (y_center - h / 2) * img_h
            x_max = (x_center + w / 2) * img_w
            y_max = (y_center + h / 2) * img_h
            annotations.append({
                "class_id": class_id,
                "class_name": CLASS_MAP.get(class_id, f"unknown_{class_id}"),
                "x_min": round(x_min, 1),
                "y_min": round(y_min, 1),
                "x_max": round(x_max, 1),
                "y_max": round(y_max, 1),
                "x_center": x_center,
                "y_center": y_center,
                "width": w,
                "height": h,
                "source": "existing",
                "review_status": "pending",
            })
    return annotations


def main() -> None:
    with open(SELECTION_PATH, "r", encoding="utf-8") as f:
        selection = json.load(f)

    manifest = {
        "version": "1.0",
        "total_images": selection["total_selected"],
        "class_map": CLASS_MAP,
        "images": [],
    }

    for layout_id, layout_data in selection["selections"].items():
        split = layout_data["split"]
        for img in layout_data["images"]:
            sample_id = img["sample_id"]
            file_name = img["file_name"]  # e.g., images/layout_000__layout_000_view_00__light_0_haze_0.png
            stem = Path(file_name).stem

            # Determine label file path (auto_proposals only)
            label_path = LABELS_DIR / f"{stem}.txt"

            img_w = img.get("width", 1920)
            img_h = img.get("height", 1200)

            annotations = parse_yolo_label(label_path, img_w, img_h)

            # If no annotations exist but image is not negative, mark as needs_review
            if not annotations and not img.get("negative", False):
                annotations.append({
                    "class_id": None,
                    "class_name": "needs_annotation",
                    "x_min": 0, "y_min": 0, "x_max": img_w, "y_max": img_h,
                    "x_center": 0.5, "y_center": 0.5,
                    "width": 1.0, "height": 1.0,
                    "source": "placeholder",
                    "review_status": "pending",
                    "needs_annotation": True,
                })

            manifest["images"].append({
                "sample_id": sample_id,
                "file_name": file_name,
                "image_path": f"/outputs/reports/pilot_images/{Path(file_name).name}",
                "split": split,
                "layout_id": layout_id,
                "variant_id": img.get("variant_id"),
                "negative": img.get("negative", False),
                "width": img_w,
                "height": img_h,
                "categories": img.get("categories", []),
                "annotations": annotations,
            })

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"Manifest generated: {OUTPUT_PATH}")
    print(f"Total images: {manifest['total_images']}")
    print(f"Images in manifest: {len(manifest['images'])}")

    # Count annotations
    total_annots = sum(len(img["annotations"]) for img in manifest["images"])
    print(f"Total annotations: {total_annots}")


if __name__ == "__main__":
    main()
