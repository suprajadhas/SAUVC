# SAUVC 2027 — Roboflow Export Validation

**Status:** Validation plan only. No dataset exported, no project created.

---

## 1. Pre-Export Validation Checks

| Check | Method | Pass criterion |
|-------|--------|----------------|
| Six-class IDs | Validate class_id ∈ {0,1,2,3,4,5} | 100% of annotations |
| Bbox validity | x_min ≥ 0, y_min ≥ 0, x_max ≤ width, y_max ≤ height | 100% of annotations |
| Positive dimensions | width > 0, height > 0 | 100% of annotations |
| Missing labels | Every annotated object has a class | 100% coverage |
| Duplicate images | Same file_name appears once per split | 0 duplicates |
| Incorrect mappings | No gate→gate_left auto-mapping | 0 auto-mapped gates |
| Uncertain colours | All colours visually verified | 0 uncertain labels |
| Gate components | left_post and right_post are separate bboxes | 2 bboxes per gate |
| Split integrity | Layouts disjoint across train/val/test | 0 leaked layouts |
| Negative images | 900 negatives preserved, no labels | 900 images, 0 annotations |

---

## 2. YOLO Format Export Specification

| Field | Format | Range |
|-------|--------|-------|
| class_id | Integer | 0–5 |
| x_center | Float | 0.0–1.0 |
| y_center | Float | 0.0–1.0 |
| width | Float | 0.0–1.0 |
| height | Float | 0.0–1.0 |

**File format:** `<class_id> <x_center> <y_center> <width> <height>` per line, one `.txt` file per image.

**Conversion tool:** `dataset_tools/convert_annotations.py`

---

## 3. Split Export Structure

```
dataset/
├── train/
│   ├── images/  (2,700 images)
│   └── labels/  (2,700 .txt files)
├── val/
│   ├── images/  (900 images)
│   └── labels/  (900 .txt files)
└── test/
    ├── images/  (900 images)
    └── labels/  (900 .txt files)
```

**dataset.yaml:**
```yaml
nc: 6
names:
  0: red_ball
  1: blue_ball
  2: gate_left
  3: gate_right
  4: red_drum
  5: blue_drum
train: train/images
val: val/images
test: test/images
```

---

## 4. Validation Report Structure

| Section | Content |
|---------|---------|
| Class distribution | Count per class per split |
| Bbox statistics | Min/max/mean width/height |
| Invalid bboxes | Count and file references |
| Missing labels | Count and file references |
| Duplicate images | Count and file references |
| Split leakage | Layout overlap check |
| Negative images | Count per split |
| Uncertain annotations | Count requiring review |

---

## 5. Export Blockers (Must Be Resolved First)

| Blocker | Status |
|---------|--------|
| Roboflow account not available | Not verified |
| No images downloaded | Only metadata fetched |
| No annotations converted | COCO→YOLO not yet run |
| No class mapping finalized | gate_left/gate_right/red_ball/blue_ball need annotation |
| No approval for export | Pending user approval |

---

## 6. Roboflow Export (If Approved)

| Step | Action |
|------|--------|
| 1 | Create private Roboflow project |
| 2 | Upload images + YOLO labels |
| 3 | Verify class mapping in Roboflow UI |
| 4 | Export dataset in desired format |
| 5 | Download exported dataset for training |

**Constraint:** No export without explicit approval.

---

## 7. Files to Reference

- `configs/classes.yaml` — Six-class schema (IDs 0–5)
- `configs/dataset.yaml` — Dataset configuration
- `dataset_tools/validate_annotations.py` — Pre-export validation
- `dataset_tools/convert_annotations.py` — COCO to YOLO conversion
- `dataset_tools/generate_reports.py` — Quality reports
