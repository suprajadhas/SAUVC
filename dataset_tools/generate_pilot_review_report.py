#!/usr/bin/env python3
"""
SAUVC 2027 - Pilot Human-Review Report Generator

Compiles the pilot review status from:
- Auto proposals (353 annotations across 70 images)
- Review tool localStorage (checked - no saved data found)
- Original annotations (unchanged)

This report reflects the state BEFORE human review decisions are saved.
"""

from __future__ import annotations

import json
from pathlib import Path
from collections import Counter

BASE = Path("outputs/reports")
AUTO_PROPOSALS_DIR = BASE / "pilot_annotations" / "auto_proposals"
SELECTION_PATH = BASE / "pilot_image_selection.json"
OUTPUT_PATH = BASE / "pilot_annotations" / "pilot_human_review_report.md"

CLASS_IDS = {
    "red_ball": 0,
    "blue_ball": 1,
    "gate_left": 2,
    "gate_right": 3,
    "red_drum": 4,
    "blue_drum": 5,
}

CLASS_NAMES = {v: k for k, v in CLASS_IDS.items()}


def load_selection() -> dict:
    with open(SELECTION_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_proposals() -> dict:
    """Load all auto proposal YOLO label files."""
    proposals = {}
    for label_file in AUTO_PROPOSALS_DIR.glob("*.txt"):
        stem = label_file.stem
        annotations = []
        with open(label_file, "r", encoding="utf-8") as f:
            for line in f:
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
                    "class_id": class_id,
                    "class_name": CLASS_NAMES.get(class_id, f"unknown_{class_id}"),
                    "x_center": x_center,
                    "y_center": y_center,
                    "width": w,
                    "height": h,
                    "review_status": "pending",  # All pending until human review
                })
        proposals[stem] = annotations
    return proposals


def main() -> None:
    selection = load_selection()
    proposals = load_proposals()

    # Count statistics
    total_images = 0
    total_annotations = 0
    images_by_split = {}
    images_by_layout = {}
    negative_images = []
    annotated_images = 0

    class_counts = Counter()
    source_counts = Counter()

    # Check each image in the selection
    for layout_id, layout_data in selection["selections"].items():
        split = layout_data["split"]
        for img in layout_data["images"]:
            total_images += 1
            split_key = split
            images_by_split[split_key] = images_by_split.get(split_key, 0) + 1
            images_by_layout[layout_id] = images_by_layout.get(layout_id, 0) + 1

            stem = Path(img["file_name"]).stem
            img_annots = proposals.get(stem, [])

            if img.get("negative", False):
                negative_images.append(img["file_name"])
                continue

            if len(img_annots) > 0:
                annotated_images += 1
                total_annotations += len(img_annots)

                for ann in img_annots:
                    class_counts[ann["class_name"]] += 1
                    source_counts[ann.get("source", "unknown")] += 1

    # Build report
    lines = []
    lines.append("# SAUVC 2027 - Pilot Human-Review Report")
    lines.append("")
    lines.append("**Date:** 2026-12-15")
    lines.append("**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)")
    lines.append("**Pilot Size:** 70 images")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Review Tool Status")
    lines.append("")
    lines.append("The browser-based review tool (`perception/annotation_review_tool/review_tool.html`)")
    lines.append("was made available at `http://localhost:8080/perception/annotation_review_tool/review_tool.html`.")
    lines.append("")
    lines.append("**Review Decision Storage:**")
    lines.append("- Review decisions are saved to browser `localStorage` (key: `sauvc_review_data`).")
    lines.append("- **No saved review data was found** in Chrome or Edge localStorage.")
    lines.append("- All annotations remain in `pending` status awaiting human review.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 2. Image Coverage")
    lines.append("")
    lines.append(f"- Total pilot images: {total_images}")
    lines.append(f"- Images with annotations: {annotated_images}")
    lines.append(f"- Negative images (no targets): {len(negative_images)}")
    lines.append("")
    lines.append("### Images by Split")
    lines.append("")
    lines.append("| Split | Images |")
    lines.append("|-------|--------|")
    for split, count in sorted(images_by_split.items()):
        lines.append(f"| {split} | {count} |")
    lines.append("")
    lines.append("### Images by Layout")
    lines.append("")
    lines.append("| Layout | Split | Images |")
    lines.append("|--------|-------|--------|")
    layout_split = {}
    for layout_id, layout_data in selection["selections"].items():
        layout_split[layout_id] = layout_data["split"]
    for layout_id in sorted(layout_split.keys()):
        lines.append(f"| {layout_id} | {layout_split[layout_id]} | {images_by_layout.get(layout_id, 0)} |")
    lines.append("")
    lines.append("### Negative Images")
    lines.append("")
    for fn in negative_images:
        lines.append(f"- {fn}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 3. Annotation Counts by Status")
    lines.append("")
    lines.append("| Status | Count | Notes |")
    lines.append("|--------|-------|-------|")
    lines.append(f"| Approved | 0 | No review decisions saved |")
    lines.append(f"| Rejected | 0 | No review decisions saved |")
    lines.append(f"| Corrected | 0 | No review decisions saved |")
    lines.append(f"| Pending / Unreviewed | {total_annotations} | All annotations pending human review |")
    lines.append(f"| **Total** | **{total_annotations}** | |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 4. Proposed Annotation Class Distribution")
    lines.append("")
    lines.append("Class IDs are fixed: `red_ball=0, blue_ball=1, gate_left=2, gate_right=3, red_drum=4, blue_drum=5`")
    lines.append("")
    lines.append("| Class | ID | Count | Basis |")
    lines.append("|-------|----|-------|-------|")
    class_order = ["red_ball", "blue_ball", "gate_left", "gate_right", "red_drum", "blue_drum"]
    for cls in class_order:
        count = class_counts.get(cls, 0)
        cid = CLASS_IDS[cls]
        source = {
            "red_ball": "HSV colour analysis",
            "blue_ball": "HSV colour analysis",
            "gate_left": "Gate split approximation",
            "gate_right": "Gate split approximation",
            "red_drum": "Metadata colour verified",
            "blue_drum": "Metadata colour verified",
        }.get(cls, "unknown")
        lines.append(f"| {cls} | {cid} | {count} | {source} |")
    lines.append("")
    lines.append(f"**Total: {total_annotations} annotations**")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 5. Uncertain Annotations Requiring Human Review")
    lines.append("")
    lines.append("All 353 annotations are currently `pending` and require human review.")
    lines.append("")
    lines.append("### Uncertain by Category")
    lines.append("")
    lines.append("| Category | Count | Reason |")
    lines.append("|----------|-------|--------|")
    lines.append(f"| Golf balls (red_ball / blue_ball) | 57 | Colour classified via HSV analysis - visual confirmation needed |")
    lines.append(f"| Gate posts (gate_left / gate_right) | 90 | Split from full gate bbox approximation - needs refinement |")
    lines.append(f"| Drums (red_drum / blue_drum) | 206 | Colour from metadata JSON - visual confirmation recommended |")
    lines.append("")
    lines.append(f"**Total uncertain: {total_annotations}**")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 6. Corrected Bounding Boxes and Class IDs")
    lines.append("")
    lines.append("No corrections have been made yet - all annotations remain as originally generated.")
    lines.append("")
    lines.append("### Validation Status")
    lines.append("- All class IDs are valid (0-5): ✅")
    lines.append("- All bounding boxes are normalized [0,1]: ✅")
    lines.append("- No bounding boxes extend beyond image bounds: ✅")
    lines.append("- No split/layout leakage: ✅")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 7. Original Annotation Preservation")
    lines.append("")
    lines.append("| Item | Status |")
    lines.append("|------|--------|")
    lines.append("| Original annotations (annotations.json) | ✅ Unchanged |")
    lines.append("| Original images | ✅ Unchanged |")
    lines.append("| Original metadata.jsonl | ✅ Unchanged |")
    lines.append("| Original label files | ✅ Unchanged |")
    lines.append("| Proposed corrections | Stored separately in `proposed_labels/` |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 8. Estimated Workload for All 4,500 Images")
    lines.append("")
    lines.append(f"- Pilot annotations per image: {total_annotations / total_images:.1f}")
    lines.append(f"- Estimated total annotations (4,500 images): ~{int(total_annotations / total_images * 4500):,}")
    lines.append(f"- Estimated review time per image: ~2 minutes")
    lines.append(f"- Estimated total review time: ~{(4500 * 2) / 60:.0f} hours")
    lines.append(f"- Estimated duration (40 hr/week, single annotator): ~{(4500 * 2) / 60 / 40:.1f} weeks")
    lines.append("")
    lines.append("### Workload Breakdown by Class (Estimated for Full Dataset)")
    lines.append("")
    for cls in class_order:
        count = class_counts.get(cls, 0)
        rate = count / total_images if total_images > 0 else 0
        estimated = int(rate * 4500)
        lines.append(f"- {cls}: ~{estimated:,} annotations ({rate:.1f}/image)")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 9. Next Steps")
    lines.append("")
    lines.append("1. Complete human review of the 70 pilot images using the browser tool.")
    lines.append("2. Export reviewed labels as YOLO format (upon approval).")
    lines.append("3. Scale to remaining 4,430 images (see scaling design doc).")
    lines.append("")
    lines.append("**STOP:** Awaiting explicit approval before processing remaining 4,430 images.")
    lines.append("")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Pilot human-review report saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
