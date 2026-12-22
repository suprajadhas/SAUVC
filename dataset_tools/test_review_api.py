import json
import urllib.request
import urllib.error

BASE = "http://localhost:8080/api"

def test_get_review():
    """Test GET /api/review - should return empty or existing data."""
    print("=== Test 1: GET /api/review ===")
    try:
        req = urllib.request.Request(f"{BASE}/review")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            print(f"  Status: 200 OK")
            print(f"  Data: {json.dumps(data, indent=2)[:200]}")
            return data
    except Exception as e:
        print(f"  ERROR: {e}")
        return {}

def test_post_review(test_data):
    """Test POST /api/review - save review data."""
    print("\n=== Test 2: POST /api/review ===")
    try:
        body = json.dumps(test_data).encode("utf-8")
        req = urllib.request.Request(
            f"{BASE}/review",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read().decode())
            print(f"  Status: 200 OK")
            print(f"  Response: {result}")
            return True
    except Exception as e:
        print(f"  ERROR: {e}")
        return False

def test_get_review_after_save():
    """Test GET /api/review after saving - should return the saved data."""
    print("\n=== Test 3: GET /api/review after save ===")
    try:
        req = urllib.request.Request(f"{BASE}/review")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            print(f"  Status: 200 OK")
            print(f"  Data: {json.dumps(data, indent=2)[:300]}")
            return data
    except Exception as e:
        print(f"  ERROR: {e}")
        return {}

def test_get_review_status():
    """Test GET /api/review/status - return statistics."""
    print("\n=== Test 4: GET /api/review/status ===")
    try:
        req = urllib.request.Request(f"{BASE}/review/status")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            print(f"  Status: 200 OK")
            print(f"  Stats: {json.dumps(data, indent=2)}")
            return data
    except Exception as e:
        print(f"  ERROR: {e}")
        return None

def main():
    # Test 1: Initial GET should return empty
    initial = test_get_review()
    assert initial == {}, f"Expected empty, got {initial}"
    print("  PASS: Initial review data is empty")

    # Test 2: POST test data
    test_data = {
        "test_sample_1": {"status": "approved", "annotations": []},
        "test_sample_2": {"status": "rejected", "annotations": []},
        "test_sample_3": {"status": "uncertain", "annotations": []},
    }
    success = test_post_review(test_data)
    assert success, "POST should succeed"
    print("  PASS: POST review data succeeded")

    # Test 3: GET after save should return saved data
    saved = test_get_review_after_save()
    assert "test_sample_1" in saved, "test_sample_1 should be in saved data"
    assert saved["test_sample_1"]["status"] == "approved", "test_sample_1 should be approved"
    assert saved["test_sample_2"]["status"] == "rejected", "test_sample_2 should be rejected"
    assert saved["test_sample_3"]["status"] == "uncertain", "test_sample_3 should be uncertain"
    print("  PASS: Saved data matches what was posted")

    # Test 4: GET status should return correct counts
    status = test_get_review_status()
    assert status["total"] == 3, f"Expected total=3, got {status['total']}"
    assert status["approved"] == 1, f"Expected approved=1, got {status['approved']}"
    assert status["rejected"] == 1, f"Expected rejected=1, got {status['rejected']}"
    assert status["uncertain"] == 1, f"Expected uncertain=1, got {status['uncertain']}"
    assert status["pending"] == 0, f"Expected pending=0, got {status['pending']}"
    print("  PASS: Status counts are correct")

    print("\n=== ALL TESTS PASSED ===")

if __name__ == "__main__":
    main()