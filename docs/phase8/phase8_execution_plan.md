# SAUVC 2027 — Phase 8 Execution Plan (Phase 8)

**Date:** 2026-12-15  
**Dataset:** jack-www/sauvc-v1 (4,500 total images, 70 pilot completed)  
**Status:** Design only — NOT implemented

---

## 1. Execution Overview

Phase 8 scales the validated pilot workflow from 70 images to the remaining 4,430 images in the dataset. Execution follows a batch-wise approach with strict quality gates at each stage.

### Overall Timeline (Estimated)

| Phase | Duration | Dependencies |
|-------|----------|--------------|
| Pilot review completion | ~2-4 weeks | Human availability |
| Full dataset scaling | ~2-4 months | Human availability, disk space |

---

## 2. Execution Phases

### Phase 8.1: Pilot Review Completion (Week 1-2)

**Objective:** Complete human review of all 70 pilot images.

**Tasks:**
1. Open review tool at `http://localhost:8080/perception/annotation_review_tool/review_tool.html`
2. Review all 70 pilot images
3. Approve/reject/correct annotations
4. Save progress to `outputs/reports/pilot_annotations/review_data.json`
5. Verify all 353 annotations are classified (approved/rejected/uncertain)

**Exit Criteria:**
- All 70 images reviewed
- All 353 annotations classified
- Review data saved to disk

**Blocker:** Requires human annotator availability.

---

### Phase 8.2: Batch 1 - Layouts 001, 002, 005 (Week 3-4)

**Objective:** Process ~100 images from training split.

**Tasks:**
1. Select images from layouts 001, 002, 005
2. Download images (~200 MB)
3. Download metadata JSON for these layouts
4. Run automatic annotation
5. Run technical validation
6. Human review
7. Export YOLO labels

**Exit Criteria:**
- All images in batch annotated and validated
- All annotations human-reviewed
- YOLO labels exported

---

### Phase 8.3: Batch 2-20: Remaining Layouts (Week 5-16)

**Objective:** Process remaining ~4,330 images in batches of ~100-200.

**Tasks (per batch):**
1. Select next batch of layouts
2. Download images (~200-400 MB per batch)
3. Download metadata JSON for batch layouts
4. Run automatic annotation
5. Run technical validation
6. Human review
7. Export YOLO labels
8. Update progress tracking

**Exit Criteria:**
- All remaining 4,430 images processed
- All annotations human-reviewed
- All YOLO labels exported

---

### Phase 8.3: Full Dataset Consolidation (Week 17-18)

**Objective:** Merge all batch exports into single dataset.

**Tasks:**
1. Merge all YOLO label files
2. Verify total annotation count (~22,692)
3. Verify split consistency (train/val/test)
4. Generate final dataset statistics
5. Create final data.yaml

**Exit Criteria:**
- All 4,500 images annotated
- All 4,500 label files created
- Total annotations match expected (~22,692)
- Split integrity verified

---

## 3. Batch Schedule (Example)

| Batch | Layouts | Images | Split | Estimated Time |
|-------|---------|--------|-------|----------------|
| Pilot | 000, 003, 004, 010, 013, 014 | 70 | Mixed | Complete |
| 1 | 001, 002, 005 | ~100 | Train | ~1 week |
| 2 | 006, 007, 011 | ~100 | Train | ~1 week |
| 3 | 012, 015, 016 | ~100 | Train | ~1 week |
| ... | ... | ... | ... | ... |
| N | Remaining | ~4,430 total | Mixed | ~10-15 weeks |

---

## 4. Resource Requirements

### 4.1 Personnel

| Role | Responsibility | Time Commitment |
|------|---------------|-----------------|
| Lead annotator | Gate posts, golf balls, drums | 20-40 hr/week |
| Secondary annotator | Drum colours, gate posts | 20 hr/week (optional) |
| Technical lead | Pipeline operation, validation | 5-10 hr/week |

### 4.2 Compute Resources

| Resource | Requirement | Notes |
|----------|-------------|-------|
| Disk space | ~20 GB | Images + labels + reports |
| RAM | 8 GB | Image processing |
| CPU | 4 cores | Annotation pipeline |
| Network | 10 Mbps+ | Dataset download |

### 4.3 Software

| Component | Purpose |
|-----------|---------|
| Python 3.12 | Pipeline execution |
| OpenCV | Image processing |
| Hugging Face Hub | Dataset download |
| Browser | Review tool |
| HTTP server | Review tool backend |

---

## 5. Risk Management

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Annotator fatigue | High | High | Cap at 20 hr/week, rotate tasks |
| HF rate limiting | High | Medium | Download metadata in small batches |
| Disk space full | Low | High | Download selectively per batch |
| Annotation quality drift | Medium | High | Regular quality checks |
| Hardware failure | Low | High | Regular backups of review data |

---

## 6. Progress Tracking

### Metrics to Track

| Metric | Target | Frequency |
|--------|--------|-----------|
| Images annotated | 4,500 | Daily |
| Annotations per image | ~5.0 | Weekly |
| Review time per image | ~2.1 min | Weekly |
| Annotations per hour | ~30 | Weekly |
| Split integrity | 100% | Weekly |
| Invalid annotations | 0 | Daily |

### Milestone Tracking

| Milestone | Target Date | Status |
|-----------|-------------|--------|
| Pilot review complete | Week 2 | Pending |
| Batch 1 complete | Week 4 | Pending |
| 50% images annotated | Week 8 | Pending |
| 100% images annotated | Week 16 | Pending |
| Full dataset exported | Week 18 | Pending |

---

## 7. Rollback Plan

If issues arise during scaling:

1. **Annotation quality issues:** Revert to last validated batch, retrain annotators
2. **Technical issues:** Fix pipeline, re-run affected batch
3. **Storage full:** Delete processed batch images, keep labels only
4. **HF rate limit exceeded:** Wait, download metadata in smaller batches

---

## 8. Acceptance Criteria (Must Be Met Before Full Processing)

| Criterion | Threshold | Status |
|-----------|-----------|--------|
| Pilot review complete | 100% of 70 images | Pending |
| All pilot annotations classified | 100% of 353 | Pending |
| Technical validation pass | 0 errors | Pending |
| Human approval to scale | Explicit approval | Pending |
| Workload estimate validated | Pilot timing matches | Pending |

---

## 9. Stop Conditions

Stop processing immediately if:

- Annotation quality drops below acceptable threshold
- Reviewer availability ends
- Storage capacity exhausted
- Dataset download blocked
- Explicit user stop request

---

## 10. Final Deliverables

| Deliverable | Format | Location |
|-------------|--------|----------|
| All annotated images | PNG | `outputs/annotated_pilot/images/` + batches |
| All YOLO label files | .txt | `outputs/pilot_yolo_export/labels/{split}/` |
| Dataset config | .yaml | `outputs/pilot_yolo_export/data.yaml` |
| Review data | .json | `outputs/reports/pilot_annotations/review_data.json` |
| Final statistics | .md | `docs/phase8/final_report.md` |

---

## 11. Approval Checkpoint

**Required before starting Phase 8 execution:**

1. Pilot review complete and approved
2. Workload estimate validated against pilot timing
3. Storage capacity confirmed (~20 GB available)
4. Annotator availability confirmed
5. Explicit user approval to begin full dataset processing

**STOP:** Awaiting explicit approval before processing remaining 4,430 images.
