import sys
sys.path.insert(0, 'dataset_tools')
from huggingface_hub import hf_hub_download, list_repo_files

DATASET_ID = "jack-www/sauvc-v1"

# Test 1: List repo files
print("Testing list_repo_files...")
try:
    files = list(list_repo_files(DATASET_ID, repo_type="dataset"))
    print(f"  Success: {len(files)} files found")
    # Show first 5 image files
    image_files = [f for f in files if f.startswith("images/layout_001__") and f.endswith(".png")]
    print(f"  Found {len(image_files)} images for layout_001")
    if image_files:
        print(f"  First 5: {image_files[:5]}")
except Exception as e:
    print(f"  ERROR: {e}")

# Test 2: Download a single image
print("\nTesting hf_hub_download...")
try:
    path = hf_hub_download(
        repo_id=DATASET_ID,
        filename="images/layout_001__layout_001_view_00__light_0_haze_0.png",
        repo_type="dataset",
    )
    print(f"  Success: Downloaded to {path}")
    import os
    print(f"  File size: {os.path.getsize(path)} bytes")
except Exception as e:
    print(f"  ERROR: {e}")