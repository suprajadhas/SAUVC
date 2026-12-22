from pathlib import Path
import os
import re

def check_ldb_dir(label, ldb_dir):
    print(f"Checking {label}: {ldb_dir}")
    if not ldb_dir.exists():
        print(f"  Not found")
        return False
    
    found = False
    for f in ldb_dir.glob("*.ldb"):
        try:
            content = f.read_bytes()
            if b"sauvc_review_data" in content:
                print(f"  FOUND: {f} ({len(content)} bytes)")
                text = content.decode("utf-8", errors="ignore")
                matches = re.findall(r'sauvc_review_data[^,}]*[^,}]*}', text)
                for m in matches[:5]:
                    print(f"    {m[:300]}")
                found = True
        except Exception:
            pass
    
    if not found:
        print(f"  No sauvc_review_data found")
    return found

chrome_ldb = Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "User Data" / "Default" / "Local Storage" / "leveldb"
edge_ldb = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Edge" / "User Data" / "Default" / "Local Storage" / "leveldb"

check_ldb_dir("Chrome", chrome_ldb)
check_ldb_dir("Edge", edge_ldb)
