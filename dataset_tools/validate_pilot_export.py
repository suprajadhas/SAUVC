#!/usr/bin/env python3
"""
Validate pilot annotation exports.
"""
import json
from pathlib import Path
from collections import Counter

CLASS_IDS = {"red_ball": 0, "blue_ball": 1, "gate_left": 2, "gate_right": 3, "red_drum": 4, "blue_drum": 5}

ANNOTATED_IMAGES_DIR = Path("outputs/annotated_pilot/images")
YOLO_IMAGES_DIR = Path("outputs/pilot_yolo_export/images")
YOLO_LABELS_DIR = Path("outputs/pilot_yolo_export/labels")
DATA_YAML_PATH = Path("outputs/pilot_yolo_export/data.yaml")
CONTACT_SHEET_PATH = Path("outputs/annotated_pilot/contact_sheet.jpg")
ANNOTATION_SUMMARY_PATH = Path("outputs/annotated_pilot/annotation_summary.md")

errors = []

# 1. Check annotated images
annotated_images = list(ANNOTATED_IMAGES_DIR.glob("*.png"))
print(f"Annotated images: {len(annotated_images)}")
if len(annotated_images) != 70:
    errors.append(f"Expected 70 annotated images, got {len(annotated_images)}")

# 2. Check YOLO images
yolo_images = []
for split in ["train", "val", "test"]:
    split_dir = YOLO_IMAGES_DIR / split
    imgs = list(split_dir.glob("*.png"))
    yolo_images.extend(imgs)
    print(f"  YOLO images {split}: {len(imgs)}")
print(f"Total YOLO images: {len(yolo_images)}")
if len(yolo_images) != 70:
    errors.append(f"Expected 70 YOLO images, got {len(yolo_images)}")

# 3. Check YOLO labels
yolo_labels = []
for split in ["train", "val", "test"]:
    split_dir = YOLO_LABELS_DIR / split
    labels = list(split_dir.glob("*.txt"))
    yolo_labels.extend(labels)
    print(f"  YOLO labels {split}: {len(labels)}")
print(f"Total YOLO labels: {len(yolo_labels)}")
if len(yolo_labels) != 70:
    errors.append(f"Expected 70 YOLO labels, got {len(yolo_labels)}")

# 4. Validate all label files
total_annotations = 0
class_counts = Counter()
for label_file in yolo_labels:
    with open(label_file, "r") as f:
        lines = f.read().strip().split("\n") if f.read().strip() else []
    # Re-read since we consumed it
    with open(label_file, "r") as f:
        lines = f.read().strip().split("\n") if f.read().strip() else []
    # Actually let's just read once
    with open(label_file, "r") as f:
        content = f.read()
    lines = content.strip().split("\n") if content.strip() else []
    for line in lines:
        parts = line.split()
        if len(parts) != 5:
            errors.append(f"Invalid format in {label_file.name}: {line}")
            continue
        try:
            cid = int(parts[0])
            if cid not in CLASS_IDS.values():
                errors.append(f"Invalid class ID {cid} in {label_file.name}")
            cx = float(parts[1])
            cy = float(parts[2])
            w = float(parts[3])
            h = float(parts[4])
            if not (0 <= cx <= 1 and 0 <= cy <= 1 and 0 < w <= 1 and 0 < h <= 1):
                errors.append(f"Invalid bbox in {label_file.name}: {line}")
            total_annotations += 1
            class_counts[cid] += 1
        except ValueError:
            errors.append(f"Invalid numeric value in {label_file.name}: {line}")

print(f"\nTotal YOLO annotations: {total_annotations}")
if total_annotations != 353:
    errors.append(f"Expected 353 annotations, got {total_annotations}")

print(f"\nClass distribution:")
for cid in sorted(CLASS_IDS.values()):
    cname = [k for k, v in CLASS_IDS.items() if v == cid][0]
    print(f"  {cname} (ID {cid}): {class_counts.get(cid, 0)}")

# 5. Check data.yaml
if DATA_YAML_PATH.exists():
    content = DATA_YAML_PATH.read_text()
    print(f"\ndata.yaml exists: {DATA_YAML_PATH}")
    print(content[:200])
else:
    errors.append("data.yaml not found")

# 6. Check contact sheet
if CONTACT_SHEET_PATH.exists():
    print(f"Contact sheet exists: {CONTACT_SHEET_PATH} ({CONTACT_SHEET_PATH.stat().st_size} bytes)")
else:
    errors.append("Contact sheet not found")

# 7. Check annotation summary
if ANNOTATION_SUMMARY_PATH.exists():
    print(f"Annotation summary exists: {ANNOTATION_SUMMARY_PATH} ({ANNOTATION_SUMMARY_PATH.stat().st_size} bytes)")
else:
    errors.append("Annotation summary not found")

# 8. Split counts
split_counts = Counter()
for label_file in yolo_labels:
    split = label_file.parent.name
    split_counts[split] += 1
print(f"\nSplit counts (labels):")
for split in ["train", "val", "test"]:
    print(f"  {split}: {split_counts.get(split, 0)}")

# 9. Negative images (empty labels)
empty_labels = []
for label_file in yolo_labels:
    content = label_file.read_text().strip()
    if not content:
        empty_labels.append(label_file.name)
print(f"\nEmpty label files (negative images): {len(empty_labels)}")
if len(empty_labels) != 12:
    errors.append(f"Expected 12 empty labels, got {len(empty_labels)}")

print(f"\n{'='*40}")
if errors:
    print(f"VALIDATION FAILED - {len(errors)} errors:")
    for e in errors:
        print(f"  - {e}")
else:
    print("ALL VALIDATIONS PASSED")
