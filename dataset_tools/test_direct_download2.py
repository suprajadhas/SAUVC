from huggingface_hub import hf_hub_download
from pathlib import Path

DATASET_ID = "jack-www/sauvc-v1"

layout_id = "layout_001"

# Try all 90 combinations
downloaded = []
for view in range(10):
    for light in range(3):
        for haze in range(3):
            file_name = f"images/layout_{layout_id}__layout_{layout_id}_view_{view:02d}__light_{light}_haze_{haze}.png"
            try:
                local_path = hf_hub_download(
                    repo_id=DATASET_ID,
                    filename=file_name,
                    repo_type="dataset",
                )
                downloaded.append({
                    "file_name": file_name,
                    "local_path": str(local_path),
                    "layout_id": layout_id,
                })
                print(f"  Downloaded: {file_name}")
            except Exception as e:
                pass  # File doesn't exist, skip silently

print(f"\nTotal downloaded: {len(downloaded)}")
if downloaded:
    print(f"First: {downloaded[0]['file_name']}")
    print(f"Last: {downloaded[-1]['file_name']}")