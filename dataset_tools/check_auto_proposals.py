from pathlib import Path

auto_dir = Path("outputs/reports/pilot_annotations/auto_proposals")
files = list(auto_dir.glob("*.txt"))

for f in sorted(files)[:3]:
    print(f"=== {f.name} ===")
    content = f.read_text().strip()
    if content:
        lines = content.split("\n")
        print(f"Lines: {len(lines)}")
        print("First 5:")
        for line in lines[:5]:
            print(f"  {line}")
    else:
        print("(empty)")
    print()
