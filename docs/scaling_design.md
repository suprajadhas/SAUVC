# SAUVC 2027 - Full Dataset Scaling Design (Phase 6)

**Document Date:** 2026-12-15  
**Dataset:** jack-www/sauvc-v1 (4,500 total images, 70 pilot images completed)  
**Remaining Images:** 4,430 (4,500 - 70 pilot)  
**Status:** Design only - NOT implemented. Do not process remaining images without explicit approval.

---

## 1. Scaling Architecture

The pilot workflow is designed to scale batch-by-batch. The same validated workflow will process remaining images in batches of ~100-200 images.

```
Full Dataset (4,500 images)
├── Pilot Batch (70 images) - COMPLETED
│   ├── Auto-annotation (metadata + CV)
│   ├── Technical validation
│   ├── Human review (browser tool)
│   └── YOLO export
├── Batch 2 (images 71-200)
├── Batch 3 (images 201-400)
├── ...
└── Batch N (remaining images)
```

---

## 2. Batch Processing Pipeline

Each batch follows the same 5-step pipeline:

### Step 1: Batch Selection
- Select images by layout_id to preserve layout-based splits
- Ensure no layout appears in multiple splits (no data leakage)
- Select from remaining unprocessed images only

### Step 2: Automatic Annotation
Run `dataset_tools/auto_annotate_pilot.py` with the batch selection file:
- Drum annotations: metadata colour mapping (red_drum/blue_drum)
- Golf ball annotations: metadata bbox + HSV colour classification
- Gate annotations: full gate bbox split into left/right posts
- Non-target classes (flare, marker, pinger): preserved, not mapped
- Negative images: no annotations

### Step 3: Technical Validation
Run `dataset_tools/technical_validation.py`:
- Invalid bbox check (0 tolerance)
- Invalid class ID check (0 tolerance)
- Duplicate bbox check
- Dimension mismatch check
- Split/layout leakage check (0 tolerance)

### Step 4: Human Review
Run the browser-based review tool:
- Approve/reject/uncertain decisions per annotation
- Manual class correction
- Manual bbox coordinate correction
- localStorage persistence for progress

### Step 5: YOLO Export
Export reviewed annotations in YOLO format:
- One .txt file per image
- Class IDs 0-5 (six-class schema)
- Organized by split (train/val/test)
- dataset.yaml included

---

## 3. Layout-Based Split Preservation

The original dataset splits must be preserved exactly:

| Split | Layouts | Images (total) | Pilot Images | Remaining |
|-------|---------|---------------|--------------|-----------|
| Train | layout_000, 001, 002, 005, 006, 007, 010, 011, 012, 015, 016, 017, 020, 021, 022, 025, 026, 027, 030, 031, 032, 035, 036, 037, 040, 041, 042, 045, 046, 047 | ~2,700 | 26 | ~2,674 |
| Val | layout_003, 008, 013, 018, 023, 028, 033, 038, 043, 048 | ~900 | 18 | ~882 |
| Test | layout_004, 009, 014, 019, 024, 029, 034, 039, 044, 049 | ~900 | 26 | ~874 |

**Constraint:** Every view/state/variant of a layout must stay in the same split. No random splitting of individual images.

---

## 4. Batch Size and Schedule

| Parameter | Value |
|-----------|-------|
| Batch size | 100-200 images |
| Estimated annotations per batch | ~500-1,000 |
| Estimated review time per batch | ~3-6 hours |
| Estimated total batches | ~22-45 |
| Estimated total review time | ~248 hours |
| Estimated duration (40 hr/week) | ~6.2 weeks |

---

## 5. Storage Requirements

| Item | Estimated Size |
|------|----------------|
| Full dataset images (4,500 PNG) | ~8-9 GB |
| YOLO label files (4,500 txt) | ~5-10 MB |
| Review data (localStorage/JSON) | ~1-2 MB |
| Export ZIP files (per batch) | ~50-100 MB total |

**Note:** The full 38 GB dataset must NOT be downloaded without explicit permission. Images should be downloaded selectively per batch.

---

## 6. Reusable Components

The following components from the pilot can be reused without modification:

| Component | File | Reusable? |
|-----------|------|-----------|
| Automatic annotation generator | `dataset_tools/auto_annotate_pilot.py` | Yes (parameterize selection file) |
| Technical validation | `dataset_tools/technical_validation.py` | Yes (parameterize selection file) |
| Review tool HTML | `perception/annotation_review_tool/review_tool.html` | Yes (load different manifest) |
| Review tool server | `perception/annotation_review_tool/serve.py` | Yes |
| Manifest generator | `perception/annotation_review_tool/generate_manifest.py` | Yes (parameterize selection file) |
| Six-class schema | `configs/classes.yaml` | Yes (never change) |
| Tests | `tests/test_pilot_annotation_tool.py` | Yes (extend for full dataset) |

---

## 7. Modifications Needed for Full Dataset

| Change | Description |
|--------|-------------|
| Parameterize selection file | All tools should accept a selection JSON file as argument |
| Batch metadata download | Download metadata JSON for batch layouts only (not full 38 GB) |
| Batch image download | Download images for batch only |
| Progress tracking | Track completed batches across sessions |
| Batch export | Export each batch separately, then merge |
| Larger manifest handling | Manifest may need pagination for 4,500 images |

---

## 8. Quality Gates (Must Pass Before Scaling)

| Gate | Criterion |
|------|-----------|
| Pilot review complete | All 70 pilot images reviewed and approved/rejected |
| Technical validation | 0 invalid bboxes, 0 invalid class IDs, 0 split leakage |
| Human approval | Explicit user approval to scale |
| Workload estimate validated | Pilot timing matches estimated ~2 min/image |

---

## 9. Risks and Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Metadata colour inaccurate for some drums | Medium | Medium | Human review step catches errors |
| Gate post split approximation poor | High | High | Human reviewer refines post bboxes |
| Golf ball colour ambiguous underwater | Medium | Medium | Mark uncertain, human review decides |
| HF rate limiting blocks metadata download | High | Low | Download metadata in small batches |
| Full dataset download exceeds disk space | Low | Medium | Download selectively per batch |
| Annotator fatigue reduces quality | Medium | Medium | Cap at 20 hr/week, take breaks |

---

## 10. Do Not Process Without Approval

The following actions require explicit user approval:

1. Downloading any additional images from the dataset
2. Processing any images beyond the 70 pilot images
3. Connecting to or uploading to Roboflow
4. Starting YOLO model training
5. Changing the six-class schema
6. Overwriting original annotations

**Current Status:** PILOT COMPLETE. Awaiting explicit approval to proceed to full dataset scaling.
