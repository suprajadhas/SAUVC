#!/usr/bin/env python3
"""
Analyze cached metadata JSON files for drum colours, golf ball colours,
gate components, and object ID matching between metadata and annotations.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List

CACHE_BASE = Path.home() / ".cache" / "huggingface" / "hub" / "datasets--jack-www--sauvc-v1"
METADATA_JSONL = CACHE_BASE / "snapshots" / "3bb650d06862e1c4e41548f4e304447333511671" / "metadata.jsonl"


def find_snapshot_dir() -> Path:
    """Find the snapshot directory containing metadata."""
    snapshots = list(CACHE_BASE.glob("snapshots/*"))
    if not snapshots:
        raise FileNotFoundError("No snapshot directory found")
    return snapshots[0]


def load_cached_metadata(snapshot_dir: Path) -> Dict[str, Dict[str, Any]]:
    """Load all cached metadata JSON files."""
    meta_dir = snapshot_dir / "metadata"
    if not meta_dir.exists():
        raise FileNotFoundError(f"Metadata directory not found: {meta_dir}")
    
    records: Dict[str, Dict[str, Any]] = {}
    for json_file in meta_dir.glob("*.json"):
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            sample_id = data.get("sample_id", json_file.stem)
            records[sample_id] = data
        except Exception as exc:
            print(f"WARNING: Could not load {json_file}: {exc}")
    
    return records


def load_metadata_jsonl() -> Dict[str, Dict[str, Any]]:
    """Load metadata.jsonl records keyed by sample_id."""
    records: Dict[str, Dict[str, Any]] = {}
    with open(METADATA_JSONL, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                sample_id = rec.get("sample_id", "")
                records[sample_id] = rec
            except json.JSONDecodeError:
                continue
    return records


def analyze_drum_colours(metadata_records: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze drum colour availability from metadata JSON."""
    total_drums = 0
    drums_with_colour = 0
    drums_red = 0
    drums_blue = 0
    drums_colour_none = 0
    drums_colour_other = 0
    drum_colour_by_category: Dict[str, int] = Counter()
    drum_colour_by_layout: Dict[str, Counter] = defaultdict(Counter)
    
    for sample_id, data in metadata_records.items():
        layout_id = data.get("layout_id", "unknown")
        for inst in data.get("world_instances", []):
            if inst.get("category") == "drum":
                total_drums += 1
                colour = inst.get("color")
                semantic_class = inst.get("semantic_class", "")
                
                drum_colour_by_layout[layout_id][str(colour)] += 1
                
                if colour is None:
                    drums_colour_none += 1
                elif colour == "red":
                    drums_with_colour += 1
                    drums_red += 1
                    drum_colour_by_category["red"] += 1
                elif colour == "blue":
                    drums_with_colour += 1
                    drums_blue += 1
                    drum_colour_by_category["blue"] += 1
                else:
                    drums_colour_other += 1
                    drum_colour_by_category[str(colour)] += 1
    
    return {
        "total_drums": total_drums,
        "drums_with_colour": drums_with_colour,
        "drums_red": drums_red,
        "drums_blue": drums_blue,
        "drums_colour_none": drums_colour_none,
        "drums_colour_other": drums_colour_other,
        "drum_colour_by_category": dict(drum_colour_by_category),
        "drum_colour_by_layout": {k: dict(v) for k, v in drum_colour_by_layout.items()},
    }


def analyze_golf_ball_colours(metadata_records: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze golf ball colour availability."""
    total_golf_balls = 0
    golf_balls_with_colour = 0
    golf_ball_colours: Counter = Counter()
    
    for sample_id, data in metadata_records.items():
        for inst in data.get("world_instances", []):
            if inst.get("category") == "golf_ball":
                total_golf_balls += 1
                colour = inst.get("color")
                if colour is not None:
                    golf_balls_with_colour += 1
                    golf_ball_colours[str(colour)] += 1
    
    return {
        "total_golf_balls": total_golf_balls,
        "golf_balls_with_colour": golf_balls_with_colour,
        "golf_ball_colours": dict(golf_ball_colours),
    }


def analyze_gate_components(metadata_records: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze gate component information."""
    total_gates = 0
    gates_with_colour = 0
    gate_colours: Counter = Counter()
    gate_semantic_classes: Counter = Counter()
    
    for sample_id, data in metadata_records.items():
        for inst in data.get("world_instances", []):
            if inst.get("category") == "gate":
                total_gates += 1
                colour = inst.get("color")
                semantic_class = inst.get("semantic_class", "")
                gate_semantic_classes[semantic_class] += 1
                if colour is not None:
                    gates_with_colour += 1
                    gate_colours[str(colour)] += 1
    
    return {
        "total_gates": total_gates,
        "gates_with_colour": gates_with_colour,
        "gate_colours": dict(gate_colours),
        "gate_semantic_classes": dict(gate_semantic_classes),
    }


def analyze_object_id_matching(metadata_records: Dict[str, Dict[str, Any]],
                                metadata_jsonl: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze whether object IDs can be matched between metadata JSON and annotations."""
    matched = 0
    unmatched = 0
    mismatched_categories = 0
    sample_matches: List[Dict[str, Any]] = []
    
    for sample_id, meta_data in metadata_records.items():
        if sample_id not in metadata_jsonl:
            unmatched += 1
            continue
        
        jsonl_rec = metadata_jsonl[sample_id]
        objs = jsonl_rec.get("objects", {})
        jsonl_object_ids = objs.get("object_id", [])
        jsonl_instance_ids = objs.get("instance_id", [])
        jsonl_categories = objs.get("category", [])
        
        meta_world_instances = meta_data.get("world_instances", [])
        meta_object_ids = {inst.get("object_id") for inst in meta_world_instances}
        meta_instance_ids = {inst.get("instance_id") for inst in meta_world_instances}
        
        # Check if object IDs match
        jsonl_oid_set = set(jsonl_object_ids)
        if jsonl_oid_set.issubset(meta_object_ids) or meta_object_ids.issubset(jsonl_oid_set):
            matched += 1
        else:
            unmatched += 1
        
        if len(sample_matches) < 5:
            sample_matches.append({
                "sample_id": sample_id,
                "jsonl_object_ids": jsonl_object_ids[:5],
                "meta_instance_count": len(meta_world_instances),
                "match": jsonl_oid_set.issubset(meta_object_ids),
            })
    
    return {
        "total_samples_in_jsonl": len(metadata_jsonl),
        "total_samples_in_metadata_json": len(metadata_records),
        "matched_samples": matched,
        "unmatched_samples": unmatched,
        "sample_matches": sample_matches,
    }


def analyze_layout_split_mapping(metadata_records: Dict[str, Dict[str, Any]],
                                  metadata_jsonl: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze whether metadata references can be matched to image IDs and layout splits."""
    split_counts: Counter = Counter()
    layout_counts: Counter = Counter()
    layout_split_mapping: Dict[str, str] = {}
    layout_leakage = []
    
    for sample_id, data in metadata_records.items():
        layout_id = data.get("layout_id", "unknown")
        split = data.get("split", "unknown")
        
        split_counts[split] += 1
        layout_counts[layout_id] += 1
        
        if layout_id in layout_split_mapping:
            if layout_split_mapping[layout_id] != split:
                layout_leakage.append({
                    "layout_id": layout_id,
                    "split_1": layout_split_mapping[layout_id],
                    "split_2": split,
                })
        else:
            layout_split_mapping[layout_id] = split
    
    return {
        "split_counts": dict(split_counts),
        "layout_counts": dict(layout_counts),
        "total_layouts": len(layout_counts),
        "layout_split_mapping": layout_split_mapping,
        "layout_leakage": layout_leakage,
    }


def main() -> None:
    snapshot_dir = find_snapshot_dir()
    print(f"Snapshot directory: {snapshot_dir.name}")
    
    metadata_records = load_cached_metadata(snapshot_dir)
    print(f"Loaded {len(metadata_records)} cached metadata JSON files")
    
    metadata_jsonl = load_metadata_jsonl()
    print(f"Loaded {len(metadata_jsonl)} metadata.jsonl records")
    
    # Analyze drum colours
    print("\n=== Drum Colour Analysis ===")
    drum_analysis = analyze_drum_colours(metadata_records)
    for k, v in drum_analysis.items():
        if k != "drum_colour_by_layout":
            print(f"  {k}: {v}")
    
    # Analyze golf ball colours
    print("\n=== Golf Ball Colour Analysis ===")
    golf_ball_analysis = analyze_golf_ball_colours(metadata_records)
    for k, v in golf_ball_analysis.items():
        print(f"  {k}: {v}")
    
    # Analyze gate components
    print("\n=== Gate Component Analysis ===")
    gate_analysis = analyze_gate_components(metadata_records)
    for k, v in gate_analysis.items():
        print(f"  {k}: {v}")
    
    # Analyze object ID matching
    print("\n=== Object ID Matching ===")
    matching_analysis = analyze_object_id_matching(metadata_records, metadata_jsonl)
    for k, v in matching_analysis.items():
        if k != "sample_matches":
            print(f"  {k}: {v}")
    
    # Analyze layout/split mapping
    print("\n=== Layout/Split Mapping ===")
    layout_analysis = analyze_layout_split_mapping(metadata_records, metadata_jsonl)
    for k, v in layout_analysis.items():
        if k != "layout_split_mapping":
            print(f"  {k}: {v}")
    
    # Save combined analysis
    output_dir = Path("outputs/reports/metadata_audit")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    combined = {
        "total_metadata_json_cached": len(metadata_records),
        "total_metadata_jsonl_records": len(metadata_jsonl),
        "drum_analysis": drum_analysis,
        "golf_ball_analysis": golf_ball_analysis,
        "gate_analysis": gate_analysis,
        "object_id_matching": matching_analysis,
        "layout_split_mapping": layout_analysis,
    }
    
    output_path = output_dir / "metadata_analysis.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(combined, f, indent=2, default=str)
    print(f"\nAnalysis saved to: {output_path}")


if __name__ == "__main__":
    main()
