#!/usr/bin/env python3
"""
Direct download test - try downloading specific layout_001 images directly.
"""
from huggingface_hub import hf_hub_download

DATASET_ID = "jack-www/sauvc-v1"

# Try downloading specific images directly
test_files = [
    "images/layout_001__layout_001_view_00__light_0_haze_0.png",
    "images/layout_001__layout_001_view_01__light_0_haze_0.png",
    "images/layout_001__layout_001_view_02__light_0_haze_0.png",
]

for f in test_files:
    try:
        path = hf_hub_download(repo_id=DATASET_ID, filename=f, repo_type="dataset")
        print(f"Downloaded: {f} -> {path}")
        import os
        print(f"  Size: {os.path.getsize(path)} bytes")
    except Exception as e:
        print(f"Error downloading {f}: {e}")