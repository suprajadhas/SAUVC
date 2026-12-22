import cv2
import numpy
import yaml
import json
from pathlib import Path

print("OpenCV:", cv2.__version__)
print("NumPy:", numpy.__version__)
print("PyYAML:", yaml.__version__)

# Check pilot images
images_dir = Path("outputs/reports/pilot_images")
labels_dir = Path("outputs/reports/pilot_annotations/labels")
manifest_path = Path("perception/annotation_review_tool/manifest.json")

image_files = list(images_dir.glob("*.png"))
label_files = list(labels_dir.glob("*.txt"))

print(f"\nPilot images: {len(image_files)}")
print(f"Label files: {len(label_files)}")

# Check manifest
if manifest_path.exists():
    with open(manifest_path) as f:
        manifest = json.load(f)
    print(f"Manifest images: {len(manifest.get('images', []))}")
else:
    print("Manifest: NOT FOUND")

# Show sample label content
sample_label = labels_dir / "layout_000__layout_000_view_00__light_0_haze_0.txt"
if sample_label.exists():
    print(f"\nSample label ({sample_label.name}):")
    print(sample_label.read_text())

# Show sample image dimensions
sample_img = list(images_dir.glob("*.png"))[0]
img = cv2.imread(str(sample_img))
if img is not None:
    print(f"\nSample image ({sample_img.name}): {img.shape[1]}x{img.shape[0]}x{img.shape[2]}")

# Check classes.yaml
classes_path = Path("configs/classes.yaml")
if classes_path.exists():
    with open(classes_path) as f:
        classes = yaml.safe_load(f)
    print(f"\nClasses: {classes['names']}")
