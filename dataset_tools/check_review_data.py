import os
from pathlib import Path

# Check Chrome and Edge localStorage for sauvc data
browsers = [
    Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "User Data" / "Default" / "Local Storage",
    Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Edge" / "User Data" / "Default" / "Local Storage",
]

for browser_dir in browsers:
    if not browser_dir.exists():
        print(f"Not found: {browser_dir}")
        continue
    print(f"\nChecking: {browser_dir}")
    for level_set_dir in browser_dir.glob("leveldb*"):
        for ldb_file in level_set_dir.glob("*.ldb"):
            try:
                content = ldb_file.read_bytes()
                if b"sauvc_review_data" in content or b"review_data" in content:
                    print(f"  FOUND review data in: {ldb_file}")
                    # Extract readable strings
                    text = content.decode("utf-8", errors="ignore")
                    import re
                    matches = re.findall(r'sauvc_review_data[^}]*}', text)
                    for m in matches[:5]:
                        print(f"    {m[:200]}")
            except Exception as e:
                pass
