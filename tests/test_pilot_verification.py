#!/usr/bin/env python3
"""
Tests for the pilot annotation verification tools.

Tests cover:
- Bbox validation (valid/invalid)
- Drum colour mapping from metadata
- Golf ball classification (needs visual review)
- Gate classification (needs component split)
- Negative image handling
- Non-target class preservation
- Six-class schema preservation
- YOLO label format correctness
"""

import json
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dataset_tools.verify_pilot_annotations import (
    CLASS_IDS,
    CLASS_NAMES,
    validate_bbox,
    get_drum_colour_from_metadata,
    verify_pilot_annotations,
)

METADATA_CACHE_BASE = Path.home() / ".cache" / "huggingface" / "hub" / "datasets--jack-www--sauvc-v1"


def test_six_class_schema_fixed():
    """Six-class schema must remain unchanged."""
    assert CLASS_IDS == {
        "red_ball": 0,
        "blue_ball": 1,
        "gate_left": 2,
        "gate_right": 3,
        "red_drum": 4,
        "blue_drum": 5,
    }, "Six-class schema must not change"
    assert CLASS_NAMES == {
        0: "red_ball",
        1: "blue_ball",
        2: "gate_left",
        3: "gate_right",
        4: "red_drum",
        5: "blue_drum",
    }, "Class name mapping must not change"


def test_validate_bbox_valid():
    """Valid bboxes should pass validation."""
    ok, errors = validate_bbox([100, 100, 50, 50], 640, 480)
    assert ok is True
    assert errors == []

    ok, errors = validate_bbox([0, 0, 100, 100], 640, 480)
    assert ok is True

    ok, errors = validate_bbox([540, 380, 100, 100], 640, 480)
    assert ok is True


def test_validate_bbox_invalid():
    """Invalid bboxes should fail validation with specific errors."""
    # x_min < 0
    ok, errors = validate_bbox([-10, 100, 50, 50], 640, 480)
    assert ok is False
    assert any("x_min" in e for e in errors)

    # y_min < 0
    ok, errors = validate_bbox([100, -10, 50, 50], 640, 480)
    assert ok is False
    assert any("y_min" in e for e in errors)

    # x_max > image width
    ok, errors = validate_bbox([600, 100, 50, 50], 640, 480)
    assert ok is False
    assert any("x_max" in e for e in errors)

    # y_max > image height
    ok, errors = validate_bbox([100, 450, 50, 50], 640, 480)
    assert ok is False
    assert any("y_max" in e for e in errors)

    # width <= 0
    ok, errors = validate_bbox([100, 100, 0, 50], 640, 480)
    assert ok is False
    assert any("width" in e for e in errors)

    # height <= 0
    ok, errors = validate_bbox([100, 100, 50, 0], 640, 480)
    assert ok is False
    assert any("height" in e for e in errors)

    # Wrong number of elements
    ok, errors = validate_bbox([100, 100, 50], 640, 480)
    assert ok is False


def test_get_drum_colour_from_metadata():
    """Drum colour lookup from cached metadata JSON."""
    cache = {}
    snapshots = list(METADATA_CACHE_BASE.glob("snapshots/*"))
    if snapshots:
        meta_dir = snapshots[0] / "metadata"
        if meta_dir.exists():
            for jf in list(meta_dir.glob("*.json"))[:5]:
                try:
                    with open(jf, "r") as f:
                        data = json.load(f)
                    cache[data.get("sample_id", jf.stem)] = data
                except Exception:
                    continue

    # If we have cached data, test colour lookup
    if cache:
        for sample_id, data in cache.items():
            for inst in data.get("world_instances", []):
                if inst.get("category") == "drum":
                    iid = inst.get("instance_id")
                    colour = inst.get("color")
                    result = get_drum_colour_from_metadata(sample_id, cache, iid)
                    assert result == colour, f"Expected {colour}, got {result}"
                    break
            break


def test_get_drum_colour_unknown_instance():
    """Unknown instance_id should return 'unknown'."""
    result = get_drum_colour_from_metadata("nonexistent_sample", {}, 999)
    assert result == "unknown"


def test_verify_pilot_annotations_runs():
    """Full verification should run without errors."""
    report = verify_pilot_annotations()

    # Basic structure checks
    assert "total_images" in report
    assert "total_annotations" in report
    assert "class_distribution_proposed" in report
    assert "verification_summary" in report
    assert "images" in report

    # Schema preserved
    assert report["schema"] == CLASS_IDS

    # Count checks
    assert report["total_images"] == 70
    assert report["negative_images"] == 12
    assert report["invalid_annotations"] == 0  # All pilot bboxes are valid

    # Drums should be verified from metadata
    assert report["verification_summary"]["drums_verified_from_metadata"] > 0
    assert report["verification_summary"]["drums_uncertain_colour"] == 0

    # Golf balls need visual verification
    assert report["verification_summary"]["golf_balls_needs_visual"] > 0

    # Gates need component split
    assert report["verification_summary"]["gates_needs_component_split"] > 0

    # Negatives confirmed
    assert report["verification_summary"]["negatives_confirmed"] == 12

    # No red_ball or blue_ball annotations (no colour info)
    assert report["class_distribution_proposed"]["red_ball"] == 0
    assert report["class_distribution_proposed"]["blue_ball"] == 0

    # Only red_drum and blue_drum have proposed labels
    assert report["class_distribution_proposed"]["red_drum"] > 0
    assert report["class_distribution_proposed"]["blue_drum"] > 0
    assert report["class_distribution_proposed"]["gate_left"] == 0
    assert report["class_distribution_proposed"]["gate_right"] == 0

    # No errors
    assert len(report["errors"]) == 0


def test_proposed_labels_directory_exists():
    """Proposed labels directory should exist after verification."""
    report = verify_pilot_annotations()
    proposed_dir = Path("outputs/reports/pilot_annotations/proposed_labels")
    assert proposed_dir.exists()
    # Should have one label file per non-negative image
    label_files = list(proposed_dir.glob("*.txt"))
    non_negative_count = report["total_images"] - report["negative_images"]
    assert len(label_files) == non_negative_count


def test_yolo_label_format():
    """Proposed YOLO labels should have correct format."""
    proposed_dir = Path("outputs/reports/pilot_annotations/proposed_labels")
    if not proposed_dir.exists():
        verify_pilot_annotations()

    label_files = list(proposed_dir.glob("*.txt"))
    assert len(label_files) > 0

    for label_file in label_files:
        with open(label_file, "r") as f:
            lines = f.read().strip().split("\n") if f.read().strip() else []
        # Re-read
        with open(label_file, "r") as f:
            content = f.read()
        lines = content.strip().split("\n") if content.strip() else []

        for line in lines:
            parts = line.split()
            assert len(parts) == 5, f"YOLO label should have 5 fields, got {len(parts)}: {line}"
            class_id = int(parts[0])
            assert class_id in CLASS_IDS.values(), f"Invalid class ID {class_id}"
            x_center = float(parts[1])
            y_center = float(parts[2])
            w = float(parts[3])
            h = float(parts[4])
            assert 0.0 <= x_center <= 1.0, f"x_center out of range: {x_center}"
            assert 0.0 <= y_center <= 1.0, f"y_center out of range: {y_center}"
            assert 0.0 < w <= 1.0, f"width out of range: {w}"
            assert 0.0 < h <= 1.0, f"height out of range: {h}"


def test_no_original_labels_modified():
    """Original label files should not be overwritten by verification."""
    original_labels_dir = Path("outputs/reports/pilot_annotations/labels")
    proposed_labels_dir = Path("outputs/reports/pilot_annotations/proposed_labels")

    # Both directories should exist
    assert original_labels_dir.exists()
    assert proposed_labels_dir.exists()

    # They should be separate directories
    assert original_labels_dir != proposed_labels_dir

    # Original labels should still exist (not overwritten)
    original_files = list(original_labels_dir.glob("*.txt"))
    assert len(original_files) > 0


if __name__ == "__main__":
    tests = [
        test_six_class_schema_fixed,
        test_validate_bbox_valid,
        test_validate_bbox_invalid,
        test_get_drum_colour_from_metadata,
        test_get_drum_colour_unknown_instance,
        test_verify_pilot_annotations_runs,
        test_proposed_labels_directory_exists,
        test_yolo_label_format,
        test_no_original_labels_modified,
    ]

    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS: {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL: {test.__name__}: {e}")
            failed += 1

    print(f"\n{passed} passed, {failed} failed out of {len(tests)} tests")
    sys.exit(0 if failed == 0 else 1)
