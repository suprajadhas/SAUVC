import os
from pathlib import Path

# Search more broadly for sauvc_review_data
search_roots = [
    Path(os.environ.get("LOCALAPPDATA", "")),
    Path(os.environ.get("APPDATA", "")),
]

found = False
for root in search_roots:
    if not root.exists():
        continue
    for p in root.rglob("*"):
        try:
            if p.is_file() and p.stat().st_size < 10_000_000:  # Skip files > 10MB
                content = p.read_bytes()
                if b"sauvc_review_data" in content:
                    print(f"FOUND: {p}")
                    found = True
        except Exception:
            pass

if not found:
    print("No sauvc_review_data found anywhere on the system.")
