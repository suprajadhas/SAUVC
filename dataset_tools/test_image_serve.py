import urllib.request
import urllib.error

BASE = "http://localhost:8080"

def test_image_serve(image_path):
    """Test if an image is served via HTTP."""
    url = f"{BASE}/{image_path}"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as resp:
            data = resp.read()
            print(f"  OK: {image_path} - {len(data)} bytes, Content-Type: {resp.headers.get('Content-Type')}")
            return True
    except Exception as e:
        print(f"  ERROR: {image_path} - {e}")
        return False

# Test the first image
test_image_serve("outputs/reports/pilot_images/layout_000__layout_000_view_00__light_0_haze_0.png")

# Test manifest
try:
    req = urllib.request.Request(f"{BASE}/perception/annotation_review_tool/manifest.json")
    with urllib.request.urlopen(req) as resp:
        data = resp.read().decode()
        print(f"\nManifest OK: {len(data)} bytes")
        import json
        manifest = json.loads(data)
        print(f"  First image_path: {manifest['images'][0]['image_path']}")
except Exception as e:
    print(f"\nManifest ERROR: {e}")

# Test review tool HTML
try:
    req = urllib.request.Request(f"{BASE}/perception/annotation_review_tool/review_tool.html")
    with urllib.request.urlopen(req) as resp:
        data = resp.read().decode()
        print(f"\nReview tool HTML OK: {len(data)} bytes")
except Exception as e:
    print(f"\nReview tool HTML ERROR: {e}")
