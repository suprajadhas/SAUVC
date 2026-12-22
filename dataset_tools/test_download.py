import sys
sys.path.insert(0, 'dataset_tools')
from huggingface_hub import hf_hub_download, list_repo_files

DATASET_ID = "jack-www/sauvc-v1"

# Test listing files for layout_001
files = list(list_repo_files(DATASET_ID, repo_type="dataset"))
layout_files = [f for f in files if f.startswith("images/layout_001__") and f.endswith(".png")]
print(f"Found {len(layout_files)} files for layout_001")
print(f"First 3: {layout_files[:3]}")

# Try downloading one
if layout_files:
    f = layout_files[0]
    print(f"\nDownloading {f}...")
    try:
        path = hf_hub_download(repo_id=DATASET_ID, filename=f, repo_type="dataset")
        print(f"Success: {path}")
        import os
        print(f"Size: {os.path.getsize(path)} bytes")
    except Exception as e:
        print(f"Error: {e}")