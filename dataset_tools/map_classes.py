#!/usr/bin/env python3
"""
SAUVC 2027 - Dataset Class Mapping Tool (Phase 4)

Manually maps native dataset categories to the six target classes.
NO AUTOMATIC MAPPING is performed:
- gate is NOT automatically mapped to gate_left or gate_right
- drum is NOT automatically mapped to red_drum or blue_drum
- golf_ball is NOT automatically mapped to red_ball or blue_ball

Colour information for drums comes from per-image metadata JSON
(world_instances[].color), joined by instance_id/object_id.

For gate_left/gate_right and red_ball/blue_ball, additional annotation
is required since the dataset does not provide colour/component separation.

Usage:
    python dataset_tools/map_classes.py --metadata-jsonl <path> --metadata-dir <dir>
    python dataset_tools/map_classes.py --dry-run
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Six target classes - FINAL configuration, maintained across pipeline
TARGET_CLASSES: Dict[int, str] = {
    0: "red_ball",
    1: "blue_ball",
    2: "gate_left",
    3: "gate_right",
    4: "red_drum",
    5: "blue_drum",
}

# Native dataset categories (NOT auto-mapped to target classes)
NATIVE_CATEGORIES = {"gate", "drum", "marker", "flare", "golf_ball", "pinger"}

# Classes that CAN be derived from metadata colour info
DERIVABLE_CLASSES = {"red_drum", "blue_drum"}

# Classes requiring ADDITIONAL ANNOTATION (not derivable from dataset)
REQUIRE_ADDITIONAL_ANNOTATION = {"red_ball", "blue_ball", "gate_left", "gate_right"}

# Mapping: native category + colour -> target class
# Only drums have colour in metadata JSON
DRUM_COLOUR_TO_TARGET = {
    ("drum", "red"): 4,   # red_drum
    ("drum", "blue"): 5,  # blue_drum
}

# Native category -> target class (for non-colour-dependent classes)
# None means NOT auto-mappable
NATIVE_TO_TARGET: Dict[str, Optional[int]] = {
    "gate": None,        # Cannot auto-map: no left/right component separation
    "marker": None,      # Not a target class
    "flare": None,       # Not a target class (but relevant for Comms task)
    "golf_ball": None,   # Cannot auto-map: no red/blue colour separation
    "pinger": None,      # Not a target class (acoustic, not visual)
}


def load_metadata_jsonl(path: Path) -> List[Dict[str, Any]]:
    """Load metadata.jsonl records."""
    records: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return records


def load_metadata_json(path: Path) -> Optional[Dict[str, Any]]:
    """Load a single per-image metadata JSON file."""
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_instance_colour_map(
    metadata_jsonl: Path, metadata_dir: Optional[Path] = None
) -> Dict[Tuple[str, str, int], Optional[str]]:
    """
    Build a mapping from (file_name, object_id, instance_id) -> colour
    by joining metadata.jsonl with per-image metadata JSON files.

    If metadata_dir is provided, attempts to load per-image metadata JSON
    files to get colour information. Otherwise, colour is None for all
    instances (derivable classes cannot be assigned).
    """
    records = load_metadata_jsonl(metadata_jsonl)
    colour_map: Dict[Tuple[str, str, int], Optional[str]] = {}

    for rec in records:
        file_name = rec.get("file_name", "")
        objs = rec.get("objects", {})
        object_ids = objs.get("object_id", [])
        instance_ids = objs.get("instance_id", [])

        # Try to get colour from per-image metadata JSON
        instance_colours: Dict[int, Optional[str]] = {}
        if metadata_dir is not None:
            # Derive metadata JSON path from image file name
            # metadata/layout_XXX__layout_XXX_view_XX__light_X_haze_X.json
            stem = Path(file_name).stem  # e.g., layout_000__layout_000_view_00__light_0_haze_0
            meta_path = metadata_dir / f"{stem}.json"
            meta_data = load_metadata_json(meta_path)
            if meta_data is not None:
                for inst in meta_data.get("world_instances", []):
                    iid = inst.get("instance_id")
                    if iid is not None:
                        instance_colours[iid] = inst.get("color")

        for i, oid in enumerate(object_ids):
            iid = instance_ids[i] if i < len(instance_ids) else None
            colour = instance_colours.get(iid) if iid is not None else None
            colour_map[(file_name, oid, iid)] = colour

    return colour_map


def map_annotation_to_target(
    category: str,
    colour: Optional[str],
    object_id: str,
) -> Tuple[Optional[int], str, str]:
    """
    Map a single annotation to a target class.

    Returns:
        (target_class_id or None, target_class_name or None, mapping_reason)

    NO AUTOMATIC MAPPING:
    - gate -> None (cannot determine left/right from single gate object)
    - drum + colour red -> 4 (red_drum) [derivable from metadata]
    - drum + colour blue -> 5 (blue_drum) [derivable from metadata]
    - drum + colour None -> None (colour unknown, needs annotation)
    - golf_ball -> None (cannot determine red/blue colour)
    - flare/marker/pinger -> None (not target classes)
    """
    if category == "drum":
        if colour == "red":
            return (4, "red_drum", "Derived from metadata JSON colour='red'")
        if colour == "blue":
            return (5, "blue_drum", "Derived from metadata JSON colour='blue'")
        if colour is None:
            return (None, None, "drum colour unknown - requires annotation")
        return (None, None, f"drum colour '{colour}' not a target class")

    if category == "gate":
        return (None, None, "gate not auto-mapped to gate_left/gate_right (no component separation)")

    if category == "golf_ball":
        return (None, None, "golf_ball not auto-mapped to red_ball/blue_ball (no colour separation)")

    # marker, flare, pinger - not target classes
    return (None, None, f"category '{category}' is not a target class")


def generate_mapping_report(
    metadata_jsonl: Path,
    metadata_dir: Optional[Path] = None,
    output_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Generate class mapping report for all annotations."""
    records = load_metadata_jsonl(metadata_jsonl)
    colour_map = build_instance_colour_map(metadata_jsonl, metadata_dir)

    report: Dict[str, Any] = {
        "total_records": len(records),
        "total_annotations": 0,
        "mapped_annotations": 0,
        "unmapped_annotations": 0,
        "derivable_count": 0,   # red_drum/blue_drum from metadata colour
        "requires_annotation_count": 0,  # gate_left/gate_right/red_ball/blue_ball
        "mapping_details": [],
        "target_class_counts": {name: 0 for name in TARGET_CLASSES.values()},
        "native_category_counts": {},
        "colour_availability": {"has_colour": 0, "no_colour": 0},
        "conclusion": "",
    }

    for rec in records:
        file_name = rec.get("file_name", "")
        objs = rec.get("objects", {})
        categories = objs.get("category", [])
        object_ids = objs.get("object_id", [])
        instance_ids = objs.get("instance_id", [])

        for i, cat in enumerate(categories):
            report["total_annotations"] += 1
            report["native_category_counts"][cat] = (
                report["native_category_counts"].get(cat, 0) + 1
            )

            oid = object_ids[i] if i < len(object_ids) else "unknown"
            iid = instance_ids[i] if i < len(instance_ids) else None
            colour = colour_map.get((file_name, oid, iid))

            if colour is not None:
                report["colour_availability"]["has_colour"] += 1
            else:
                report["colour_availability"]["no_colour"] += 1

            target_id, target_name, reason = map_annotation_to_target(cat, colour, oid)

            detail = {
                "file_name": file_name,
                "category": cat,
                "object_id": oid,
                "instance_id": iid,
                "colour": colour,
                "target_class_id": target_id,
                "target_class_name": target_name,
                "reason": reason,
            }
            report["mapping_details"].append(detail)

            if target_id is not None:
                report["mapped_annotations"] += 1
                report["target_class_counts"][target_name] += 1
                if target_name in DERIVABLE_CLASSES:
                    report["derivable_count"] += 1
            else:
                report["unmapped_annotations"] += 1
                if target_name is None and cat in ("gate", "golf_ball"):
                    report["requires_annotation_count"] += 1

    # Build conclusion
    derivable = report["derivable_count"]
    requires = report["requires_annotation_count"]
    total = report["total_annotations"]

    if derivable > 0 and requires == 0:
        report["conclusion"] = (
            "All mappable annotations can be derived from metadata colour info. "
            "No additional annotation needed for derivable classes."
        )
    elif derivable > 0 and requires > 0:
        report["conclusion"] = (
            f"{derivable} annotations derivable from metadata colour (red_drum/blue_drum). "
            f"{requires} annotations (gate/golf_ball) require additional annotation for "
            f"gate_left/gate_right/red_ball/blue_ball. "
            f"NO automatic mapping performed."
        )
    else:
        report["conclusion"] = (
            "No annotations can be automatically mapped. "
            "All six target classes require additional annotation or metadata colour join."
        )

    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        serializable = dict(report)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(serializable, f, indent=2, default=str)
        print(f"Mapping report saved to: {output_path}")

    return report


def print_report(report: Dict[str, Any]) -> None:
    """Print human-readable mapping report."""
    print("\n" + "=" * 60)
    print("CLASS MAPPING REPORT (NO AUTOMATIC MAPPING)")
    print("=" * 60)
    print(f"Total records: {report['total_records']}")
    print(f"Total annotations: {report['total_annotations']}")
    print(f"Mapped annotations: {report['mapped_annotations']}")
    print(f"Unmapped annotations: {report['unmapped_annotations']}")
    print(f"Derivable (red_drum/blue_drum from metadata): {report['derivable_count']}")
    print(f"Requires additional annotation: {report['requires_annotation_count']}")

    print("\n--- Target Class Counts (from derivable mappings only) ---")
    for name, count in sorted(report["target_class_counts"].items()):
        print(f"  {name} (ID {next(k for k, v in TARGET_CLASSES.items() if v == name)}): {count}")

    print("\n--- Native Category Counts ---")
    for cat, count in sorted(report["native_category_counts"].items()):
        print(f"  {cat}: {count}")

    print("\n--- Colour Availability ---")
    print(f"  Has colour: {report['colour_availability']['has_colour']}")
    print(f"  No colour: {report['colour_availability']['no_colour']}")

    print("\n--- Mapping Rules (NO AUTOMATIC MAPPING) ---")
    print("  drum + colour='red'  -> red_drum (ID 4)   [DERIVABLE from metadata]")
    print("  drum + colour='blue' -> blue_drum (ID 5)  [DERIVABLE from metadata]")
    print("  drum + colour=None   -> NOT mapped        [requires annotation]")
    print("  gate                 -> NOT mapped        [no left/right component separation]")
    print("  golf_ball            -> NOT mapped        [no red/blue colour separation]")
    print("  marker/flare/pinger  -> NOT mapped        [not target classes]")

    print("\n--- Conclusion ---")
    print(f"  {report['conclusion']}")
    print("=" * 60)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Map native dataset categories to six target classes (no automatic mapping)"
    )
    parser.add_argument(
        "--metadata-jsonl",
        type=Path,
        required=True,
        help="Path to metadata.jsonl file",
    )
    parser.add_argument(
        "--metadata-dir",
        type=Path,
        default=None,
        help="Directory containing per-image metadata JSON files (optional, enables colour derivation)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/reports/class_mapping.json"),
        help="Output mapping report path",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show mapping rules without processing",
    )
    args = parser.parse_args()

    if args.dry_run:
        print("\nClass Mapping Rules (NO AUTOMATIC MAPPING):")
        print("  drum + colour='red'  -> red_drum (ID 4)")
        print("  drum + colour='blue' -> blue_drum (ID 5)")
        print("  drum + colour=None   -> NOT mapped")
        print("  gate                 -> NOT mapped (no left/right separation)")
        print("  golf_ball            -> NOT mapped (no colour separation)")
        print("  marker/flare/pinger  -> NOT mapped")
        return

    if not args.metadata_jsonl.exists():
        print(f"ERROR: metadata.jsonl not found: {args.metadata_jsonl}")
        sys.exit(1)

    report = generate_mapping_report(args.metadata_jsonl, args.metadata_dir, args.output)
    print_report(report)


if __name__ == "__main__":
    main()
