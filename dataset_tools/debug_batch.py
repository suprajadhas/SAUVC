#!/usr/bin/env python3
"""Debug version of batch processor to find the issue."""
from huggingface_hub import hf_hub_download, list_repo_files
from pathlib import Path
from datetime import datetime
import json

DATASET_ID = "jack-www/sauvc-v1"
BATCH_OUTPUT_DIR = Path("outputs/pilot_yolo_export/batch_001")
BATCH_IMAGES_DIR = BATCH_OUTPUT_DIR / "images" / "train"

def load_batch_selection(batch_id: str) -> dict:
    batch_path = Path(f"docs/phase8/{batch_id}.json")
    with open(batch_path, "r", encoding="utf-8") as f:
        return json.load(f)

def download_images_for_layout(layout_id: str) -> list[dict]:
    downloaded = []
    files = list(list_repo_files(DATASET_ID, repo_type="dataset"))
    layout_files = [f for f in files if f.startswith(f"images/layout_{layout_id}__") and f.endswith(".png")]
    print(f"  Found {len(layout_files)} files for layout {layout_id}")
    
    for img_file in sorted(layout_files[:3]):  # Only download first 3 for testing
        try:
            local_path = hf_hub_download(repo_id=DATASET_ID, filename=img_file, repo_type="dataset")
            downloaded.append({
                "file_name": img_file,
                "local_path": str(local_path),
                "layout_id": layout_id,
            })
            print(f"  Downloaded: {img_file}")
        except Exception as e:
            print(f"  WARNING: Failed to download {img_file}: {e}")
    
    return downloaded

def main():
    batch_config = load_batch_selection("batch_001")
    
    for split, layouts in batch_config["splits"].items():
        for layout_id in layouts:
            print(f"\nProcessing layout {layout_id} (split: {split})...")
            layout_images = download_images_for_layout(layout_id)
            print(f"  Downloaded {len(layout_images)} images")

if __name__ == "__main__":
    main()