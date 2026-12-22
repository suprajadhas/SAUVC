# SAUVC 2027 — Roboflow Project Setup

**Status:** NOT created. This document is a setup plan only.  
**Constraint:** No project created, no account authenticated, no upload performed.

---

## 1. Prerequisites (Not Yet Met)

| Prerequisite | Status | Required action |
|--------------|--------|-----------------|
| Roboflow account | Not verified | Obtain through secure channel |
| Roboflow API key | Not available | Do not paste in chat or code |
| Roboflow Python SDK | Not installed | `pip install roboflow` (when approved) |
| Roboflow CLI | Not available | Install with SDK |
| Images downloaded | Not downloaded | Selective download only |
| Annotations converted | Not converted | Use dataset_tools |

---

## 2. Project Configuration (Plan Only)

| Setting | Value | Notes |
|---------|-------|-------|
| Project name | sauvc-2027-six-class | Suggested, not created |
| Project type | Object Detection | YOLO format |
| Classes | red_ball, blue_ball, gate_left, gate_right, red_drum, blue_drum | 6 classes, fixed IDs |
| Class IDs | 0–5 | Must not change |
| Privacy | Private | Not public |
| Subscription | Free tier or approved paid | No unapproved charges |
| Split strategy | Layout-based train/val/test | Preserve original splits |
| Train/val/test | 2,700 / 900 / 900 | From dataset splits |

---

## 3. Class Configuration for Roboflow

```json
{
  "classes": [
    {"id": 0, "name": "red_ball"},
    {"id": 1, "name": "blue_ball"},
    {"id": 2, "name": "gate_left"},
    {"id": 3, "name": "gate_right"},
    {"id": 4, "name": "red_drum"},
    {"id": 5, "name": "blue_drum"}
  ]
}
```

**Constraint:** Class IDs and names must not change without explicit approval.

---

## 4. Dataset Upload Format (Plan Only)

Roboflow supports:
- Images: PNG, JPG, JPEG
- Annotations: COCO JSON, YOLO TXT, Pascal VOC XML

**Recommended:** YOLO format (`.txt` files with `<class_id> <x_center> <y_center> <width> <height>` normalized to [0,1])

**Conversion tool:** `dataset_tools/convert_annotations.py` (created in Phase 4)

---

## 5. Split Preservation (Plan Only)

| Split | Images | Layouts | Preservation method |
|-------|--------|---------|-------------------|
| Train | 2,700 | 30 | Layout-based, no leakage |
| Val | 900 | 10 | Layout-based, no leakage |
| Test | 900 | 10 | Layout-based, no leakage |

**Constraint:** Do not randomly split individual images. Every view/state/variant of a layout stays in one split.

---

## 6. Actions Required Before Project Creation

1. Obtain Roboflow account (secure channel, not chat)
2. Verify API key access (do not share key)
3. Install `pip install roboflow` in venv312
4. Download selective images (not full 38 GB)
5. Convert annotations using `dataset_tools/convert_annotations.py`
6. Validate six-class IDs and bbox correctness
7. Create private Roboflow project
8. Upload images + annotations

**STOP:** No project creation, upload, or annotation without explicit approval.

---

## 7. Files to Reference

- `configs/classes.yaml` — Six-class schema
- `configs/dataset.yaml` — Dataset configuration
- `dataset_tools/validate_annotations.py` — Annotation validation
- `dataset_tools/map_classes.py` — Class mapping (no auto-mapping)
- `dataset_tools/convert_annotations.py` — COCO to YOLO conversion
- `dataset_tools/prepare_dataset.py` — Layout-aware split preparation
