import json
from pathlib import Path
from collections import Counter

report_path = Path("outputs/reports/pilot_annotations/auto_proposal_report.json")
with open(report_path) as f:
    report = json.load(f)

class_counter = Counter()
source_counter = Counter()
confidence_counter = Counter()

for img in report["images"]:
    for ann in img["annotations"]:
        class_counter[ann["class_name"]] += 1
        source_counter[ann["source"]] += 1
        confidence_counter[round(ann["confidence"], 1)] += 1

print("=== Class Distribution ===")
for cls, count in sorted(class_counter.items()):
    print(f"  {cls}: {count}")

print(f"\n=== Source Distribution ===")
for src, count in sorted(source_counter.items()):
    print(f"  {src}: {count}")

print(f"\n=== Confidence Distribution ===")
for conf, count in sorted(confidence_counter.items()):
    print(f"  {conf}: {count}")

print(f"\n=== Total Images: {report['total_images']} ===")
print(f"Total Annotations: {report['total_annotations']}")

# Check images with 0 annotations
zero_annot = [img for img in report["images"] if len(img["annotations"]) == 0]
print(f"\nImages with 0 annotations: {len(zero_annot)}")
for img in zero_annot:
    print(f"  {img['file_name']} (negative={img.get('negative', 'unknown')})")
