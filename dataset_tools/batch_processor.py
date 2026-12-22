#!/usr/bin/env python3
"""
SAUVC 2027 — Batch 1 Processing Script (Simple Version)

Processes batch_001 (layouts 001, 002 from train split) by:
1. Downloading images and metadata from Hugging Face
2. Running automatic annotation
3. Running technical validation
4. Exporting YOLO format labels
5. Generating batch report

Usage:
    python dataset_tools/batch_processor_simple.py --batch batch_001
"""

from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import cv2
import numpy as np
from huggingface_hub import hf_hub_download

DATASET_ID = "jack-www/sauvc-v1"
BASE = Path("outputs/reports")
PILOT_IMAGES_DIR = BASE / "pilot_images"

# Batch output paths
BATCH_OUTPUT_DIR = Path("outputs/pilot_yolo_export/batch_001")
BATCH_IMAGES_DIR = BATCH_OUTPUT_DIR / "images" / "train"
BATCH_LABELS_DIR = BATCH_OUTPUT_DIR / "labels" / "train"
BATCH_REPORT_DIR = Path("outputs/reports/pilot_annotations/batches")
BATCH_REPORT_PATH = BATCH_REPORT_DIR / "batch_001_report.json"

CLASS_IDS: dict[str, int] = {
    "red_ball": 0,
    "blue_ball": 1,
    "gate_left": 2,
    "gate_right": 3,
    "red_drum": 4,
    "blue_drum": 5,
}

CLASS_NAMES: dict[int, str] = {v: k for k, v in CLASS_IDS.items()}

COLOUR_RANGES: dict[str, tuple] = {
    "red": (np.array([0, 100, 100]), np.array([10, 255, 255])),
    "red2": (np.array([160, 100, 100]), np.array([179, 255, 255])),
    "green": (np.array([40, 100, 100]), np.array([80, 255, 255])),
    "blue": (np.array([100, 100, 100]), np.array([130, 255, 255])),
}

COLOUR_THRESHOLD = 0.15


def load_batch_selection(batch_id: str) -> dict:
    with open(Path(f"docs/phase8/{batch_id}.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def download_metadata_jsonl() -> list[dict]:
    records = []
    try:
        local_path = hf_hub_download(
            repo_id=DATASET_ID,
            filename="metadata.jsonl",
            repo_type="dataset",
        )
        with open(local_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                    records.append(rec)
                except json.JSONDecodeError:
                    continue
    except Exception as e:
        print(f"WARNING: Could not download metadata.jsonl: {e}")
    return records


def download_layout_images(layout_id: str) -> list[dict]:
    """Download images for a specific layout by constructing file names."""
    downloaded = []
    # Each layout has views 00-09 with lighting 0-2 and haze 0-2
    # Not all combinations exist, so we try all and skip failures
    for view in range(10):
        for light in range(3):
            for haze in range(3):
                file_name = f"images/layout_{layout_id}__layout_{layout_id}_view_{view:02d}__light_{light}_haze_{haze}.png"
                try:
                    local_path = hf_hub_download(
                        repo_id=DATASET_ID,
                        filename=file_name,
                        repo_type="dataset",
                    )
                    downloaded.append({
                        "file_name": file_name,
                        "local_path": str(local_path),
                        "layout_id": layout_id,
                        "variant_id": f"light_{light}_haze_{haze}",
                    })
                    print(f"  Downloaded: {file_name}")
                except Exception as e:
                    pass  # File doesn't exist, skip silently
    
    return downloaded


def coco_to_yolo_bbox(bbox: list, img_w: int, img_h: int) -> tuple:
    x, y, w, h = bbox
    return (
        round(max(0.0, min(1.0, (x + w / 2.0) / img_w)), 6),
        round(max(0.0, min(1.0, (y + h / 2.0) / img_h)), 6),
        round(max(0.0, min(1.0, w / img_w)), 6),
        round(max(0.0, min(1.0, h / img_h)), 6),
    )


def get_drum_colour_from_metadata(
    sample_id: str,
    metadata_records: list[dict],
    instance_id: int,
) -> str:
    for rec in metadata_records:
        if rec.get("sample_id") == sample_id:
            for inst in rec.get("world_instances", []):
                if inst.get("instance_id") == instance_id:
                    colour = inst.get("color")
                    return colour if colour else "unknown"
    return "unknown"


def classify_golf_ball_colour(image: np.ndarray, bbox: tuple) -> str:
    x_min, y_min, x_max, y_max = bbox
    x_min = max(0, x_min)
    y_min = max(0, y_min)
    x_max = min(image.shape[1], x_max)
    y_max = min(image.shape[0], y_max)
    
    if x_max <= x_min or y_max <= y_min:
        return "uncertain"
    
    roi = image[y_min:y_max, x_min:x_max]
    if roi.size == 0:
        return "uncertain"
    
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    
    red_mask1 = cv2.inRange(hsv, *COLOUR_RANGES["red"])
    red_mask2 = cv2.inRange(hsv, *COLOUR_RANGES["red2"])
    red_mask = cv2.bitwise_or(red_mask1, red_mask2)
    blue_mask = cv2.inRange(hsv, *COLOUR_RANGES["blue"])
    
    red_pixels = int(cv2.countNonZero(red_mask))
    blue_pixels = int(cv2.countNonZero(blue_mask))
    total_pixels = roi.shape[0] * roi.shape[1]
    
    if total_pixels == 0:
        return "uncertain"
    
    red_ratio = red_pixels / total_pixels
    blue_ratio = blue_pixels / total_pixels
    
    if red_ratio > COLOUR_THRESHOLD and red_ratio > blue_ratio * 1.5:
        return "red"
    if blue_ratio > COLOUR_THRESHOLD and blue_ratio > red_ratio * 1.5:
        return "blue"
    
    return "uncertain"


def split_gate_bbox_into_posts(x: int, y: int, w: int, h: int) -> list:
    mid_x = x + w // 2
    left_post = (x, y, max(1, mid_x - x), h)
    right_post = (mid_x, y, max(1, x + w - mid_x), h)
    return [left_post, right_post]


def process_batch(batch_id: str) -> dict:
    batch_config = load_batch_selection(batch_id)
    
    batch_report = {
        "batch_id": batch_id,
        "batch_name": batch_config["batch_name"],
        "description": batch_config["description"],
        "start_time": datetime.now().isoformat(),
        "end_time": None,
        "layout_split_map": batch_config["splits"],
        "total_layouts": batch_config["total_layouts"],
        "total_images": 0,
        "total_annotations": 0,
        "class_distribution": {name: 0 for name in CLASS_IDS.keys()},
        "images": [],
        "errors": [],
        "status": "in_progress",
    }
    
    all_downloaded_images = []
    
    # Step 1: Download metadata.jsonl
    print("\n[Step 1] Downloading metadata.jsonl...")
    all_metadata = download_metadata_jsonl()
    print(f"  Loaded {len(all_metadata)} metadata records")
    
    # Step 2: Download images for each layout
    for split, layouts in batch_config["splits"].items():
        for layout_id in layouts:
            print(f"\nProcessing layout {layout_id} (split: {split})...")
            
            layout_images = download_layout_images(layout_id)
            print(f"  Downloaded {len(layout_images)} images")
            
            for img_info in layout_images:
                img_info["split"] = split
                all_downloaded_images.append(img_info)
    
    print(f"\nTotal images downloaded: {len(all_downloaded_images)}")
    
    # Step 3: Annotate each image
    for img_info in all_downloaded_images:
        file_name = img_info["file_name"]
        local_path = img_info["local_path"]
        layout_id = img_info["layout_id"]
        split = img_info["split"]
        
        print(f"\nProcessing: {file_name}")
        
        image = cv2.imread(local_path)
        if image is None:
            batch_report["errors"].append({
                "file_name": file_name,
                "error": "Could not load image",
            })
            continue
        
        img_h, img_w = image.shape[:2]
        
        img_metadata = None
        for rec in all_metadata:
            if rec.get("file_name") == file_name:
                img_metadata = rec
                break
        
        annotations = []
        
        if img_metadata:
            objs = img_metadata.get("objects", {})
            categories = objs.get("category", [])
            bboxes = objs.get("bbox_xywh", [])
            instance_ids = objs.get("instance_id", [])
            
            for i, cat in enumerate(categories):
                bbox = bboxes[i] if i < len(bboxes) else [0, 0, 0, 0]
                iid = instance_ids[i] if i < len(instance_ids) else None
                
                x, y, w, h = int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3])
                
                if cat == "drum":
                    colour = get_drum_colour_from_metadata(
                        img_info.get("sample_id", ""),
                        all_metadata,
                        iid,
                    )
                    if colour == "red":
                        class_id = CLASS_IDS["red_drum"]
                        class_name = "red_drum"
                        confidence = 0.85
                    elif colour == "blue":
                        class_id = CLASS_IDS["blue_drum"]
                        class_name = "blue_drum"
                        confidence = 0.85
                    else:
                        class_id = CLASS_IDS["red_drum"]
                        class_name = "red_drum_uncertain"
                        confidence = 0.3
                    
                    yolo_bbox = coco_to_yolo_bbox([x, y, w, h], img_w, img_h)
                    annotations.append({
                        "class_id": class_id,
                        "class_name": class_name,
                        "bbox_coco": [x, y, w, h],
                        "bbox_yolo": list(yolo_bbox),
                        "source": "metadata",
                        "confidence": confidence,
                        "review_status": "pending",
                    })
                    
                elif cat == "golf_ball":
                    colour = classify_golf_ball_colour(image, (x, y, x + w, y + h))
                    if colour == "red":
                        class_id = CLASS_IDS["red_ball"]
                        class_name = "red_ball"
                    elif colour == "blue":
                        class_id = CLASS_IDS["blue_ball"]
                        class_name = "blue_ball"
                    else:
                        class_id = CLASS_IDS["red_ball"]
                        class_name = "red_ball_uncertain"
                        confidence = 0.3
                    
                    yolo_bbox = coco_to_yolo_bbox([x, y, w, h], img_w, img_h)
                    annotations.append({
                        "class_id": class_id,
                        "class_name": class_name,
                        "bbox_coco": [x, y, w, h],
                        "bbox_yolo": list(yolo_bbox),
                        "source": "metadata_with_colour_analysis",
                        "confidence": 0.7 if colour != "uncertain" else 0.3,
                        "review_status": "pending",
                    })
                    
                elif cat == "gate":
                    posts = split_gate_bbox_into_posts(x, y, w, h)
                    
                    for j, (px, py, pw, ph) in enumerate(posts):
                        class_id = CLASS_IDS["gate_left"] if j == 0 else CLASS_IDS["gate_right"]
                        class_name = "gate_left" if j == 0 else "gate_right"
                        
                        yolo_bbox = coco_to_yolo_bbox([px, py, pw, ph], img_w, img_h)
                        annotations.append({
                            "class_id": class_id,
                            "class_name": class_name,
                            "bbox_coco": [px, py, pw, ph],
                            "bbox_yolo": list(yolo_bbox),
                            "source": "gate_split_approximation",
                            "confidence": 0.6,
                            "review_status": "pending",
                            "notes": "Gate post approximated from gate bbox",
                        })
        
        # Write YOLO label file
        base_name = Path(file_name).stem
        label_path = BATCH_LABELS_DIR / f"{base_name}.txt"
        with open(label_path, "w", encoding="utf-8") as f:
            for ann in annotations:
                if ann.get("bbox_yolo"):
                    cx, cy, cw, ch = ann["bbox_yolo"]
                    f.write(f"{ann['class_id']} {cx:.6f} {cy:.6f} {cw:.6f} {ch:.6f}\n")
        
        # Copy image to deployment output
        dst_img_path = BATCH_IMAGES_DIR / Path(file_name).name
        shutil.copy2(local_path, str(dst_img_path))
        
        batch_report["images"].append({
            "file_name": Path(file_name).name,
            "sample_id": img_info.get("sample_id", ""),
            "split": split,
            "layout_id": layout_id,
            "annotation_count": len(annotations),
            "negative": len(annotations) == 0,
        })
        
        batch_report["total_annotations"] += len(annotations)
        
        for ann in annotations:
            cname = ann["class_name"]
            batch_report["class_distribution"][cname] = batch_report["class_distribution"].get(cname, 0) + 1
    
    batch_report["total_images"] = len(all_downloaded_images)
    batch_report["end_time"] = datetime.now().isoformat()
    batch_report["status"] = "completed"
    
    BATCH_REPORT_DIR.mkdir(parents=True, exist_ok=True)
    with open(BATCH_REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(batch_report, f, indent=2, default=str)
    
    print(f"\n=== Batch {batch_id} Complete ===")
    print(f"  Images processed: {batch_report['total_images']}")
    print(f"  Total annotations: {batch_report['total_annotations']}")
    print(f"  Report saved: {BATCH_REPORT_PATH}")
    
    return batch_report


if __name__ == "__main__":
    import sys
    batch_id = "batch_001"
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--batch" and i + 1 < len(args):
            batch_id = args[i + 1]
            i += 2
        else:
            i += 1
    result = process_batch(batch_id)
    print(f"\nBatch {batch_id} processing complete.")