#!/usr/bin/env python3
"""
Audit existing 70-image pilot export and verify split consistency.
"""
import json
from pathlib import Path
from collections import Counter

BASE = Path("outputs/reports")
SELECTION_PATH = BASE / "pilot_image_selection.json"
ANNOTATED_IMAGES_DIR = Path("outputs/annotated_pilot/images")
YOLO_EXPORT_DIR = Path("outputs/pilot_yolo_export")

def main():
    print("=== Pilot Export Audit ===\n")
    
    # Load selection
    with open(SELECTION_PATH) as f:
        selection = json.load(f)
    
    print("1. Selection file:")
    print(f"   Total images: {selection['total_selected']}")
    print(f"   Layouts: {selection['layout_split_map']}")
    
    # Count images per split from selection
    split_counts = Counter()
    layout_counts = Counter()
    for layout_id, layout_data in selection["selections"].items():
        split = layout_data["split"]
        count = layout_data["count"]
        split_counts[split] += count
        layout_counts[layout_id] = count
        print(f"   {layout_id} ({split}): {count} images")
    
    print(f"\n   Split totals: {dict(split_counts)}")
    
    # Check annotated images directory
    annotated_images = list(ANNOTATED_IMAGES_DIR.glob("*.png"))
    print(f"\n2. Annotated images directory:")
    print(f"   Files found: {len(annotated_images)}")
    
    # Check YOLO export
    print(f"\n3. YOLO export directory:")
    for split in ["train", "val", "test"]:
        img_dir = YOLO_EXPORT_DIR / "images" / split
        label_dir = YOLO_EXPORT_DIR / "labels" / split
        img_count = len(list(img_dir.glob("*.png"))) if img_dir.exists() else 0
        label_count = len(list(label_dir.glob("*.txt"))) if label_dir.exists() else 0
        print(f"   {split}: {img_count} images, {label_count} labels")
    
    # Check data.yaml
    data_yaml = YOLO_EXPORT_DIR / "data.yaml"
    print(f"\n4. data.yaml exists: {data_yaml.exists()}")
    
    # Check contact sheet
    contact_sheet = Path("outputs/annotated_pilot/contact_sheet.jpg")
    print(f"5. Contact sheet exists: {contact_sheet.exists()}")
    
    # Verify split consistency between selection and YOLO export
    print(f"\n6. Split consistency check:")
    split_consistent = True
    for layout_id, layout_data in selection["selections"].items():
        split = layout_data["split"]
        count = layout_data["count"]
        # Count images in YOLO export for this split
        split_img_dir = YOLO_EXPORT_DIR / "images" / split
        split_label_dir = YOLO_EXPORT_DIR / "labels" / split
        img_count = len(list(split_img_dir.glob("*.png"))) if split_img_dir.exists() else 0
        label_count = len(list(split_label_dir.glob("*.txt"))) if split_label_dir.exists() else 0
        status = "OK" if img_count == count and label_count == count else "MISMATCH"
        if status == "MISMATCH":
            split_consistent = False
        print(f"   {layout_id} ({split}): selection={count}, images={img_count}, labels={label_count} -> {status}")
    
    print(f"\n   Split consistency: {'PASS' if split_consistent else 'FAIL'}")
    
    # Count total annotations in YOLO labels
    total_annotations = 0
    class_counts = Counter()
    for label_file in (YOLO_EXPORT_DIR / "labels").rglob("*.txt"):
        with open(label_file) as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) == 5:
                    cid = int(parts[0])
                    total_annotations += 1
                    class_counts[cid] += 1
    
    print(f"\n7. Total annotations in YOLO labels: {total_annotations}")
    print(f"   Class distribution:")
    class_names = {0: "red_ball", 1: "blue_ball", 2: "gate_left", 3: "gate_right", 4: "red_drum", 5: "blue_drum"}
    for cid in sorted(class_counts.keys()):
        print(f"      {class_names[cid]} (ID {cid}): {class_counts[cid]}")
    
    print(f"\n=== Audit Complete ===")

if __name__ == "__main__":
    main()