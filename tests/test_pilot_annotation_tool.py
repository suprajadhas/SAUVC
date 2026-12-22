#!/usr/bin/env python3
"""
Tests for the SAUVC Pilot Annotation Review Tool.

Tests cover:
- Manifest.json validity and structure
- Image file existence for all manifest entries
- Class ID validity (0-5)
- YOLO bbox coordinate normalization [0,1]
- Annotation source attribution
- Review tool HTML file existence
- Technical validation report validity
"""

import json
from pathlib import Path
import sys

BASE = Path("outputs/reports")
TOOL_DIR = Path("perception/annotation_review_tool")

CLASS_IDS = {
    "red_ball": 0,
    "blue_ball": 1,
    "gate_left": 2,
    "gate_right": 3,
    "red_drum": 4,
    "blue_drum": 5,
}

VALID_CLASS_IDS = set(CLASS_IDS.values())


def test_manifest_exists():
    """Manifest.json must exist."""
    manifest_path = TOOL_DIR / "manifest.json"
    assert manifest_path.exists(), "manifest.json not found"


def test_manifest_structure():
    """Manifest must have required fields."""
    with open(TOOL_DIR / "manifest.json") as f:
        manifest = json.load(f)
    assert "version" in manifest
    assert "total_images" in manifest
    assert "class_map" in manifest
    assert "images" in manifest
    assert manifest["total_images"] == 70
    assert len(manifest["images"]) == 70


def test_class_map_fixed():
    """Class map must match the fixed six-class schema."""
    with open(TOOL_DIR / "manifest.json") as f:
        manifest = json.load(f)
    cm = manifest["class_map"]
    for name, cid in CLASS_IDS.items():
        assert str(cid) in cm, f"Class ID {cid} missing from manifest class_map"
        assert cm[str(cid)] == name, f"Class ID {cid} should map to {name}, got {cm[str(cid)]}"


def test_all_images_exist():
    """All images referenced in manifest must exist locally."""
    with open(TOOL_DIR / "manifest.json") as f:
        manifest = json.load(f)
    images_dir = BASE / "pilot_images"
    missing = []
    for img in manifest["images"]:
        img_path = images_dir / Path(img["file_name"]).name
        if not img_path.exists():
            missing.append(img["file_name"])
    assert len(missing) == 0, f"Missing images: {missing}"


def test_all_class_ids_valid():
    """All annotation class IDs must be in 0-5."""
    with open(TOOL_DIR / "manifest.json") as f:
        manifest = json.load(f)
    invalid = []
    for img in manifest["images"]:
        for ann in img.get("annotations", []):
            if "error" in ann:
                continue
            if ann["class_id"] not in VALID_CLASS_IDS:
                invalid.append(f"{img['file_name']}: class_id {ann['class_id']}")
    assert len(invalid) == 0, f"Invalid class IDs: {invalid}"


def test_bbox_coordinates_normalized():
    """All YOLO bbox coordinates must be normalized [0,1]."""
    with open(TOOL_DIR / "manifest.json") as f:
        manifest = json.load(f)
    out_of_range = []
    for img in manifest["images"]:
        for ann in img.get("annotations", []):
            if "error" in ann:
                continue
            for field in ["x_center", "y_center", "width", "height"]:
                val = ann.get(field)
                if val is not None and (val < 0 or val > 1):
                    out_of_range.append(f"{img['file_name']}: {field}={val}")
    assert len(out_of_range) == 0, f"Out of range coords: {out_of_range}"


def test_no_out_of_bounds_boxes():
    """No bounding box should extend beyond image bounds."""
    with open(TOOL_DIR / "manifest.json") as f:
        manifest = json.load(f)
    oob = []
    for img in manifest["images"]:
        for ann in img.get("annotations", []):
            if "error" in ann:
                continue
            x_min = ann["x_center"] - ann["width"] / 2
            y_min = ann["y_center"] - ann["height"] / 2
            x_max = ann["x_center"] + ann["width"] / 2
            y_max = ann["y_center"] + ann["height"] / 2
            if x_min < -0.001 or y_min < -0.001 or x_max > 1.001 or y_max > 1.001:
                oob.append(f"{img['file_name']}: box extends beyond bounds")
    assert len(oob) == 0, f"Out of bounds boxes: {oob}"


def test_negative_images_have_no_target_annotations():
    """Negative images should not have target class annotations."""
    with open(TOOL_DIR / "manifest.json") as f:
        manifest = json.load(f)
    for img in manifest["images"]:
        if img.get("negative"):
            for ann in img.get("annotations", []):
                if "error" not in ann and ann["class_id"] in VALID_CLASS_IDS:
                    assert False, f"Negative image {img['file_name']} has target annotation"


def test_split_assignments_preserved():
    """Train/val/test splits must match the original layout-based splits."""
    with open(TOOL_DIR / "manifest.json") as f:
        manifest = json.load(f)
    expected_splits = {
        "layout_000": "train",
        "layout_010": "train",
        "layout_003": "val",
        "layout_013": "val",
        "layout_004": "test",
        "layout_014": "test",
    }
    for img in manifest["images"]:
        expected = expected_splits.get(img["layout_id"])
        assert img["split"] == expected, f"Split mismatch for {img['file_name']}"


def test_review_tool_html_exists():
    """Review tool HTML must exist."""
    html_path = TOOL_DIR / "review_tool.html"
    assert html_path.exists(), "review_tool.html not found"


def test_serve_script_exists():
    """Server script must exist."""
    serve_path = TOOL_DIR / "serve.py"
    assert serve_path.exists(), "serve.py not found"


def test_technical_validation_report_exists():
    """Technical validation report must exist."""
    report_path = BASE / "pilot_annotations" / "technical_validation_report.json"
    assert report_path.exists(), "technical_validation_report.json not found"


def test_technical_validation_no_errors():
    """Technical validation should have 0 critical errors."""
    report_path = BASE / "pilot_annotations" / "technical_validation_report.json"
    with open(report_path) as f:
        report = json.load(f)
    stats = report["stats"]
    assert stats["invalid_bboxes"] == 0, f"Invalid bboxes found: {stats['invalid_bboxes']}"
    assert stats["invalid_class_ids"] == 0, f"Invalid class IDs found: {stats['invalid_class_ids']}"
    assert len(stats.get("split_leakage", [])) == 0, f"Split leakage found: {stats.get('split_leakage', [])}"


def test_auto_proposal_report_exists():
    """Auto proposal report must exist."""
    report_path = BASE / "pilot_annotations" / "auto_proposal_report.json"
    assert report_path.exists(), "auto_proposal_report.json not found"


if __name__ == "__main__":
    tests = [
        test_manifest_exists,
        test_manifest_structure,
        test_class_map_fixed,
        test_all_images_exist,
        test_all_class_ids_valid,
        test_bbox_coordinates_normalized,
        test_no_out_of_bounds_boxes,
        test_negative_images_have_no_target_annotations,
        test_split_assignments_preserved,
        test_review_tool_html_exists,
        test_serve_script_exists,
        test_technical_validation_report_exists,
        test_technical_validation_no_errors,
        test_auto_proposal_report_exists,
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
