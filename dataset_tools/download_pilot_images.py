#!/usr/bin/env python3
"""
Download only the 70 approved pilot images from Hugging Face.
Downloads images sequentially to avoid rate limiting.
Does NOT download the full 38 GB dataset.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

from huggingface_hub import hf_hub_download

DATASET_ID = "jack-www/sauvc-v1"
SELECTION_PATH = Path("outputs/reports/pilot_image_selection.json")
OUTPUT_DIR = Path("outputs/reports/pilot_images")
REPORT_PATH = Path("outputs/reports/pilot_download_report.json")

DELAY_BETWEEN_DOWNLOADS = 2.0  # seconds, to avoid rate limiting


def load_selection() -> Dict[str, Any]:
    """Load the pilot image selection."""
    with open(SELECTION_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def download_image(file_name: str, download_url: str, output_dir: Path) -> Dict[str, Any]:
    """Download a single image file."""
    result: Dict[str, Any] = {
        "file_name": file_name,
        "download_url": download_url,
        "success": False,
        "local_path": None,
        "file_size_bytes": 0,
        "error": None,
    }

    try:
        local_path = hf_hub_download(
            repo_id=DATASET_ID,
            filename=file_name,
            repo_type="dataset",
        )

        # Copy to our output directory
        output_dir.mkdir(parents=True, exist_ok=True)
        dest = output_dir / Path(file_name).name
        import shutil
        shutil.copy2(local_path, dest)

        file_size = os.path.getsize(dest)
        result["success"] = True
        result["local_path"] = str(dest)
        result["file_size_bytes"] = file_size
        print(f"  Downloaded: {file_name} ({file_size / 1024:.1f} KB)")

    except Exception as exc:
        result["error"] = str(exc)
        print(f"  FAILED: {file_name} - {exc}")

    return result


def main() -> None:
    selection = load_selection()
    total_images = selection["total_selected"]
    print(f"Pilot selection: {total_images} images")
    print(f"Output directory: {OUTPUT_DIR}")

    output_dir = OUTPUT_DIR
    results: List[Dict[str, Any]] = []
    total_size_bytes = 0
    success_count = 0
    fail_count = 0

    for layout_id, layout_data in selection["selections"].items():
        split = layout_data["split"]
        print(f"\n=== {layout_id} ({split}): {layout_data['count']} images ===")

        for img in layout_data["images"]:
            file_name = img["file_name"]
            download_url = img["download_url"]

            result = download_image(file_name, download_url, output_dir)
            results.append(result)

            if result["success"]:
                success_count += 1
                total_size_bytes += result["file_size_bytes"]
            else:
                fail_count += 1

            # Delay between downloads to avoid rate limiting
            time.sleep(DELAY_BETWEEN_DOWNLOADS)

    # Save download report
    report = {
        "total_requested": total_images,
        "success_count": success_count,
        "fail_count": fail_count,
        "total_size_bytes": total_size_bytes,
        "total_size_mb": round(total_size_bytes / (1024 * 1024), 2),
        "average_size_kb": round(total_size_bytes / success_count / 1024, 1) if success_count > 0 else 0,
        "output_directory": str(output_dir),
        "results": results,
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"\n=== Download Complete ===")
    print(f"Successful: {success_count}/{total_images}")
    print(f"Failed: {fail_count}")
    print(f"Total size: {report['total_size_mb']} MB")
    print(f"Average size: {report['average_size_kb']} KB per image")
    print(f"Report saved to: {REPORT_PATH}")


if __name__ == "__main__":
    main()
