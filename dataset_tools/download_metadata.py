#!/usr/bin/env python3
"""
Download all 4,500 metadata JSON files from jack-www/sauvc-v1.
This is metadata only (~154 MB), NOT the 38 GB image dataset.
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List

from huggingface_hub import HfApi, hf_hub_download

DATASET_ID = "jack-www/sauvc-v1"
OUTPUT_DIR = Path("outputs/reports/metadata_audit")
MAX_WORKERS = 10


def download_one(filename: str) -> Dict[str, Any]:
    """Download a single metadata JSON file."""
    try:
        local_path = hf_hub_download(
            repo_id=DATASET_ID,
            filename=filename,
            repo_type="dataset",
        )
        with open(local_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {"filename": filename, "data": data, "error": None}
    except Exception as exc:
        return {"filename": filename, "data": None, "error": str(exc)}


def main() -> None:
    api = HfApi()
    
    # List all metadata JSON files
    print("Listing metadata JSON files...")
    metadata_files: List[str] = []
    for f in api.list_repo_files(DATASET_ID, repo_type="dataset"):
        if f.startswith("metadata/") and f.endswith(".json"):
            metadata_files.append(f)
    
    print(f"Found {len(metadata_files)} metadata JSON files")
    
    # Download all concurrently
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    results: List[Dict[str, Any]] = []
    errors: List[str] = []
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(download_one, f): f for f in metadata_files}
        for i, future in enumerate(as_completed(futures)):
            result = future.result()
            results.append(result)
            if result["error"]:
                errors.append(f"{result['filename']}: {result['error']}")
            if (i + 1) % 500 == 0:
                print(f"  Downloaded {i + 1}/{len(metadata_files)}...")
    
    print(f"\nDownload complete: {len(results)} files, {len(errors)} errors")
    
    # Save all metadata to a single combined JSON for analysis
    combined: Dict[str, Any] = {}
    for r in results:
        if r["data"] is not None:
            # Use filename without extension as key
            key = Path(r["filename"]).stem
            combined[key] = r["data"]
    
    combined_path = OUTPUT_DIR / "all_metadata.json"
    with open(combined_path, "w", encoding="utf-8") as f:
        json.dump(combined, f, indent=2)
    print(f"Combined metadata saved to: {combined_path}")
    
    if errors:
        err_path = OUTPUT_DIR / "download_errors.json"
        with open(err_path, "w", encoding="utf-8") as f:
            json.dump(errors, f, indent=2)
        print(f"Errors saved to: {err_path}")


if __name__ == "__main__":
    main()
