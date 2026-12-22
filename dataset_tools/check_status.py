import os
from pathlib import Path

# Check batch processor files
batch_dir = Path("C:/Users/Lenovo/Desktop/AUV1/SAUVC_AUTONOMOUS_SYSTEM/dataset_tools")
batch_files = [f for f in batch_dir.glob("batch_processor*.py")]
print("Batch processor files:")
for f in batch_files:
    print(f"  {f.name} ({f.stat().st_size} bytes)")

# Check phase 8 docs
docs_dir = Path("C:/Users/Lenovo/Desktop/AUV1/SAUVC_AUTONOMOUS_SYSTEM/docs/phase8")
docs_files = list(docs_dir.glob("*.md"))
print(f"\nPhase 8 docs ({len(docs_files)} files):")
for f in docs_files:
    print(f"  {f.name} ({f.stat().st_size} bytes)")

# Check pilot images
pilot_dir = Path("C:/Users/Lenovo/Desktop/AUV1/SAUVC_AUTONOMOUS_SYSTEM/outputs/reports/pilot_images")
pilot_images = list(pilot_dir.glob("*.png"))
print(f"\nPilot images: {len(pilot_images)}")

# Check YOLO export
yolo_dir = Path("C:/Users/Lenovo/Desktop/AUV1/SAUVC_AUTONOMOUS_SYSTEM/outputs/pilot_yolo_export")
if yolo_dir.exists():
    train_imgs = list((yolo_dir / "images/train").glob("*.png")) if (yolo_dir / "images/train").exists() else []
    train_labels = list((yolo_dir / "labels/train").glob("*.txt")) if (yolo_dir / "labels/train").exists() else []
    val_imgs = list((yolo_dir / "images/val").glob("*.png")) if (yolo_dir / "images/val").exists() else []
    val_labels = list((yolo_dir / "labels/val").glob("*.txt")) if (yolo_dir / "labels/val").exists() else []
    test_imgs = list((yolo_dir / "images/test").glob("*.png")) if (yolo_dir / "images/test").exists() else []
    test_labels = list((yolo_dir / "labels/test").glob("*.txt")) if (yolo_dir / "labels/test").exists() else []
    print(f"\nYOLO export:")
    print(f"  Train: {len(train_imgs)} images, {len(train_labels)} labels")
    print(f"  Val: {len(val_imgs)} images, {len(val_labels)} labels")
    print(f"  Test: {len(test_imgs)} images, {len(test_labels)} labels")
    data_yaml = yolo_dir / "data.yaml"
    print(f"  dataset.yaml: {data_yaml.exists()}")