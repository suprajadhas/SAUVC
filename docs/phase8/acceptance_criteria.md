# SAUVC 2027 — Phase 8 Acceptance Criteria

**Date:** 2026-12-15  
**Dataset:** jack-www/sauvc-v1  
**Status:** Design only — awaiting approval

---

## 1. Purpose

This document defines the acceptance criteria that must be met before proceeding to full dataset annotation (4,430 remaining images). These criteria ensure the pilot workflow is validated and scalable before committing to the full dataset.

---

## 2. Prerequisites (Must Be Met Before Starting Phase 8)

| # | Criterion | Threshold | Verification Method |
|---|-----------|-----------|---------------------|
| P1 | Pilot review complete | 100% of 70 images reviewed | Check review_data.json |
| P2 | All pilot annotations classified | 100% of 353 annotations have status (approved/rejected/uncertain) | Check review_data.json |
| P3 | No invalid bboxes in pilot | 0 invalid bounding boxes | Run technical_validation.py |
| P4 | No invalid class IDs | 0 invalid class IDs | Run technical_validation.py |
| P5 | No split/layout leakage | 0 layouts appear in multiple splits | Run technical_validation.py |
| P6 | Six-class schema unchanged | All class IDs in range 0-5 | Inspect annotations |
| P7 | Original annotations unchanged | No modifications to original dataset files | Verify file hashes |
| P8 | Human approver confirmed | Explicit approval recorded | Documented approval |

---

## 3. Phase 8 Acceptance Criteria (Per Batch)

### 3.1 Batch Completion Criteria

| # | Criterion | Threshold | Verification Method |
|---|-----------|-----------|---------------------|
| B1 | All batch images annotated | 100% of batch images have label files | Count label files |
| B2 | All annotations valid | 100% of annotations pass technical validation | Run technical_validation.py |
| B3 | Split integrity maintained | 0 layouts appear in multiple splits | Check split assignments |
| B4 | Human review complete | 100% of annotations reviewed | Check review_data.json |
| B5 | No data leakage | 0 images appear in multiple splits | Cross-check splits |

### 3.2 Per-Batch Quality Metrics

| Metric | Threshold | Alert if Exceeded |
|--------|-----------|-----------------|
| Invalid bboxes | 0% | Any invalid bbox |
| Invalid class IDs | 0% | Any invalid class ID |
| Duplicate bboxes | <1% | >1% of annotations |
| Rejected annotations | <20% | >20% of batch annotations |
| Uncertain annotations | <50% | >50% of batch annotations |

---

## 4. Full Dataset Completion Criteria

| # | Criterion | Threshold | Verification Method |
|---|-----------|-----------|---------------------|
| F1 | All 4,500 images annotated | 100% of images have label files | Count label files |
| F2 | Total annotation count | ~22,692 (±20%) | Count all annotations |
| F3 | Split distribution preserved | Train: ~2,700, Val: ~900, Test: ~900 | Count per split |
| F4 | Class distribution reasonable | Each class within ±30% of pilot rate | Compare class counts |
| F5 | No invalid annotations | 0 invalid bboxes, 0 invalid class IDs | Run technical_validation.py |
| F6 | No split leakage | 0 layouts in multiple splits | Check split assignments |
| F7 | All negative images empty | 100% of negative images have empty labels | Count empty labels |

---

## 5. Per-Class Acceptance Criteria

| Class | ID | Pilot Count | Estimated Full Dataset | Acceptable Range |
|-------|----|-------------|----------------------|------------------|
| red_ball | 0 | 44 | ~2,828 | 1,980 - 3,676 |
| blue_ball | 1 | 13 | ~835 | 585 - 1,086 |
| gate_left | 2 | 45 | ~2,892 | 2,024 - 3,760 |
| gate_right | 3 | 45 | ~2,892 | 2,024 - 3,760 |
| red_drum | 4 | 154 | ~9,900 | 6,930 - 12,870 |
| blue_drum | 5 | 52 | ~3,342 | 2,339 - 4,345 |
| **Total** | | **353** | **~22,692** | **15,884 - 29,500** |

---

## 6. Human Review Quality Criteria

| Criterion | Threshold | Verification Method |
|-----------|-----------|-----------------|
| Inter-annotator agreement | >80% | Compare independent reviews |
| False positive rate | <5% | Sample audit |
| False negative rate | <10% | Sample audit |
| Annotation time per image | <3 minutes | Track timing |

---

## 7. Data Quality Checks

### 6.1 Bounding Box Validity

| Check | Criterion |
|-------|-----------|
| x_min ≥ 0 | 100% of boxes |
| y_min ≥ 0 | 100% of boxes |
| x_max ≤ 1 | 100% of boxes |
| y_max ≤ 1 | 100% of boxes |
| width > 0 | 100% of boxes |
| height > 0 | 100% of boxes |

### 6.2 Class ID Validity

| Check | Criterion |
|-------|-----------|
| class_id ∈ {0,1,2,3,4,5} | 100% of annotations |
| class_name matches class_id | 100% of annotations |

### 6.3 Split Integrity

| Check | Criterion |
|-------|-----------|
| Each layout in exactly one split | 100% of layouts |
| No image in multiple splits | 100% of images |
| Train + Val + Test = 4,500 | 100% of images |

---

## 7. Sign-Off Requirements

| Role | Responsibility | Signature Required |
|------|---------------|-------------------|
| Lead annotator | Verify annotation quality | Yes |
| Technical lead | Verify pipeline operation | Yes |
| Project lead | Approve full dataset scaling | Yes |

---

## 8. Stop Conditions

Stop full dataset processing immediately if:

- Annotation quality drops below acceptable threshold (>20% rejected annotations)
- Reviewer availability ends
- Storage capacity exhausted (<5 GB free)
- Dataset download blocked
- Explicit user stop request
- Any acceptance criterion not met

---

## 9. Sign-Off Form

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Lead annotator | | | |
| Technical lead | | | |
| Project lead | | | |

---

## 10. Related Documents

- `docs/phase8/pilot_audit.md` — Pilot audit results
- `docs/phase8/complete_metadata_audit.md` — Metadata inspection results
- `docs/phase8/annotation_scaling_strategy.md` — Scaling strategy
- `docs/phase8/human_review_plan.md` — Review workflow
- `docs/phase8/storage_and_workload_estimate.md` — Storage and time estimates
- `docs/phase8/phase8_execution_plan.md` — Execution plan

---

**STOP:** Awaiting explicit approval before processing remaining 4,430 images.
