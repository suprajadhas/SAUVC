# SAUVC 2027 — Pilot Audit Report (Phase 8)

**Date:** 2026-12-15  
**Pilot Size:** 70 images  
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Status:** Pilot complete, ready for scaling decision

---

## 1. Pilot Overview

| Metric | Value |
|--------|-------|
| Total pilot images | 70 |
| Total annotations | 353 |
| Layouts covered | 6 (layout_000, 003, 004, 010, 013, 014) |
| Splits covered | Train (26), Val (18), Test (26) |
| Negative images | 12 |
| Images with annotations | 58 |

---

## 2. Export Verification

### 2.1 File Counts

| Output | Expected | Actual | Status |
|--------|----------|--------|--------|
| Annotated images | 70 | 70 | ✅ |
| YOLO images (train) | 26 | 26 | ✅ |
| YOLO images (val) | 18 | 18 | ✅ |
| YOLO images (test) | 26 | 26 | ✅ |
| YOLO labels (train) | 26 | 26 | ✅ |
| YOLO labels (val) | 18 | 18 | ✅ |
| YOLO labels (test) | 26 | 26 | ✅ |
| Total YOLO images | 70 | 70 | ✅ |
| Total YOLO labels | 70 | 70 | ✅ |
| Total annotations | 353 | 353 | ✅ |
| Empty labels (negative) | 12 | 12 | ✅ |

### 2.2 Class Distribution

| Class | ID | Count | Basis |
|-------|----|-------|-------|
| red_ball | 0 | 44 | HSV colour analysis |
| blue_ball | 1 | 13 | HSV colour analysis |
| gate_left | 2 | 45 | Gate split approximation |
| gate_right | 3 | 45 | Gate split approximation |
| red_drum | 4 | 154 | Metadata colour verified |
| blue_drum | 5 | 52 | Metadata colour verified |
| **Total** | | **353** | |

### 2.3 Split Consistency

| Layout | Split | Images | Status |
|--------|-------|--------|--------|
| layout_000 | train | 13 | ✅ |
| layout_010 | train | 13 | ✅ |
| layout_003 | val | 13 | ✅ |
| layout_013 | val | 5 | ✅ |
| layout_004 | test | 13 | ✅ |
| layout_014 | test | 13 | ✅ |

No data leakage detected. Each layout is assigned to exactly one split.

---

## 3. Output Files

| File | Path | Description |
|------|------|-------------|
| Annotated images | `outputs/annotated_pilot/images/` | 70 PNG images with bounding boxes |
| Contact sheet | `outputs/annotated_pilot/contact_sheet.jpg` | Overview of all annotated images |
| Annotation summary | `outputs/annotated_pilot/annotation_summary.md` | Per-image annotation counts |
| YOLO images | `outputs/pilot_yolo_export/images/{train,val,test}/` | Copied original images |
| YOLO labels | `outputs/pilot_yolo_export/labels/{train,val,test}/` | YOLO format .txt files |
| Dataset config | `outputs/pilot_yolo_export/data.yaml` | Dataset configuration |

---

## 4. Limitations

- **Annotations are NOT human-reviewed.** All 353 annotations are automatic proposals requiring human verification.
- **Gate component separation** is approximated by splitting the full gate bbox into left/right halves. Requires human refinement.
- **Golf ball colours** are estimated via HSV analysis. Requires visual confirmation.
- **Drum colours** are derived from per-image metadata JSON. Requires visual confirmation.
- **Pilot only:** 70 images out of 4,500 total (~1.6% of dataset).

---

## 5. Readiness for Scaling

The pilot export is complete and validated. The same workflow can be applied to the remaining 4,430 images, subject to:

1. Downloading additional images from Hugging Face (selective, not full 38 GB)
2. Running the same automatic annotation pipeline
3. Running technical validation
4. Human review of uncertain annotations
5. Export to YOLO format

**Awaiting explicit approval before proceeding to full dataset processing.**
