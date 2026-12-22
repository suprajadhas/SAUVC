from huggingface_hub import hf_hub_download, list_repo_files
from pathlib import Path

DATASET_ID = "jack-www/sauvc-v1"

files = list(list_repo_files(DATASET_ID, repo_type="dataset"))
print(f"Total files in repo: {len(files)}")

# Check if layout_001 files exist
layout_files = [f for f in files if f.startswith("images/layout_001__") and f.endswith(".png")]
print(f"Found {len(layout_files)} files for layout_001")

# Also check layout_002
layout_files_002 = [f for f in files if f.startswith("images/layout_002__") and f.endswith(".png")]
print(f"Found {len(layout_files_002)} files for layout_002")

# Show some examples
if layout_files:
    print(f"  layout_001 examples: {layout_files[:3]}")
if layout_files_002:
    print(f"  layout_002 examples: {layout_files_002[:3]}")

# Download layout_001 images
print("\nDownloading layout_001 images...")
downloaded = 0
for f in layout_files:
    try:
        local_path = hf_hub_download(repo_id=DATASET_ID, filename=f, repo_type="dataset")
        downloaded += 1
        print(f"  Downloaded: {f} ({local_path})")
    except Exception as e:
        print(f"  Error downloading {f}: {e}")
        break  # Stop after first error

print(f"\nTotal downloaded: {downloaded}")