from huggingface_hub import hf_hub_download, list_repo_files
from pathlib import Path

DATASET_ID = "jack-www/sauvc-v1"

def download_images_for_layout(layout_id: str) -> list[dict]:
    downloaded = []
    files = list(list_repo_files(DATASET_ID, repo_type="dataset"))
    print(f"  Total files in repo: {len(files)}")
    layout_files = [f for f in files if f.startswith(f"images/layout_{layout_id}__") and f.endswith(".png")]
    print(f"  Found {len(layout_files)} files for layout {layout_id}")
    print(f"  First 3: {layout_files[:3]}")
    
    for img_file in sorted(layout_files[:3]):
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

if __name__ == "__main__":
    result = download_images_for_layout("layout_001")
    print(f"\nTotal downloaded: {len(result)}")