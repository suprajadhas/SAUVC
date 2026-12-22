from huggingface_hub import list_repo_files

DATASET_ID = "jack-www/sauvc-v1"

# Call list_repo_files directly
files_iter = list_repo_files(DATASET_ID, repo_type="dataset")
print(f"Type: {type(files_iter)}")
print(f"First 10 items:")
count = 0
for f in files_iter:
    print(f"  {f}")
    count += 1
    if count >= 10:
        break

print(f"\nTotal items iterated: {count}")

# Now try again with a fresh iterator
print("\n--- Second call ---")
files_iter2 = list_repo_files(DATASET_ID, repo_type="dataset")
layout_files = [f for f in files_iter2 if f.startswith("images/layout_001__") and f.endswith(".png")]
print(f"Found {len(layout_files)} files for layout_001")
print(f"First 3: {layout_files[:3]}")