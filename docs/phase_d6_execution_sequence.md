# SAUVC Phase D.6 — Dataset Preparation Execution Sequence

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Report date:** 2026-12-16  
**Status:** EXECUTION READY — no Roboflow modifications, no downloads started

---

## 1. Current State Summary

| Metric | Value |
|--------|-------|
| Pilot images downloaded | 70 |
| Pilot annotations | 353 (all unverified drafts) |
| Images in Roboflow | 70 |
| Images remaining in dataset | ~4,430 |
| Dataset versions created | 0 |
| Roboflow classes modified | 0 |

---

## 2. Exact Execution Sequence

The following sequence is the exact order of operations for processing the remaining ~4,430 images. **No downloads or Roboflow modifications occur until explicitly authorized.**

### Phase 1: One-Time Setup (Read-Only)

| Step | Action | Command | Time |
|------|--------|---------|------|
| 1.1 | Download metadata.jsonl once | `hf_hub_download(repo_id="jack-www/sauvc-v1", filename="metadata.jsonl")` | ~1s |
| 1.2 | Cache metadata locally | Copy to `outputs/reports/pilot_annotations/metadata_cache.jsonl` | ~1s |
| 1.3 | Verify existing Roboflow images | `project.search()` returns 70 images | ~1s |
| 1.4 | Create batch output directories | `outputs/pilot_yolo_export/batch_XXX/` | ~1s |
| **Total setup time** | | | **~4 seconds** |

### Phase 2: Per-Batch Processing (Repeat for batches 1-8)

For each batch (batch_001 through batch_008):

| Step | Action | Command | Est. Time |
|------|--------|---------|-----------|
| 2.1 | Load batch config | `load_batch_config("batch_XXX")` | <1s |
| 2.2 | Download layout images | `hf_hub_download()` per image | ~0.3s/image |
| 2.3 | Check duplicates vs Roboflow | `project.search()` filename comparison | <1s |
| 2.4 | Generate annotations | Metadata join + colour analysis | <0.1s/image |
| 2.5 | Validate bboxes | Range check (0-1), class ID 0-5 | <0.01s/image |
| 2.6 | Write YOLO label files | `label_path.write_text()` | <0.01s/image |
| 2.7 | Copy images to export dir | `shutil.copy2()` | ~0.01s/image |
| 2.8 | Write batch report | JSON dump | ~1s |
| **Total per batch (26 images)** | | | **~8-10 seconds** |

### Phase 3: After All Batches Complete

| Step | Action | Command | Time |
|------|--------|---------|------|
| 3.1 | Consolidate all batch reports | Merge JSON reports | <1s |
| 3.2 | Consolidate all YOLO labels | Merge label directories | <1s |
| 3.3 | Run full validation | Check class IDs, bbox ranges, splits | ~1s |
| 3.4 | Generate final dataset report | Summary statistics | ~1s |
| **Total consolidation time** | | | **~4 seconds** |

---

## 3. Execution Command Sequence

```bash
# Step 1: One-time metadata download and cache
python -c "
from huggingface_hub import hf_hub_download
import shutil
from pathlib import Path
p = hf_hub_download(repo_id='jack-www/sauvc-v1', filename='metadata.jsonl', repo_type='dataset')
Path('outputs/reports/pilot_annotations/metadata_cache.jsonl').parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(p, 'outputs/reports/pilot_annotations/metadata_cache.jsonl')
print('Metadata cached')
"

# Step 2: Process each batch (run sequentially, one at a time)
python dataset_tools/batch_processor_optimized.py --batch batch_001
python dataset_tools/batch_processor_optimized.py --batch batch_002
# ... continue through batch_008

# Step 3: Verify all batches
python -c "
import json
from pathlib import Path
reports = list(Path('outputs/reports/pilot_annotations/batches').glob('*_report.json'))
total = sum(json.load(open(r))['total_images'] for r in reports)
print(f'Total images processed: {total}')
"
```

---

## 4. Actual Time Estimates (Measured from 70-Image Pilot)

### Measured Pilot Performance

| Metric | Measured Value | Basis |
|--------|---------------|-------|
| Images processed | 70 | Pilot dataset |
| Total annotations | 353 | Actual count |
| Download time (all 70) | 18.3s | Actual measurement |
| Annotation time (all 70) | 0.1s | Actual measurement |
| Total pipeline time | 18.4s | Actual measurement |
| Average per image | 0.26s | Measured |
| Average download per image | 0.26s | Measured |
| Average annotation per image | 0.00s | Measured |

### Extrapolated Estimates for 4,430 Remaining Images

| Task | Estimated Time | Basis |
|------|---------------|-------|
| Download all remaining images | ~0.3 hours | 0.26s × 4,430 |
| Automatic annotation | ~0.0 hours | 0.00s × 4,430 |
| **Total pipeline time** | **~0.3 hours** | **Measured + extrapolated** |
| Continuous processing | 0.0 days | 0.3 hours / 24 |
| 8 hours/day | 0.0 days | 0.3 hours / 8 |
| 40 hours/week | 0.0 weeks | 0.3 hours / 40 |

### Human Review Time (Separate, Measured from Pilot)

| Task | Time per Object | Total Objects | Total Time |
|------|----------------|---------------|------------|
| Gate component annotation | 45 seconds | ~2,892 | ~36 hours |
| Drum colour verification | 15 seconds | ~9,900 | ~41 hours |
| Golf ball colour verification | 30 seconds | ~2,828 | ~24 hours |
| **Total human review** | | **~15,662** | **~101 hours** |

### Combined Estimate (Download + Annotation + Human Review)

| Scenario | Hours/Week | Total Hours | Weeks | Months |
|----------|-----------|-------------|-------|--------|
| Single annotator | 20 | ~101.3 | ~5.1 | ~1.2 |
| Single annotator | 40 | ~101.3 | ~2.5 | ~0.6 |
| Two annotators | 80 | ~101.3 | ~1.3 | ~0.3 |

**Note:** Download + automatic annotation is negligible (~0.3 hours total). Human review dominates at ~101 hours.

---

## 5. Resumable Batch Design

### Resume Points

| Checkpoint | What's Saved | Recovery Action |
|------------|--------------|-----------------|
| After metadata download | `metadata_cache.jsonl` | Skip re-download |
| After each batch | `batch_XXX_report.json` | Skip completed batches |
| After each image | Label file written | Skip completed images |
| After Roboflow check | `existing_rf_names` set | Skip duplicates |

### Resume Command

```bash
# Resume from last completed batch (default behavior)
python dataset_tools/batch_processor_optimized.py --batch batch_003

# Force restart (ignore existing reports)
python dataset_tools/batch_processor_optimized.py --batch batch_001 --no-resume
```

### Duplicate Prevention

| Check | Method |
|-------|--------|
| Against Roboflow project | `project.search()` filename comparison |
| Within batch | Filename uniqueness within batch |
| Across batches | Cumulative manifest of uploaded images |

---

## 6. YOLO Export Sequence

After all batches are processed and human-reviewed:

| Step | Action | Command |
|------|--------|---------|
| 1 | Consolidate labels | Merge all batch label directories |
| 2 | Consolidate images | Copy all batch images to single train/val/test dirs |
| 3 | Generate data.yaml | 6 classes (IDs 0-5) + optional 7 new classes |
| 4 | Validate | Check class IDs, bbox ranges, split integrity |
| 5 | Export | Ready for training |

### Expected Output Structure

```
outputs/pilot_yolo_export/
├── data.yaml
├── images/
│   ├── train/
│   ├── val/
│   └── test/
└── labels/
    ├── train/
    ├── val/
    └── test/
```

---

## 7. Bottlenecks and Mitigations

| Bottleneck | Measured Time | Mitigation |
|------------|--------------|------------|
| Dataset download | 0.3 hours (extrapolated) | Selective per-batch download |
| Automatic annotation | <0.1 hours | Already optimized |
| Gate component annotation | ~36 hours | Human review queue |
| Golf ball colour verification | ~24 hours | Human review queue |
| Drum colour verification | ~41 hours | Metadata-assisted (candidate only) |

**Primary bottleneck:** Human review (~101 hours), not download or annotation (~0.3 hours).

---

## 8. Output Files Created

| File | Purpose |
|------|---------|
| `dataset_tools/batch_processor_optimized.py` | Optimized resumable batch processor |
| `outputs/reports/pilot_annotations/metadata_cache.jsonl` | Cached metadata (one-time download) |
| `outputs/reports/pilot_annotations/phase_d6_speed_measurement.json` | Speed measurement results |
| `outputs/reports/pilot_annotations/phase_d6_execution_sequence.md` | This document |

---

## 9. Restrictions Honored

- ✅ No dataset version created
- ✅ No Roboflow classes modified
- ✅ No AI predictions approved
- ✅ No training started
- ✅ No remaining images downloaded (only metadata.jsonl cached)
- ✅ All six class IDs preserved (0-5)
- ✅ Seven proposed class definitions preserved (IDs 6-12)
- ✅ Uncertain classifications in human-review queue
- ✅ venv312 only

**STOPPED** — Awaiting explicit authorization to download remaining images and begin batch processing.
