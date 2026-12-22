#!/usr/bin/env python3
"""
SAUVC 2027 - Automatic Annotation Generator (Phase 2)

Generates proposed annotations for the 70 pilot images using:
- Existing metadata.jsonl annotations (COCO format) for drums and golf balls
- Metadata colour mapping for drum red/blue classification
- HSV colour analysis for golf ball colour classification
- Gate bbox splitting into left/right posts (approximation for human review)

Output: YOLO format labels in outputs/reports/pilot_annotations/auto_proposals/
Original annotations are NEVER overwritten.

Six-class schema (FIXED - never change):
0: red_ball, 1: blue_ball, 2: gate_left, 3: gate_right, 4: red_drum, 5: blue_drum
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
import yaml

# Paths
BASE = Path("outputs/reports")
SELECTION_PATH = BASE / "pilot_image_selection.json"
METADATA_JSONL = Path.home() / ".cache" / "huggingface" / "hub" / "datasets--jack-www--sauvc-v1" / "snapshots" / "3bb650d06862e1c4e41548f4e304447333511671" / "metadata.jsonl"
IMAGES_DIR = BASE / "pilot_images"
OUTPUT_DIR = BASE / "pilot_annotations" / "auto_proposals"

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

# Colour ranges in HSV (OpenCV: H in [0,179], S,V in [0,255])
COLOUR_RANGES: Dict[str, Tuple[np.ndarray, np.ndarray]] = {
    "red": (np.array([0, 100, 100]), np.array([10, 255, 255])),
    "red2": (np.array([160, 100, 100]), np.array([179, 255, 255])),
    "green": (np.array([40, 100, 100]), np.array([80, 255, 255])),
    "blue": (np.array([100, 100, 100]), np.array([130, 255, 255])),
}

COLOUR_THRESHOLD = 0.15  # min fraction of ROI pixels matching colour


def load_selection() -> Dict[str, Any]:
    with open(BASE / "pilot_image_selection.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_metadata_jsonl() -> Dict[str, Dict[str, Any]]:
    records: Dict[str, Dict[str, Any]] = {}
    with open(METADATA_JSONL, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                records[rec.get("sample_id", "")] = rec
            except json.JSONDecodeError:
                continue
    return records


def load_metadata_cache() -> Dict[str, Dict[str, Any]]:
    """Load cached per-image metadata JSON files keyed by sample_id."""
    records: Dict[str, Dict[str, Any]] = {}
    cache_base = Path.home() / ".cache" / "huggingface" / "hub" / "datasets--jack-www--sauvc-v1"
    snapshots = list(cache_base.glob("snapshots/*"))
    if not snapshots:
        return records
    snapshot_dir = snapshots[0]
    meta_dir = snapshot_dir / "metadata"
    if not meta_dir.exists():
        return records
    for json_file in meta_dir.glob("*.json"):
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            records[data.get("sample_id", json_file.stem)] = data
        except Exception:
            continue
    return records


def coco_to_yolo_bbox(
    bbox: List[float], img_w: int, img_h: int
) -> Tuple[float, float, float, float]:
    """Convert COCO [x, y, w, h] to YOLO [x_center, y_center, w, h] normalized."""
    x, y, w, h = bbox
    x_center = (x + w / 2.0) / img_w
    y_center = (y + h / 2.0) / img_h
    w_norm = w / img_w
    h_norm = h / img_h
    return (
        round(max(0.0, min(1.0, x_center)), 6),
        round(max(0.0, min(1.0, y_center)), 6),
        round(max(0.0, min(1.0, w_norm)), 6),
        round(max(0.0, min(1.0, h_norm)), 6),
    )


def get_drum_colour_from_metadata(
    sample_id: str,
    metadata_cache: Dict[str, Dict[str, Any]],
    instance_id: Optional[int],
) -> Optional[str]:
    """Get drum colour from per-image metadata JSON by instance_id."""
    if instance_id is None:
        return None
    meta_data = metadata_cache.get(sample_id)
    if meta_data is None:
        return None
    for inst in meta_data.get("world_instances", []):
        if inst.get("instance_id") == instance_id:
            colour = inst.get("color")
            return colour if colour else None
    return None


def classify_golf_ball_colour(
    image: np.ndarray, bbox: Tuple[int, int, int, int]
) -> str:
    """
    Classify golf ball colour using HSV analysis within the bounding box.

    Returns: "red", "blue", or "uncertain"
    """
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


def split_gate_bbox_into_posts(
    x: int, y: int, w: int, h: int
) -> List[Tuple[int, int, int, int]]:
    """
    Split a gate bounding box into left and right post approximations.

    The gate bbox covers the full gate including both posts and the top bar.
    We split it vertically: left half → gate_left post approximation,
    right half → gate_right post approximation.

    This is an approximation for human review - the human reviewer should
    refine the post bounding boxes.

    Returns: [(left_post_bbox), (right_post_bbox)] where each is (x, y, w, h)
    """
    mid_x = x + w // 2

    # Left post: left half of gate bbox
    left_post = (x, y, max(1, mid_x - x), h)

    # Right post: right half of gate bbox
    right_post = (mid_x, y, max(1, x + w - mid_x), h)

    return [left_post, right_post]


def generate_annotations_for_image(
    image_path: Path,
    sample_id: str,
    split: str,
    layout_id: str,
    metadata_jsonl: Dict[str, Dict[str, Any]],
    metadata_cache: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Generate automatic annotation proposals for a single image.

    Returns a dict with image info, annotations, and validation notes.
    """
    image = cv2.imread(str(image_path))
    if image is None:
        return {
            "sample_id": sample_id,
            "file_name": image_path.name,
            "error": "Could not load image",
            "annotations": [],
        }

    img_h, img_w = image.shape[:2]

    result: Dict[str, Any] = {
        "sample_id": sample_id,
        "file_name": image_path.name,
        "split": split,
        "layout_id": layout_id,
        "width": img_w,
        "height": img_h,
        "annotations": [],
        "notes": [],
    }

    # Get existing annotations from metadata.jsonl
    jsonl_rec = metadata_jsonl.get(sample_id)
    if jsonl_rec is None:
        result["notes"].append("No metadata.jsonl record found")
        return result

    objs = jsonl_rec.get("objects", {})
    categories = objs.get("category", [])
    bboxes = objs.get("bbox_xywh", [])
    instance_ids = objs.get("instance_id", [])
    object_ids = objs.get("object_id", [])

    # Track which categories we've seen
    has_drum = False
    has_golf_ball = False
    has_gate = False

    # Process each existing annotation
    for i, cat in enumerate(categories):
        bbox = bboxes[i] if i < len(bboxes) else [0, 0, 0, 0]
        iid = instance_ids[i] if i < len(instance_ids) else None
        oid = object_ids[i] if i < len(object_ids) else "unknown"

        x, y, w, h = int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3])

        if cat == "drum":
            has_drum = True
            # Use metadata colour to propose red_drum/blue_drum
            colour = get_drum_colour_from_metadata(sample_id, metadata_cache, iid)
            if colour == "red":
                class_id = CLASS_IDS["red_drum"]
                class_name = "red_drum"
                confidence = 0.85
                notes = f"Metadata colour=red, instance_id={iid}"
            elif colour == "blue":
                class_id = CLASS_IDS["blue_drum"]
                class_name = "blue_drum"
                confidence = 0.85
                notes = f"Metadata colour=blue, instance_id={iid}"
            else:
                class_id = CLASS_IDS["red_drum"]
                class_name = "red_drum_uncertain"
                confidence = 0.3
                notes = f"Drum colour unknown - needs visual verification"

            yolo_bbox = coco_to_yolo_bbox([x, y, w, h], img_w, img_h)
            result["annotations"].append({
                "class_id": class_id,
                "class_name": class_name,
                "bbox_coco": [x, y, w, h],
                "bbox_yolo": list(yolo_bbox),
                "source": "metadata",
                "confidence": confidence,
                "notes": notes,
                "review_status": "pending",
            })

        elif cat == "golf_ball":
            has_golf_ball = True
            # Classify colour using HSV analysis
            colour = classify_golf_ball_colour(image, (x, y, x + w, y + h))

            if colour == "red":
                class_id = CLASS_IDS["red_ball"]
                class_name = "red_ball"
                confidence = 0.7
            elif colour == "blue":
                class_id = CLASS_IDS["blue_ball"]
                class_name = "blue_ball"
                confidence = 0.7
            else:
                class_id = CLASS_IDS["red_ball"]
                class_name = "red_ball_uncertain"
                confidence = 0.3

            yolo_bbox = coco_to_yolo_bbox([x, y, w, h], img_w, img_h)
            result["annotations"].append({
                "class_id": class_id,
                "class_name": class_name,
                "bbox_coco": [x, y, w, h],
                "bbox_yolo": list(yolo_bbox),
                "source": "metadata_with_colour_analysis",
                "confidence": confidence,
                "notes": f"Golf ball colour={colour} - needs visual confirmation",
                "review_status": "pending",
            })

        elif cat == "gate":
            has_gate = True
            # Split gate bbox into left/right post approximations
            posts = split_gate_bbox_into_posts(x, y, w, h)

            # Left post → gate_left
            lp_x, lp_y, lp_w, lp_h = posts[0]
            yolo_lp = coco_to_yolo_bbox([lp_x, lp_y, lp_w, lp_h], img_w, img_h)
            result["annotations"].append({
                "class_id": CLASS_IDS["gate_left"],
                "class_name": "gate_left",
                "bbox_coco": [lp_x, lp_y, lp_w, lp_h],
                "bbox_yolo": list(yolo_lp),
                "source": "gate_split_approximation",
                "confidence": 0.6,
                "notes": "Left post approximated from gate bbox - needs human refinement",
                "review_status": "pending",
            })

            # Right post → gate_right
            rp_x, rp_y, rp_w, rp_h = posts[1]
            yolo_rp = coco_to_yolo_bbox([rp_x, rp_y, rp_w, rp_h], img_w, img_h)
            result["annotations"].append({
                "class_id": CLASS_IDS["gate_right"],
                "class_name": "gate_right",
                "bbox_coco": [rp_x, rp_y, rp_w, rp_h],
                "bbox_yolo": list(yolo_rp),
                "source": "gate_split_approximation",
                "confidence": 0.6,
                "notes": "Right post approximated from gate bbox - needs human refinement",
                "review_status": "pending",
            })
            result["notes"].append("Gate split into left/right post approximations")

        elif cat in ("flare", "marker", "pinger"):
            # Non-target classes - preserve info but don't assign six-class label
            result["notes"].append(f"Non-target category '{cat}' preserved, not in six-class schema")

        else:
            result["notes"].append(f"Unknown category '{cat}' - not processed")

    return result


def main() -> None:
    selection = load_selection()
    metadata_jsonl = load_metadata_jsonl()
    metadata_cache = load_metadata_cache()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    all_results: List[Dict[str, Any]] = []

    for layout_id, layout_data in selection["selections"].items():
        split = layout_data["split"]
        print(f"\nProcessing {layout_id} ({split}): {layout_data['count']} images")

        for img in layout_data["images"]:
            sample_id = img["sample_id"]
            file_name = img["file_name"]
            image_path = IMAGES_DIR / Path(file_name).name

            result = generate_annotations_for_image(
                image_path, sample_id, split, layout_id,
                metadata_jsonl, metadata_cache,
            )
            all_results.append(result)

            # Write YOLO label file
            stem = Path(file_name).stem
            label_path = OUTPUT_DIR / f"{stem}.txt"
            with open(label_path, "w", encoding="utf-8") as f:
                lines = []
                for ann in result["annotations"]:
                    if ann.get("bbox_yolo"):
                        cx, cy, w, h = ann["bbox_yolo"]
                        lines.append(
                            f"{ann['class_id']} {cx} {cy} {w} {h}"
                        )
                f.write("\n".join(lines))
                if lines:
                    f.write("\n")

            print(f"  {file_name}: {len(result['annotations'])} annotations")

    # Save comprehensive report
    report = {
        "version": "1.0",
        "total_images": len(all_results),
        "total_annotations": sum(len(r["annotations"]) for r in all_results),
        "class_map": CLASS_IDS,
        "images": all_results,
    }

    report_path = BASE / "pilot_annotations" / "auto_proposal_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)

    print(f"\n=== Automatic Annotation Complete ===")
    print(f"Total images: {report['total_images']}")
    print(f"Total annotations: {report['total_annotations']}")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
