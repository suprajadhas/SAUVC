# SAUVC 2027 — Final Report and Approval Checkpoint

**Project:** SAUVC_AUTONOMOUS_SYSTEM  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Report date:** 2026-12-14  
**Status:** AWAITING APPROVAL — STOP before downloading, uploading, or annotating

---

## 1. Verified Counts (From Actual Data Inspection)

### Dataset Overview (Verified from metadata.jsonl, 4,500 records)

| Item | Count | Basis |
|------|-------|-------|
| Total RGB images | 4,500 | metadata.jsonl |
| Total native annotations | 19,647 | metadata.jsonl |
| Negative images | 900 | metadata.jsonl |
| Layouts | 50 | metadata.jsonl |
| Train/val/test splits | 2,700 / 900 / 900 | metadata.jsonl |
| Image dimensions | 1920×1200 / 1280×800 | metadata.jsonl |
| Dataset size | 38 GB | README.md |

### Native Categories (Verified Counts)

| Category | Count | Colour info source |
|----------|-------|-------------------|
| gate | 2,736 | None (single object) |
| drum | 10,278 | None in metadata.jsonl; Yes in per-image JSON |
| flare | 3,069 | Yes (object_id embedded) |
| golf_ball | 2,997 | None |
| marker | 387 | None |
| pinger | 180 | None |

### Colour Metadata Evidence (Sampled: 3 per-image JSON files)

| Finding | Count | Basis |
|---------|-------|-------|
| Drum annotations with colour metadata | 12 | 3 sampled metadata JSON files |
| Gate annotations with colour | 0 | No colour in any sample |
| Golf ball annotations with colour | 0 | No colour in any sample |
| Total annotations derivable from colour | 12 | Out of 19,647 |

---

## 2. Six-Class Mapping Status (Fixed Schema, No Changes)

| ID | Class | Native support | Reusable without annotation? | Additional annotation required? |
|----|-------|---------------|------------------------------|-------------------------------|
| 0 | red_ball | No (golf_ball only) | No | Yes — visual colour verification |
| 1 | blue_ball | No (golf_ball only) | No | Yes — visual colour verification |
| 2 | gate_left | No (gate only) | No | Yes — component-level annotation |
| 3 | gate_right | No (gate only) | No | Yes — component-level annotation |
| 4 | red_drum | Partially | Partially (12 drums sampled) | Yes — ~10,266 visual verification |
| 5 | blue_drum | Partially | Partially (12 drums sampled) | Yes — ~10,266 visual verification |

**Directly reusable target annotations:** 0 out of 19,647  
**No automatic mapping performed** (per master prompt restriction)

---

## 3. Annotation Workload Estimates

| Task | Annotations | Est. hours |
|------|-------------|------------|
| Golf ball colour verification (red_ball/blue_ball) | 2,997 | ~25 hours |
| Drum colour verification (red_drum/blue_drum) | ~10,266 | ~85 hours |
| Gate component annotation (gate_left/gate_right) | 5,472 | ~113 hours |
| Gate top bar investigation (auxiliary) | 2,736 | ~11 hours |
| Manual review (uncertain/occluded) | ~800 | ~13 hours |
| **Grand total** | **~22,271** | **~247 hours** |

**Per-annotator at 40 hr/week:** ~6.2 weeks  
**Per-annotator at 20 hr/week:** ~12.4 weeks

---

## 4. Roboflow Integration Assessment

| Item | Finding |
|------|---------|
| Roboflow Python SDK | NOT installed |
| Roboflow CLI | NOT available |
| Roboflow MCP | NOT configured |
| Recommended MCP endpoint | https://mcp.roboflow.com/mcp (not verified) |
| API key | NOT available, NOT requested |
| Account access | NOT verified |
| Images uploaded | NOT uploaded |
| Project created | NOT created |
| Browser interaction | NOT available (CLI-only) |

**Recommended method:** Local annotation first (dataset_tools), then upload to Roboflow only after account authentication and explicit approval.

**No costs or paid subscription** expected if using free tier and local storage only.

---

## 5. Storage and Upload Requirements

| Item | Requirement | Status |
|------|-------------|--------|
| Full dataset download | 38 GB | NOT downloaded, requires permission |
| Free disk space (C:) | ~97.6 GB available | Sufficient |
| Selective image download | TBD (per-annotation) | Not started |
| Local annotation storage | ~5-10 GB estimate | Sufficient |
| Roboflow upload | Not yet, requires approval | Not started |

---

## 6. Answers to Report Questions

### 1. How many existing annotations can be reliably reused?
**0** — No annotations can be directly mapped to a target class without additional verification or annotation. The dataset has no native red_ball/blue_ball/gate_left/gate_right/red_drum/blue_drum categories.

### 2. How many require colour verification?
- **Golf balls:** 2,997 (all require visual colour verification)
- **Drums:** ~10,266 (estimate; only 12 have colour metadata in 3 sampled files)
- **Total:** ~13,263 annotations require colour verification

### 3. How many gate objects require component-level annotation?
**2,736** — All gate objects require separate left_post and right_post bounding boxes. No gate object can be directly mapped to gate_left or gate_right.

### 4. How many images require manual review?
**Estimate: ~800 images** — Uncertain colours and occluded objects requiring human review. This is an estimate based on ~4% of total annotations.

### 5. Whether Roboflow can import and preserve existing annotations?
**Technically feasible but not available in this environment.** Roboflow SDK/CLI/MCP not installed, no API key, no account access. Import would require: account authentication, SDK installation, selective image download, annotation conversion, and upload — all pending approval.

### 6. Recommended integration method?
**Local-first annotation:** Annotate locally using dataset_tools, export to YOLO format, then upload to Roboflow only after account authentication and explicit approval.

### 7. Estimated annotation workload?
**~247 hours total** (~6.2 weeks at 40 hr/week, ~12.4 weeks at 20 hr/week) across ~22,271 annotation items.

### 8. Storage and upload requirements?
**Storage:** 38 GB full dataset (not downloaded), ~97.6 GB free disk available. **Upload:** Not yet performed, requires explicit approval.

### 9. Any costs or account limitations?
**No costs expected** if using Roboflow free tier and local storage. **No paid subscription** to be created. **No public project** to be created. Account access not yet verified.

---

## 7. Verified vs Estimated (Clear Separation)

### Verified (from actual data inspection)
- 4,500 images, 19,647 annotations, 900 negatives
- 50 layouts, splits 2,700/900/900
- Native categories and counts
- 12 drum annotations with colour metadata (3 sampled files)
- 0 directly reusable target annotations
- Roboflow SDK/CLI/MCP not available

### Estimated (requires confirmation)
- ~10,266 drums needing colour verification (based on small sample)
- ~800 images requiring manual review (~4% estimate)
- ~247 hours total annotation workload
- ~5-10 GB local annotation storage

---

## 8. Strict Restrictions Confirmed

| Restriction | Status |
|-------------|--------|
| Do not download 38 GB dataset | NOT downloaded |
| Do not upload images to Roboflow | NOT uploaded |
| Do not create Roboflow project | NOT created |
| Do not modify original annotations | NOT modified |
| Do not create public Roboflow project | NOT created |
| Do not create paid subscription | NOT created |
| Do not fabricate labels | NOT fabricated |
| Do not start model training | NOT started |
| Do not change six-class schema | NOT changed |
| Do not proceed without approval | STOPPED |

---

## 9. Approval Checkpoint

**The following actions require explicit approval before proceeding:**

1. Downloading selective images from Hugging Face (not full 38 GB)
2. Obtaining and using a Roboflow account/API key
3. Installing `pip install roboflow`
4. Creating a Roboflow project (private only)
5. Uploading images or annotations to Roboflow
6. Starting annotation work (local or Roboflow)
7. Exporting dataset in YOLO format
8. Starting model training (Phase 8)

**STOP.** Awaiting explicit approval for any of the above actions.

---

## 10. Documentation Files Created

| File | Path |
|------|------|
| Dataset class mapping | docs/dataset_class_mapping.md |
| Annotation strategy | docs/annotation_strategy.md |
| Annotation workload estimate | docs/annotation_workload_estimate.md |
| Roboflow integration assessment | docs/roboflow_integration_assessment.md |
| Roboflow project setup | docs/roboflow_project_setup.md |
| Roboflow annotation workflow | docs/roboflow_annotation_workflow.md |
| Roboflow export validation | docs/roboflow_export_validation.md |
