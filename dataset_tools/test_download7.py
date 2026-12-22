from huggingface_hub import hf_hub_download, list_repo_files
from pathlib import Path

DATASET_ID = "jack-www/sauvc-v1"

# Test 1: List all files and filter for layout_001
print("Step 1: List all repo files...")
files = list(list_repo_files(DATASET_ID, repo_type="dataset"))
layout_files = [f for f in files if f.startswith("images/layout_001__") and f.endswith(".png")]
print(f"Found {len(layout_files)} files for layout_001")
if layout_files:
    print(f"  First: {layout_files[0]}")
    print(f"  Last: {layout_files[-1]}")

# Test 2: Download first file
if layout_files:
    f = layout_files[0]
    print(f"\nDownloading {f}...")
    try:
        path = hf_hub_download(repo_id=DATASET_ID, filename=f, repo_type="dataset")
        print(f"  Success: {path}")
    except Exception as e:
        print(f"  Error: {type(e).__name__}: {e}")

# Test 3: Download second file
if len(layout_files) > 1:
    f = layout_files[1]
    print(f"\nDownloading {f}...")
    try:
        path = hf_hub_download(repo_id=DATASET_ID, filename=f, repo_type="dataset")
        print(f"  Success: {path}")
    except Exception as e:
        print(f"  Error: {type(e).__name__}: {e}")