#!/usr/bin/env python3
"""
SAUVC 2027 — Batch Report Generator

Generates a batch processing report after batch processing is complete.
"""

from __future__ import annotations

import json
from pathlib import Path
from collections import Counter

BASE = Path("outputs/reports")
BATCH_REPORT_DIR = Path("outputs/reports/pilot_annotations/batches")

def generate_batch_report(batch_id: str) -> dict:
    """Generate a batch report from the batch output directory."""
    batch_dir = Path(f"outputs/pilot_yolo_export/batch_{batch_id}")
    
    # Count images per split
    split_counts = {}
    total_images = 0
    total_annotations = 0
    class_distribution = {}
    
    for split in ["train", "val", "test"]:
        img_dir = Path(f"outputs/pilot_yolo_export/images/{split}/batch_{batch_id}")
        label_dir = Path(f"outputs/pilot_yolo_export/labels/{split}/batch_{batch_id}")
        
        img_count = len(list(img_dir.glob("*.png"))) if img_dir.exists() else 0
        label_count = len(list(label_dir.glob("*.txt"))) if label_dir.exists() else 0
        
        total_images += img_count
        
        # Count annotations in label files
        if label_dir.exists():
            for label_file in label_dir.glob("*.txt"):
                with open(label_file, "r") as f:
                    for line in f:
                        parts = line.strip().split()
                        if len(parts) == 5:
                            total_annotations += 1
                            cid = int(parts[0])
                            class_distribution[cid] = class_distribution.get(cid, 0) + 1
        
        split_counts[split] = {
            "images": img_count,
            "labels": label_count,
        }
    
    report = {
        "batch_id": batch_id,
        "total_images": total_images,
        "total_annotations": total_annotations,
        "split_counts": split_counts,
        "class_distribution": class_distribution,
        "status": "completed",
    }
    
    return report

if __name__ == "__main__":
    import sys
    batch_id = sys.argv[1] if len(sys.argv) > 1 else "batch_001"
    report = generate_batch_report(batch_id)
    print(json.dumps(report, indent=2))
    
    # Save report
    report_path = Path(f"outputs/reports/pilot_annotations/batches/batch_{batch_id}_report.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"\nReport saved: {report_path}")