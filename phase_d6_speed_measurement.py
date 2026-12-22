#!/usr/bin/env python3
"""
SAUVC Phase D.6 — Measure pilot processing speed for accurate time estimates.
Read-only: uses existing 70 pilot images, no downloads, no Roboflow changes.
"""
import json
import os
import time
from pathlib import Path

import cv2
import numpy as np
from huggingface_hub import hf_hub_download

DATASET_ID = "jack-www/sauvc-v1"
PILOT_IMAGES_DIR = Path("outputs/reports/pilot_images")
METADATA_PATH = Path("outputs/reports/pilot_annotations/metadata_cache.jsonl")

CLASS_IDS = {"red_ball": 0, "blue_ball": 1, "gate_left": 2, "gate_right": 3,
             "red_drum": 4, "blue_drum": 5}
COLOUR_RANGES = {
    "red": (np.array([0, 100, 100]), np.array([10, 255, 255])),
    "red2": (np.array([160, 100, 100]), np.array([179, 255, 255])),
    "green": (np.array([40, 100, 100]), np.array([80, 255, 255])),
    "blue": (np.array([100, 100, 100]), np.array([130, 255, 255])),
}
COLOUR_THRESHOLD = 0.15

def coco_to_yolo_bbox(bbox, img_w, img_h):
    x, y, w, h = bbox
    return (
        round(max(0.0, min(1.0, (x + w / 2.0) / img_w)), 6),
        round(max(0.0, min(1.0, (y + h / 2.0) / img_h)), 6),
        round(max(0.0, min(1.0, w / img_w)), 6),
        round(max(0.0, min(1.0, h / img_h)), 6),
    )

def get_drum_colour_from_metadata(sample_id, metadata_records, instance_id):
    for rec in metadata_records:
        if rec.get("sample_id") == sample_id:
            for inst in rec.get("world_instances", []):
                if inst.get("instance_id") == instance_id:
                    colour = inst.get("color")
                    return colour if colour else "unknown"
    return "unknown"

def classify_golf_ball_colour(image, bbox):
    x_min, y_min, x_max, y_max = bbox
    x_min = max(0, x_min); y_min = max(0, y_min)
    x_max = min(image.shape[1], x_max); y_max = min(image.shape[0], y_max)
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

def split_gate_bbox_into_posts(x, y, w, h):
    mid_x = x + w // 2
    left_post = (x, y, max(1, mid_x - x), h)
    right_post = (mid_x, y, max(1, x + w - mid_x), h)
    return [left_post, right_post]

# Load manifest
manifest_path = Path("perception/annotation_review_tool/manifest.json")
with open(manifest_path) as f:
    manifest = json.load(f)

# Download metadata.jsonl once
print("[Step 1] Downloading metadata.jsonl...")
t0 = time.time()
meta_path = hf_hub_download(repo_id=DATASET_ID, filename="metadata.jsonl", repo_type="dataset")
all_metadata = []
with open(meta_path) as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            all_metadata.append(json.loads(line))
        except json.JSONDecodeError:
            continue
t1 = time.time()
print(f"  Loaded {len(all_metadata)} metadata records in {t1-t0:.1f}s")

# Process each pilot image and measure per-image time
print("\n[Step 2] Processing 70 pilot images with timing...")
timings = []
total_annotations = 0

for img in manifest["images"]:
    fname = Path(img["file_name"]).name
    split = img["split"]
    is_negative = img.get("negative", False)
    
    # Download image (measure download time)
    file_name = f"images/{fname}"
    t_download = time.time()
    try:
        local_path = hf_hub_download(repo_id=DATASET_ID, filename=file_name, repo_type="dataset")
        t_download = time.time() - t_download
    except Exception as e:
        print(f"  FAILED to download {fname}: {e}")
        continue
    
    image = cv2.imread(str(local_path))
    if image is None:
        print(f"  WARNING: Could not load {fname}")
        continue
    
    img_h, img_w = image.shape[:2]
    
    # Find metadata
    img_metadata = None
    for rec in all_metadata:
        if rec.get("file_name") == file_name:
            img_metadata = rec
            break
    
    # Annotate (measure annotation time)
    t_annotate = time.time()
    annotations = []
    
    if img_metadata and not is_negative:
        objs = img_metadata.get("objects", {})
        categories = objs.get("category", [])
        bboxes = objs.get("bbox_xywh", [])
        instance_ids = objs.get("instance_id", [])
        
        for i, cat in enumerate(categories):
            bbox = bboxes[i] if i < len(bboxes) else [0, 0, 0, 0]
            iid = instance_ids[i] if i < len(instance_ids) else None
            x, y, w, h = int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3])
            
            if cat == "drum":
                colour = get_drum_colour_from_metadata(img.get("sample_id", ""), all_metadata, iid)
                class_id = CLASS_IDS["red_drum"] if colour == "red" else CLASS_IDS["blue_drum"] if colour == "blue" else CLASS_IDS["red_drum"]
                yolo_bbox = coco_to_yolo_bbox([x, y, w, h], img_w, img_h)
                annotations.append({"class_id": class_id, "bbox_yolo": list(yolo_bbox)})
                
            elif cat == "golf_ball":
                colour = classify_golf_ball_colour(image, (x, y, x + w, y + h))
                class_id = CLASS_IDS["red_ball"] if colour == "red" else CLASS_IDS["blue_ball"] if colour == "blue" else CLASS_IDS["red_ball"]
                yolo_bbox = coco_to_yolo_bbox([x, y, w, h], img_w, img_h)
                annotations.append({"class_id": class_id, "bbox_yolo": list(yolo_bbox)})
                
            elif cat == "gate":
                posts = split_gate_bbox_into_posts(x, y, w, h)
                for j, (px, py, pw, ph) in enumerate(posts):
                    class_id = CLASS_IDS["gate_left"] if j == 0 else CLASS_IDS["gate_right"]
                    yolo_bbox = coco_to_yolo_bbox([px, py, pw, ph], img_w, img_h)
                    annotations.append({"class_id": class_id, "bbox_yolo": list(yolo_bbox)})
    
    t_annotate = time.time() - t_annotate
    total_annotations += len(annotations)
    
    timings.append({
        "file_name": fname,
        "split": split,
        "download_time": round(t_download, 2),
        "annotation_time": round(t_annotate, 2),
        "annotation_count": len(annotations),
        "negative": is_negative,
    })

# Summary
total_download = sum(t["download_time"] for t in timings)
total_annotate = sum(t["annotation_time"] for t in timings)
total_time = total_download + total_annotate
avg_per_image = total_time / len(timings)

print(f"\n{'='*70}")
print("PILOT PROCESSING SPEED MEASUREMENT RESULTS")
print(f"{'='*70}")
print(f"Images processed: {len(timings)}")
print(f"Total annotations: {total_annotations}")
print(f"Total download time: {total_download:.1f}s ({total_download/60:.1f} min)")
print(f"Total annotation time: {total_annotate:.1f}s ({total_annotate/60:.1f} min)")
print(f"Total pipeline time: {total_time:.1f}s ({total_time/60:.1f} min)")
print(f"Average per image: {avg_per_image:.2f}s")
print(f"Average download per image: {total_download/len(timings):.2f}s")
print(f"Average annotation per image: {total_annotate/len(timings):.2f}s")

# Extrapolate to 4,430 remaining images
remaining = 4430
extrapolated_download = total_download / len(timings) * remaining
extrapolated_annotate = total_annotate / len(timings) * remaining
extrapolated_total = extrapolated_download + extrapolated_annotate

print(f"\n{'='*70}")
print("EXTRAPOLATION TO 4,430 REMAINING IMAGES")
print(f"{'='*70}")
print(f"Estimated download time: {extrapolated_download/3600:.1f} hours")
print(f"Estimated annotation time: {extrapolated_annotate/3600:.1f} hours")
print(f"Estimated total pipeline time: {extrapolated_total/3600:.1f} hours")
print(f"  = {extrapolated_total/3600/24:.1f} days at continuous processing")
print(f"  = {extrapolated_total/3600/8:.1f} days at 8 hours/day")
print(f"  = {extrapolated_total/3600/40:.1f} weeks at 40 hours/week")

# Save measurements
report = {
    "timestamp": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime()),
    "pilot_images_processed": len(timings),
    "total_annotations": total_annotations,
    "total_download_time_s": round(total_download, 1),
    "total_annotation_time_s": round(total_annotate, 1),
    "total_pipeline_time_s": round(total_time, 1),
    "avg_per_image_s": round(avg_per_image, 2),
    "avg_download_per_image_s": round(total_download/len(timings), 2),
    "avg_annotation_per_image_s": round(total_annotate/len(timings), 2),
    "extrapolation": {
        "remaining_images": remaining,
        "estimated_download_hours": round(extrapolated_download/3600, 1),
        "estimated_annotation_hours": round(extrapolated_annotate/3600, 1),
        "estimated_total_hours": round(extrapolated_total/3600, 1),
        "estimated_days_continuous": round(extrapolated_total/3600/24, 1),
        "estimated_days_8hr": round(extrapolated_total/3600/8, 1),
        "estimated_weeks_40hr": round(extrapolated_total/3600/40, 1),
    },
    "per_image_timings": timings,
}

REPORT_PATH = Path("outputs/reports/pilot_annotations/phase_d6_speed_measurement.json")
REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(REPORT_PATH, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print(f"\nReport saved: {REPORT_PATH}")
print("\nNote: These measurements cover download + automatic annotation only.")
print("Human review time is additional and measured separately in Phase D.4.")
