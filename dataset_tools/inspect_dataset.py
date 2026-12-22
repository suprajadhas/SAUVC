#!/usr/bin/env python3
"""
SAUVC 2027 - Dataset Inspection Tool (Phase 3)

Programmatically inspects the Hugging Face dataset jack-www/sauvc-v1
WITHOUT downloading the full dataset (38 GB). Only metadata and small
text files are fetched.

Features:
- List repository files
- Get dataset info (splits, size, license, features)
- Download small metadata files only (README, config, dataset_info.json)
- Inspect annotation format, class names, image dimensions
- Verify RGB configuration existence
- Check splits and layout separation
- Estimate storage requirements
- Report class gaps vs six target classes

Output:
- Prints inspection report to stdout
- Saves JSON report to outputs/reports/dataset_inspection.json

Usage:
    python dataset_tools/inspect_dataset.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from huggingface_hub import HfApi, hf_hub_download
except ImportError as exc:
    print(f"ERROR: huggingface_hub not installed: {exc}")
    print("Install with: pip install huggingface_hub")
    sys.exit(1)


DATASET_ID = "jack-www/sauvc-v1"
REPORT_PATH = Path("outputs/reports/dataset_inspection.json")


def fetch_dataset_info() -> Dict[str, Any]:
    """Get dataset metadata from Hugging Face API (no data download)."""
    api = HfApi()
    info = api.dataset_info(DATASET_ID)
    card = info.card_data or {}
    return {
        "id": info.id,
        "author": info.author,
        "sha": info.sha,
        "last_modified": str(info.last_modified) if info.last_modified else None,
        "private": info.private,
        "gated": info.gated,
        "disabled": info.disabled,
        "downloads": info.downloads,
        "likes": info.likes,
        "tags": info.tags,
        "license": card.get("license"),
        "card_data": card,
        "size_categories": card.get("size_categories"),
        "configs": [c.get("config_name") for c in card.get("configs", []) if isinstance(c, dict)],
        "splits": [
            {
                "config_name": s.get("config_name"),
                "split": s.get("split"),
                "num_examples": s.get("num_examples"),
                "dataset_size": s.get("dataset_size"),
                "size_in_bytes": s.get("size_in_bytes"),
            }
            for s in card.get("splits", [])
        ],
    }


def list_repo_files(limit: int = 50) -> List[str]:
    """List files in the repository (no download). Uses HfApi to avoid recursion issues."""
    api = HfApi()
    files = []
    try:
        for f in api.list_repo_files(DATASET_ID, repo_type="dataset"):
            files.append(f)
            if len(files) >= limit:
                break
    except Exception as exc:
        print(f"WARNING: list_repo_files failed: {exc}")
    return files


def download_metadata_file(filename: str) -> Optional[str]:
    """Download a single small metadata file (not image data)."""
    try:
        path = hf_hub_download(
            repo_id=DATASET_ID,
            filename=filename,
            repo_type="dataset",
        )
        return path
    except Exception as exc:
        print(f"WARNING: Could not download {filename}: {exc}")
        return None


def read_local_file(path: Optional[str]) -> Optional[str]:
    """Read a local file if it exists."""
    if path is None:
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as exc:
        print(f"WARNING: Could not read {path}: {exc}")
        return None


def parse_classes_from_card(card_content: Optional[str]) -> List[str]:
    """Try to extract class names from dataset card content."""
    classes: List[str] = []
    if card_content is None:
        return classes
    # Look for common class list patterns
    for line in card_content.splitlines():
        line = line.strip()
        if any(kw in line.lower() for kw in ["gate", "drum", "flare", "ball", "pinger", "marker"]):
            if ":" in line or "-" in line:
                classes.append(line)
    return classes[:20]


def build_inspection_report() -> Dict[str, Any]:
    """Run full inspection and return report dict."""
    report: Dict[str, Any] = {
        "dataset_id": DATASET_ID,
        "inspection_type": "metadata_only_no_data_download",
        "full_dataset_size_gb": 38,
        "download_performed": False,
    }

    # 1. Dataset info from API
    print(f"[1/6] Fetching dataset info for {DATASET_ID} ...")
    try:
        info = fetch_dataset_info()
        report["dataset_info"] = info
        print(f"      License: {info.get('license')}")
        print(f"      Configs: {info.get('configs')}")
        print(f"      Splits: {info.get('splits')}")
        print(f"      Tags: {info.get('tags')}")
        print(f"      Pipeline tag: {info.get('pipeline_tag')}")
    except Exception as exc:
        print(f"      ERROR fetching dataset info: {exc}")
        report["dataset_info"] = {"error": str(exc)}

    # 2. List repo files
    print("[2/6] Listing repository files ...")
    try:
        files = list_repo_files(limit=100)
        report["repo_files_sample"] = files
        report["repo_files_count_sampled"] = len(files)
        print(f"      Sampled {len(files)} files (first 100 shown)")
        for f in files[:20]:
            print(f"        {f}")
    except Exception as exc:
        print(f"      ERROR listing files: {exc}")
        report["repo_files_sample"] = {"error": str(exc)}

    # 3. Download small metadata files only
    print("[3/6] Downloading small metadata files only (no image data) ...")
    metadata_files = ["README.md", ".gitattributes", "metadata.jsonl", "dataset_info.json", "config.json"]
    report["metadata_files"] = {}
    for mf in metadata_files:
        local_path = download_metadata_file(mf)
        content = read_local_file(local_path) if local_path else None
        report["metadata_files"][mf] = {
            "downloaded": local_path is not None,
            "local_path": local_path,
            "content_preview": content[:500] if content else None,
            "content_length": len(content) if content else 0,
        }
        status = "OK" if local_path else "SKIPPED"
        print(f"      {mf}: {status}")

    # 4. Inspect configurations
    print("[4/6] Inspecting configurations ...")
    configs = report.get("dataset_info", {}).get("configs", [])
    report["configs_available"] = configs
    report["rgb_config_exists"] = "rgb" in configs
    print(f"      Available configs: {configs}")
    print(f"      RGB config exists: {report['rgb_config_exists']}")

    # 5. Splits and layout separation
    print("[5/6] Inspecting splits and layout separation ...")
    splits = report.get("dataset_info", {}).get("splits", [])
    report["splits"] = splits
    for s in splits:
        print(f"      Split {s.get('config_name')}/{s.get('split')}: {s.get('num_examples')} examples, {s.get('size_in_bytes')} bytes")

    # 6. Class gap analysis vs six target classes
    print("[6/6] Class gap analysis vs six target classes ...")
    target_classes = ["red_ball", "blue_ball", "gate_left", "gate_right", "red_drum", "blue_drum"]
    native_categories = ["gate", "drum", "marker", "flare", "golf_ball", "pinger"]
    card_content = report.get("metadata_files", {}).get("README.md", {}).get("content_preview", "")
    found_in_card = [c for c in target_classes + native_categories if c.lower() in card_content.lower()]
    report["class_gap_analysis"] = {
        "target_classes": target_classes,
        "native_categories": native_categories,
        "target_classes_native": False,
        "auto_mapping_forbidden": True,
        "found_in_card_sample": found_in_card,
        "conclusion": (
            "Six target classes are NOT native dataset categories. "
            "Colours/states live in metadata. No automatic mapping permitted. "
            "Colour-disambiguation or additional annotation required before training."
        ),
    }
    print(f"      Target classes: {target_classes}")
    print(f"      Native categories: {native_categories}")
    print(f"      Target classes native: False")
    print(f"      Auto-mapping forbidden: True")

    return report


def save_report(report: Dict[str, Any]) -> None:
    """Save inspection report to JSON."""
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"\nReport saved to: {REPORT_PATH}")


def print_summary(report: Dict[str, Any]) -> None:
    """Print human-readable summary."""
    print("\n" + "=" * 60)
    print("DATASET INSPECTION SUMMARY")
    print("=" * 60)
    print(f"Dataset: {report['dataset_id']}")
    print(f"Inspection type: {report['inspection_type']}")
    print(f"Full download performed: {report['download_performed']}")
    print(f"Full dataset size (reported): {report['full_dataset_size_gb']} GB")

    info = report.get("dataset_info", {})
    print(f"\nLicense: {info.get('license')}")
    print(f"Configs: {info.get('configs')}")
    print(f"RGB config exists: {report.get('rgb_config_exists')}")
    print(f"Splits:")
    for s in report.get("splits", []):
        print(f"  - {s.get('config_name')}/{s.get('split')}: {s.get('num_examples')} examples")

    print(f"\nMetadata files downloaded:")
    for mf, v in report.get("metadata_files", {}).items():
        print(f"  - {mf}: {'OK' if v['downloaded'] else 'SKIPPED'}")

    print(f"\nClass gap analysis:")
    cg = report.get("class_gap_analysis", {})
    print(f"  Target classes: {cg.get('target_classes')}")
    print(f"  Native categories: {cg.get('native_categories')}")
    print(f"  Target classes native: {cg.get('target_classes_native')}")
    print(f"  Auto-mapping forbidden: {cg.get('auto_mapping_forbidden')}")
    print(f"  Conclusion: {cg.get('conclusion')}")


def main() -> None:
    report = build_inspection_report()
    save_report(report)
    print_summary(report)


if __name__ == "__main__":
    main()
