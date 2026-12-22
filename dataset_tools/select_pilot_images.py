#!/usr/bin/env python3
"""
Select the exact pilot images from metadata.jsonl based on the pilot plan criteria.

Layouts: layout_000, layout_010 (train); layout_003, layout_013 (val); layout_004, layout_014 (test)
Variants: light_0_haze_0, light_1_haze_1, light_2_haze_2, light_0_haze_2
Per layout: 3 gate, 3 drum, 3 golf_ball, 2 negative, up to 2 mixed

An image can count toward multiple categories (e.g., gate+drum counts for both).
Final selection is deduplicated so each image appears only once.

Output: pilot_image_selection.json with exact file names, URLs, splits, layouts
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Set

METADATA_JSONL = Path.home() / ".cache" / "huggingface" / "hub" / "datasets--jack-www--sauvc-v1" / "snapshots" / "3bb650d06862e1c4e41548f4e304447333511671" / "metadata.jsonl"

OUTPUT_PATH = Path("outputs/reports/pilot_image_selection.json")

# Approved layouts and their splits
LAYOUT_SPLIT_MAP: Dict[str, str] = {
    "layout_000": "train",
    "layout_010": "train",
    "layout_003": "val",
    "layout_013": "val",
    "layout_004": "test",
    "layout_014": "test",
}

# Approved variants
APPROVED_VARIANTS: Set[str] = {
    "light_0_haze_0",
    "light_1_haze_1",
    "light_2_haze_2",
    "light_0_haze_2",
}

# Target counts per layout
TARGETS_PER_LAYOUT: Dict[str, int] = {
    "gate": 3,
    "drum": 3,
    "golf_ball": 3,
    "negative": 2,
    "mixed": 2,
}


def load_metadata_jsonl() -> List[Dict[str, Any]]:
    """Load all metadata.jsonl records."""
    records: List[Dict[str, Any]] = []
    with open(METADATA_JSONL, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                records.append(rec)
            except json.JSONDecodeError:
                continue
    return records


def filter_records(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Filter records for approved layouts and variants."""
    filtered = []
    for rec in records:
        layout_id = rec.get("layout_id", "")
        variant_id = rec.get("variant_id", "")
        if layout_id in LAYOUT_SPLIT_MAP and variant_id in APPROVED_VARIANTS:
            filtered.append(rec)
    return filtered


def get_categories(rec: Dict[str, Any]) -> Set[str]:
    """Get the set of categories present in a record."""
    objs = rec.get("objects", {})
    categories = objs.get("category", [])
    return set(categories)


def select_pilot_images(records: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """
    Select pilot images per layout according to target counts.

    Images are selected independently per category. An image with gate+drum
    can count toward both gate and drum targets. Final selection is deduplicated.
    """
    # Group by layout
    by_layout: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for rec in records:
        layout_id = rec.get("layout_id", "")
        by_layout[layout_id].append(rec)

    selected: Dict[str, List[Dict[str, Any]]] = {}

    for layout_id in sorted(LAYOUT_SPLIT_MAP.keys()):
        layout_records = by_layout.get(layout_id, [])
        layout_split = LAYOUT_SPLIT_MAP[layout_id]

        # Sort records by variant_id then file_name for deterministic selection
        layout_records.sort(key=lambda r: (r.get("variant_id", ""), r.get("file_name", "")))

        # Collect candidates per category
        gate_candidates: List[Dict[str, Any]] = []
        drum_candidates: List[Dict[str, Any]] = []
        golf_ball_candidates: List[Dict[str, Any]] = []
        negative_candidates: List[Dict[str, Any]] = []
        mixed_candidates: List[Dict[str, Any]] = []

        for rec in layout_records:
            cats = get_categories(rec)
            target_cats = cats & {"gate", "drum", "golf_ball"}

            if rec.get("negative", False):
                negative_candidates.append(rec)
                continue

            if len(target_cats) > 1:
                mixed_candidates.append(rec)

            if "gate" in target_cats:
                gate_candidates.append(rec)
            if "drum" in target_cats:
                drum_candidates.append(rec)
            if "golf_ball" in target_cats:
                golf_ball_candidates.append(rec)

        # Select from each category up to target count (images can be in multiple categories)
        selected_for_layout: List[Dict[str, Any]] = []
        selected_ids: Set[str] = set()

        def add_from_category(candidates: List[Dict[str, Any]], target: int) -> int:
            added = 0
            for rec in candidates:
                if added >= target:
                    break
                sample_id = rec.get("sample_id", "")
                if sample_id not in selected_ids:
                    selected_for_layout.append(rec)
                    selected_ids.add(sample_id)
                    added += 1
            return added

        # Select from each category
        add_from_category(negative_candidates, TARGETS_PER_LAYOUT["negative"])
        add_from_category(gate_candidates, TARGETS_PER_LAYOUT["gate"])
        add_from_category(drum_candidates, TARGETS_PER_LAYOUT["drum"])
        add_from_category(golf_ball_candidates, TARGETS_PER_LAYOUT["golf_ball"])
        add_from_category(mixed_candidates, TARGETS_PER_LAYOUT["mixed"])

        # Sort selected by variant_id then file_name for consistency
        selected_for_layout.sort(key=lambda r: (r.get("variant_id", ""), r.get("file_name", "")))
        selected[layout_id] = selected_for_layout

    return selected


def generate_urls(selected: Dict[str, List[Dict[str, Any]]]) -> None:
    """Add download URLs to each selected record."""
    base_url = "https://huggingface.co/datasets/jack-www/sauvc-v1/resolve/main/"
    for layout_id, records in selected.items():
        for rec in records:
            file_name = rec.get("file_name", "")
            rec["download_url"] = base_url + file_name
            rec["split"] = LAYOUT_SPLIT_MAP[layout_id]


def categorize_for_report(rec: Dict[str, Any]) -> str:
    """Categorize a record for reporting purposes (single label per image)."""
    if rec.get("negative", False):
        return "negative"
    cats = get_categories(rec)
    target_cats = cats & {"gate", "drum", "golf_ball"}
    if len(target_cats) > 1:
        return "mixed"
    if "gate" in target_cats:
        return "gate"
    if "drum" in target_cats:
        return "drum"
    if "golf_ball" in target_cats:
        return "golf_ball"
    return "other"


def main() -> None:
    records = load_metadata_jsonl()
    print(f"Loaded {len(records)} total metadata.jsonl records")

    filtered = filter_records(records)
    print(f"Filtered to {len(filtered)} records matching approved layouts and variants")

    selected = select_pilot_images(filtered)
    generate_urls(selected)

    # Report selection
    total_selected = 0
    print("\n=== Pilot Image Selection ===")
    for layout_id in sorted(selected.keys()):
        layout_recs = selected[layout_id]
        split = LAYOUT_SPLIT_MAP[layout_id]
        cat_counts: Dict[str, int] = defaultdict(int)
        for rec in layout_recs:
            cat_counts[categorize_for_report(rec)] += 1
        total_selected += len(layout_recs)
        print(f"\n{layout_id} ({split}): {len(layout_recs)} images")
        for cat, count in sorted(cat_counts.items()):
            print(f"  {cat}: {count}")
        for rec in layout_recs:
            cats = sorted(get_categories(rec))
            print(f"  {rec['file_name']} | variant={rec['variant_id']} | cats={cats}")

    print(f"\nTotal selected: {total_selected} images")

    # Estimate download size
    estimated_size_mb = total_selected * 1.5
    print(f"\nEstimated download size: ~{estimated_size_mb:.1f} MB ({total_selected} images × ~1.5 MB)")

    # Save selection
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    output_data = {
        "total_selected": total_selected,
        "layout_split_map": LAYOUT_SPLIT_MAP,
        "approved_variants": sorted(APPROVED_VARIANTS),
        "targets_per_layout": TARGETS_PER_LAYOUT,
        "selections": {},
    }
    for layout_id, recs in selected.items():
        output_data["selections"][layout_id] = {
            "split": LAYOUT_SPLIT_MAP[layout_id],
            "count": len(recs),
            "images": [
                {
                    "file_name": r.get("file_name"),
                    "sample_id": r.get("sample_id"),
                    "split": r.get("split"),
                    "variant_id": r.get("variant_id"),
                    "layout_id": r.get("layout_id"),
                    "download_url": r.get("download_url"),
                    "negative": r.get("negative", False),
                    "width": r.get("width"),
                    "height": r.get("height"),
                    "categories": sorted(get_categories(r)),
                }
                for r in recs
            ],
        }
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)
    print(f"\nSelection saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
