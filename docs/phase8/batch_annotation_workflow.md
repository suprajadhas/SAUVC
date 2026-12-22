# SAUVC 2027 — Batch Annotation Workflow (Phase 8, Task 3)

**Date:** 2026-12-15  
**Dataset:** jack-www/sauvc-v1 (4,500 total images)  
**Pilot complete:** 70 images (6 layouts)  
**Remaining:** 4,430 images (44 layouts)  
**Status:** Design only — NOT implemented. Do not process remaining images without explicit approval.

---

## 1. Batch Structure

### 4,430 Remaining Images

| Split | Total Images | Pilot Images | Remaining Images | Remaining Layouts |
|-------|-------------|--------------|------------------|-------------------|
| Train | ~2,700 | 26 | ~2,674 | layout_001, 002, 005, 006, 007, 011, 012, 015, 016, 017, 020, 021, 022, 025, 026, 027, 030, 031, 032, 035, 036, 037, 040, 041, 042, 045, 046, 047 |
| Val | ~900 | 18 | ~882 | layout_008, 018, 023, 028, 033, 038, 043, 048 |
| Test | ~900 | 26 | ~874 | layout_009, 014, 019, 024, 029, 034, 039, 044, 049 |

**Layout-based splits:** Every view/state/variant of a layout must stay in the same split. No random splitting of individual images.

### Batch Size

| Parameter | Value |
|-----------|-------|
| Batch size | 100-200 images (2-3 layouts per batch) |
| Estimated batches | ~22-45 batches |
| Estimated annotations per batch | ~500-1,000 |
| Estimated review time per batch | ~3-6 hours |

### Batch Order

Batches are processed in layout order to maintain logical grouping:

| Batch | Layouts | Approx. Images | Split |
|-------|---------|----------------|-------|
| 1 | layout_001, 002 | ~100 | Train |
| 2 | layout_005, 006 | ~100 | Train |
| ... | ... | ... | ... |
| Last | Remaining layouts | ~200 | Mixed |

---

## 2. Batch Processing Pipeline

Each batch follows the same 5-step pipeline:

```
[1. Select] → [2. Download metadata + images] → [3. Auto-annotate] → [4. Validate] → [5. Human review]
```

### Step 1: Select Batch

Select layouts from the remaining unprocessed pool. All views/variants of selected layouts are included together.

```
Input: Layout IDs for this batch
Output: Batch manifest with image list, splits, layouts
```

### Step 2: Download Metadata + Images

Download only the metadata JSON files and images for the current batch (NOT the full 38 GB dataset).

| Download Type | Size per Batch | Notes |
|---------------|----------------|-------|
| Metadata JSON | ~3-7 MB | Per-image metadata JSON for batch layouts |
| Images | ~200-400 MB | 100-200 images × ~2 MB each |

### Step 3: Automatic Annotation

Run `dataset_tools/auto_annotate_pilot.py` with the batch selection file:

| Annotation Type | Source | Confidence | Human Review Needed |
|-----------------|--------|------------|---------------------|
| red_drum | Metadata colour (world_instances[].color) | 0.85 | Yes — visual confirmation |
| blue_drum | Metadata colour (world_instances[].color) | 0.85 | Yes — visual confirmation |
| red_ball | HSV colour analysis | 0.70 | Yes — visual confirmation |
| blue_ball | HSV colour analysis | 0.70 | Yes — visual confirmation |
| gate_left | Gate bbox split approximation | 0.60 | Yes — bbox refinement |
| gate_right | Gate bbox split approximation | 0.60 | Yes — bbox refinement |
| Negative images | No objects | N/A | Yes — confirm empty |

---

## 3. Automatic vs Human Review Classification

### Automatically Annotatable (High Confidence)

| Class | ID | Count (pilot) | Source | Human Review |
|-------|----|---------------|--------|--------------|
| red_drum | 4 | 154 | Metadata colour verified | Visual confirmation only |
| blue_drum | 5 | 52 | Metadata colour verified | Visual confirmation only |

### Requires Human Verification

| Class | ID | Count (pilot) | Reason | Review Time |
|-------|----|---------------|--------|-------------|
| red_ball | 0 | 44 | HSV colour may be wrong | 30 seconds |
| blue_ball | 1 | 13 | HSV colour may be wrong | 30 seconds |
| gate_left | 2 | 45 | Split from full gate bbox | 45 seconds |
| gate_right | 3 | 45 | Split from full gate bbox | 45 seconds |

### Negative Images

| Item | Count (pilot) | Action |
|------|---------------|--------|
| Negative images | 12 | Confirm no objects present |

---

## 4. Progress Tracking

### Batch Progress File

Each batch generates a progress file:

```
outputs/reports/pilot_annotations/batch_<N>_progress.json
{
  "batch_id": 1,
  "layouts": ["layout_001", "layout_002"],
  "split": "train",
  "total_images": 100,
  "images_processed": 0,
  "images_reviewed": 0,
  "total_annotations": 0,
  "approved": 0,
  "rejected": 0,
  "uncertain": 0,
  "negative": 0,
  "errors": [],
  "status": "in_progress"
}
```

### Global Progress File

```
outputs/reports/pilot_annotations/batch_progress.json
{
  "total_images": 4500,
  "images_processed": 70,
  "images_reviewed": 0,
  "total_annotations": 353,
  "batches_completed": 0,
  "batches_total": ~22-45,
  "overall_progress_percent": 1.56
}
```

---

## 5. Error Handling

### Error Categories

| Error Type | Detection | Action |
|------------|-----------|--------|
| Missing image file | File not found on disk | Skip image, log error, continue |
| Invalid bbox | Outside image bounds | Flag for review, exclude from export |
| Invalid class ID | Not in 0-5 | Flag for review, exclude from export |
| Duplicate bbox | IoU > 0.3 with another | Flag for review |
| Split leakage | Layout in multiple splits | Block batch, investigate |
| Download failure | Network error | Retry up to 3 times, then skip |
| Metadata missing | No per-image JSON | Mark as uncertain, human review |

### Error Logging

All errors are logged to:
```
outputs/reports/pilot_annotations/batch_<N>_errors.json
```

### Recovery

- Failed downloads: Retry up to 3 times with exponential backoff
- Invalid annotations: Flag for human review, exclude from export
- Missing images: Skip, log, continue with remaining images

---

## 6. Validation Reports Per Batch

### Batch Validation Report

```
outputs/reports/pilot_annotations/batch_<N>_validation_report.json
{
  "batch_id": 1,
  "layouts": ["layout_001", "layout_002"],
  "split": "train",
  "total_images": 100,
  "total_annotations": 500,
  "valid_annotations": 495,
  "invalid_annotations": 5,
  "uncertain_annotations": 200,
  "class_distribution": {...},
  "errors": [...],
  "warnings": [...],
  "passed_validation": true
}
```

### Validation Checks Per Batch

| Check | Threshold | Action if Failed |
|-------|-----------|-----------------|
| Invalid bboxes | 0% | Block export, fix and retry |
| Invalid class IDs | 0% | Block export, fix and retry |
| Duplicate bboxes | <1% | Flag for review |
| Split leakage | 0% | Block batch, investigate |
| Missing annotations | <5% | Warn, continue |

---

## 7. Uncertain Annotation Handling

### Uncertain Categories

| Category | Count (pilot) | Handling |
|----------|---------------|----------|
| Golf ball colour | 57 | Mark uncertain, human review |
| Gate post separation | 45 | Mark uncertain, human review |
| Drum colour | 206 | Mark uncertain, human review |

### Uncertain Annotation Storage

Uncertain annotations are stored separately:

```
outputs/reports/pilot_annotations/uncertain/batch_<N>/
├── uncertain_annotations.json
└── images/  (images with uncertain annotations)
```

### Uncertain Annotation Lifecycle

1. Auto-classified as uncertain (low confidence)
2. Human reviewer examines
3. Decision: Approve / Reject / Correct
4. If approved → Move to approved set
5. If rejected → Exclude from export
6. If corrected → Update bbox/class, mark as approved

---

## 8. Output Directory Structure

```
outputs/
├── annotated_pilot/          (Phase 7 — 70 images, COMPLETE)
│   ├── images/
│   ├── contact_sheet.jpg
│   └── annotation_summary.md
├── pilot_yolo_export/        (Phase 7 — 70 images, COMPLETE)
│   ├── images/
│   │   ├── train/
│   │   ├── val/
│   │   └── test/
│   ├── labels/
│   │   ├── train/
│   │   ├── val/
│   │   └── test/
│   └── data.yaml
├── batch_exports/            (Phase 8 — remaining 4,430 images)
│   ├── batch_001/
│   │   ├── images/
│   │   │   ├── train/
│   │   │   ├── val/
│   │   │   └── test/
│   │   ├── labels/
│   │   │   ├── train/
│   │   │   ├── val/
│   │   │   └── test/
│   │   ├── data.yaml
│   │   ├── batch_report.json
│   │   └── validation_report.json
│   ├── batch_002/
│   │   └── ...
│   └── ...
└── deployment_package/       (Final merged output)
    ├── models/
    │   └── best.onnx
    ├── configs/
    │   ├── classes.yaml
    │   ├── preprocessing.yaml
    │   ├── model_config.yaml
    │   └── inference.yaml
    ├── metadata/
    │   └── model_metadata.json
    ├── requirements.txt
    ├── README.md
    └── validation_report.json
```

---

## 9. Risk Management

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Annotator fatigue | High | High | Cap at 20 hr/week, rotate tasks |
| HF rate limiting | High | Medium | Download metadata in small batches |
| Disk space full | Low | High | Download selectively per batch, delete processed images |
| Annotation quality drift | Medium | High | Regular quality checks, spot audits |
| Hardware failure | Low | High | Regular backups of review_data.json |
| Metadata colour inaccurate | Medium | Medium | Human review step catches errors |
| Gate split approximation poor | High | High | Human reviewer refines post bboxes |

---

## 10. Acceptance Criteria Per Batch

| Criterion | Threshold |
|-----------|-----------|
| All batch images have label files | 100% |
| All annotations valid bboxes | 100% |
| All class IDs valid (0-5) | 100% |
| Split integrity preserved | 100% |
| Negative images have empty labels | 100% |
| Human review complete | 100% of annotations |

---

## 11. Stop Conditions

Stop batch processing immediately if:

- Annotation quality drops below acceptable threshold (>20% rejected)
- Reviewer availability ends
- Storage capacity exhausted (<5 GB free)
- Dataset download blocked
- Explicit user stop request

---

## 12. Final Deliverables (After All Batches)

| Deliverable | Format | Location |
|-------------|--------|----------|
| All annotated images | PNG | `outputs/annotated_pilot/images/` + batches |
| All YOLO label files | .txt | `outputs/pilot_yolo_export/labels/{split}/` |
| Dataset config | .yaml | `outputs/pilot_yolo_export/data.yaml` |
| Review data | .json | `outputs/reports/pilot_annotations/review_data.json` |
| Final statistics | .md | `docs/phase8/final_report.md` |

---

## 13. Approval Checkpoint

**Required before starting batch processing:**

1. Pilot review complete and approved
2. Workload estimate validated against pilot timing
3. Storage capacity confirmed (~20 GB available)
4. Annotator availability confirmed
5. Explicit user approval to begin full dataset processing

**STOP:** Awaiting explicit approval before processing remaining 4,430 images.
