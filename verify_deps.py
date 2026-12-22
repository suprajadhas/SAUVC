import sys
import torch
import cv2
import onnx
import onnxruntime as ort
import numpy as np
import yaml
import huggingface_hub
from datasets import load_dataset
import tqdm
from PIL import Image

print("=== Dependency Verification ===")
print(f"Python: {sys.version}")
print(f"PyTorch: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA device: {torch.cuda.get_device_name(0)}")
print(f"OpenCV: {cv2.__version__}")
print(f"ONNX: {onnx.__version__}")
print(f"ONNX Runtime: {ort.__version__}")
print(f"NumPy: {np.__version__}")
print(f"PyYAML: {yaml.__version__}")
print(f"huggingface_hub: {huggingface_hub.__version__}")
print(f"datasets: {load_dataset.__module__}")
print(f"PIL/Pillow: {Image.__version__}")
print(f"tqdm: {tqdm.__version__}")

# Check Ultralytics YOLO availability
try:
    import ultralytics
    print(f"Ultralytics YOLO: {ultralytics.__version__}")
except ImportError:
    print("Ultralytics YOLO: NOT installed (will install separately for training)")

print()
print("=== All core dependencies verified ===")
