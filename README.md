# SAUVC Autonomous Underwater Vehicle AI System

Complete, modular, deployment-ready AI system for the **Singapore AUV Challenge 2027 (SAUVC 2027)**.

**Rulebook version:** 2027.4.1 (updated 23 November 2026)  
**Dataset:** jack-www/sauvc-v1 (MIT license, 38 GB, 4,500 RGB images)  
**Environment:** Python 3.15.2, Colab + VS Code

---

## Project Structure

| Directory | Purpose |
|-----------|---------|
| `docs/` | Rulebook analysis, requirements, state machine, acceptance criteria, progress |
| `configs/` | Classes, preprocessing, dataset, training, inference configuration |
| `dataset_tools/` | Group 2-equivalent dataset inspection and preparation |
| `preprocessing/` | Group 3-equivalent image preprocessing pipeline |
| `training/` | PyTorch YOLO training, validation, evaluation, ONNX export (Colab) |
| `perception/inference/` | ONNX Runtime inference, postprocessing, visualization (VS Code) |
| `perception/gate/` | Gate detection, verification, geometry, alignment (first priority) |
| `perception/objects/` | Ball, drum, flare, and other object detection |
| `mission/` | Mission controller, state machine, safety manager |
| `deployment/` | Image/video/camera inference, deployment validation, packaging |
| `ros2/` | ROS2 integration (future) |
| `models/` | Checkpoints and ONNX exports |
| `outputs/` | Reports, graphs, predictions, comparisons |
| `tests/` | Unit and integration tests |
| `notebooks/` | Colab training notebook |

---

## Development Phases

1. **Rulebook & Requirements** (complete) - SAUVC 2027 rulebook analyzed, requirements documented
2. **Fresh Project Architecture** (in progress) - Python environment, configs, README
3. Dataset Inspection
4. Dataset Preparation
5. Preprocessing
6. Gate Detection (first priority)
7. Gate Validation
8. Training & Evaluation (Colab)
9. ONNX Export
10. VS Code Inference
11. Video & Live Camera
12. Deployment Package
13. Additional Object Detection
14. Mission Controller
15. ROS2 Integration
16. AUV Hardware Preparation
17. Final System Validation

---

## Critical Class Gap (read before training)

The six target classes (`red_ball`, `blue_ball`, `gate_left`, `gate_right`, `red_drum`, `blue_drum`)
are **NOT** native categories in `jack-www/sauvc-v1`. The dataset contains `gate`, `drum`, `marker`,
`flare`, `golf_ball`, `pinger` with colours stored in metadata. No automatic class mapping is
permitted. A colour-disambiguation workflow using metadata join, or additional annotation, is
required before training. See `docs/rulebook_analysis.md` Section 7.

---

## Environment

### Python
```
python --version
pip --version
```

### Install dependencies (Windows PowerShell)
```powershell
pip install -r requirements.txt
```

### Google Colab
Upload `notebooks/colab_training.ipynb` and run with GPU enabled. Install:
```python
!pip install -r requirements.txt
```

---

## Reproducibility

- Preprocessing configuration (`configs/preprocessing.yaml`) is identical for training and inference.
- Class IDs (`configs/classes.yaml`) are consistent across the entire pipeline.
- Training uses fixed seed (42) for reproducibility.
- No fabricated annotations or uncertain class mappings.

---

## Prohibited Claims

- No 100% accuracy claim.
- No training success without execution evidence.
- No ONNX correctness without PyTorch/ONNX comparison.
- No live camera functionality without camera test.
- No hardware integration without actual hardware tests.
- No real underwater validation from synthetic dataset.

---

## License

MIT
