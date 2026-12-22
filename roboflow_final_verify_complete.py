#!/usr/bin/env python3
"""Final complete verification of all 70 images and annotations."""
import json
import os
import time
from pathlib import Path
from roboflow import Roboflow

api_key = os.environ.get("ROBOFLOW_API_KEY")
if not api_key:
    print("ERROR: ROBOFLOW_API_KEY not set")
    raise SystemExit(1)

rf = Roboflow(api_key=api_key)
project = rf.workspace().project("sauvc-2027-six-class")

# Load local manifest
manifest_path = Path("perception/annotation_review_tool/manifest.json")
with open(manifest_path) as f:
    manifest = json.load(f)

LOCAL_CLASS_MAP = {0: "red_ball", 1: "blue_ball", 2: "gate_left", 3: "gate_right", 4: "red_drum", 5: "blue_drum"}

# Get all images
search_results = project.search()
print(f"Total images in Roboflow: {len(search_results)}")

# Check duplicates
from collections import Counter
names = [img.get("name", "") for img in search_results]
name_counts = Counter(names)
dupes = {n: c for n, c in name_counts.items() if c > 1}
print(f"Duplicate filenames: {len(dupes)}")

rf_images = {}
for img in search_results:
    rf_images[img.get("name", "")] = img.get("id", "")

# Verify all 70 present
local_files = {Path(img["file_name"]).name for img in manifest["images"]}
missing = local_files - set(rf_images.keys())
extra = set(rf_images.keys()) - local_files
print(f"Missing from Roboflow: {len(missing)}")
print(f"Extra in Roboflow: {len(extra)}")

# Verify annotations for all non-negative images
LABELS_DIR = Path("outputs/reports/pilot_annotations/auto_proposals")

class_dist = {}
total_boxes = 0
images_verified = 0
negative_verified = 0
issues = []

for img in manifest["images"]:
    fname = Path(img["file_name"]).name
    is_negative = img.get("negative", False)
    
    if fname not in rf_images:
        issues.append(f"{fname}: NOT in Roboflow")
        continue
    
    iid = rf_images[fname]
    try:
        detail = project.image(iid)
        if not detail:
            issues.append(f"{fname}: project.image() returned None")
            continue
        
        ann_data = detail.get("annotation")
        if ann_data is None:
            if is_negative:
                negative_verified += 1
            else:
                issues.append(f"{fname}: non-negative image has no annotation data")
            continue
        
        boxes = ann_data.get("boxes", [])
        
        if is_negative:
            if len(boxes) == 0:
                negative_verified += 1
            else:
                issues.append(f"{fname}: negative image has {len(boxes)} boxes")
        else:
            images_verified += 1
            total_boxes += len(boxes)
            for box in boxes:
                label = str(box.get("label", ""))
                class_dist[label] = class_dist.get(label, 0) + 1
                
    except Exception as e:
        issues.append(f"{fname}: error - {e}")

# Compare class counts with local
local_counts = {}
for img in manifest["images"]:
    for ann in img.get("annotations", []):
        if "error" in ann:
            continue
        cid = ann.get("class_id")
        if cid is not None:
            local_counts[cid] = local_counts.get(cid, 0) + 1

print(f"\n{'='*60}")
print("FINAL VERIFICATION RESULTS")
print(f"{'='*60}")
print(f"  Total images: {len(search_results)} (expected 70)")
print(f"  Duplicate filenames: {len(dupes)}")
print(f"  Missing from Roboflow: {len(missing)}")
print(f"  Extra in Roboflow: {len(extra)}")
print(f"  Negative images verified: {negative_verified} (expected 12)")
print(f"  Non-negative images verified: {images_verified}")
print(f"  Total boxes in Roboflow: {total_boxes}")
print(f"  Issues: {len(issues)}")

print(f"\n  Local class counts: {dict(sorted(local_counts.items()))}")
print(f"  Roboflow class counts: {dict(sorted(class_dist.items(), key=lambda x: int(x[0]))) }")

# Check match
match = True
for cid in range(6):
    lc = local_counts.get(cid, 0)
    rc = class_dist.get(str(cid), 0)
    status = "OK" if lc == rc else "MISMATCH"
    print(f"    Class {cid} ({LOCAL_CLASS_MAP[cid]}): local={lc}, roboflow={rc} [{status}]")
    if lc != rc:
        match = False

print(f"\n  Issues: {len(issues)}")
for issue in issues[:10]:
    print(f"    {issue}")

all_ok = len(search_results) == 70 and len(dupes) == 0 and len(missing) == 0 and len(extra) == 0 and negative_verified == 12 and match and len(issues) == 0
print(f"\n  ALL CHECKS PASSED: {all_ok}")

# Save final report
report = {
    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "project_id": project.id,
    "total_images": len(search_results),
    "duplicate_filenames": dupes,
    "missing_from_roboflow": list(missing),
    "extra_in_roboflow": list(extra),
    "negative_images_verified": negative_verified,
    "non_negative_images_verified": images_verified,
    "total_boxes": total_boxes,
    "local_class_counts": {str(k): v for k, v in sorted(local_counts.items())},
    "roboflow_class_counts": class_dist,
    "class_counts_match": match,
    "issues": issues,
    "all_checks_passed": all_ok,
    "rf_image_ids": rf_images,
}

REPORT_PATH = Path("outputs/reports/pilot_annotations/roboflow_final_verification_complete.json")
REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(REPORT_PATH, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print(f"\nFinal report saved: {REPORT_PATH}")
print("\n=== PART D COMPLETE ===")
