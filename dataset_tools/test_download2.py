import sys
sys.path.insert(0, 'dataset_tools')
from huggingface_hub import hf_hub_download, list_repo_files

DATASET_ID = "jack-www/sauvc-v1"

# Test the exact same code path as batch_processor
layout_id = "layout_001"
files = list(list_repo_files(DATASET_ID, repo_type="dataset"))
layout_files = [f for f in files if f.startswith(f"images/layout_{layout_id}__") and f.endswith(".png")]
print(f"Found {len(layout_files)} files for layout_001")

# Try downloading just the first one
if layout_files:
    f = layout_files[0]
    print(f"Downloading {f}...")
    try:
        local_path = hf_hub_download(repo_id=DATASET_ID, filename=f, repo_type="dataset")
        print(f"Success: {local_path}")
    except Exception as e:
        print(f"Error: {type(e).__name__}: {e}")