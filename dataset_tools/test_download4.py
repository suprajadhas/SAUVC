from huggingface_hub import hf_hub_download, list_repo_files as list_repo_files_fn
from pathlib import Path

DATASET_ID = "jack-www/sauvc-v1"

# Test 1: Call list_repo_files directly at module level
print("Test 1: Module-level call")
files = list(list_repo_files_fn(DATASET_ID, repo_type="dataset"))
layout_files = [f for f in files if f.startswith("images/layout_001__") and f.endswith(".png")]
print(f"  Found {len(layout_files)} files for layout_001")

# Test 2: Call inside a function
print("\nTest 2: Inside function")
def test_inside_function():
    files2 = list(list_repo_files_fn(DATASET_ID, repo_type="dataset"))
    layout_files2 = [f for f in files2 if f.startswith("images/layout_001__") and f.endswith(".png")]
    print(f"  Found {len(layout_files2)} files for layout_001")
    return len(layout_files2)

count = test_inside_function()
print(f"  Returned count: {count}")

# Test 3: Call again after first call
print("\nTest 3: Second call inside function")
files3 = list(list_repo_files_fn(DATASET_ID, repo_type="dataset"))
layout_files3 = [f for f in files3 if f.startswith("images/layout_001__") and f.endswith(".png")]
print(f"  Found {len(layout_files3)} files for layout_001")