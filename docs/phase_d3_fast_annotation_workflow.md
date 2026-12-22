# SAUVC Phase D.3 — Fast Annotation Workflow

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Roboflow Project:** `sauvc-workspace/sauvc-2027-six-class` (Private, Object Detection)  
**Report date:** 2026-12-16  
**Status:** DOCUMENTATION ONLY — no Roboflow modifications, no annotation changes

---

## 1. Workflow Overview

The annotation workflow has **two phases**:

| Phase | Scope | Interface | Status |
|-------|-------|-----------|--------|
| Phase 1 | 70 pilot images (353 AI proposals) | Roboflow Annotate | Ready for review |
| Phase 2 | Remaining ~4,430 images (selective download) | Roboflow Annotate | Pending Phase 1 completion |

**Core principle:** All AI predictions remain unverified drafts until human review. No annotation is approved as ground truth without human visual confirmation.

---

## 2. Phase 1 — Pilot Image Review (70 Images)

### 2.1 Entry Criteria
- All 70 images already uploaded to Roboflow project `sauvc-workspace/sauvc-2027-six-class`
- All 353 annotations uploaded as `is_prediction=True` (drafts)
- Six class names match local `configs/classes.yaml`: red_ball, blue_ball, gate_left, gate_right, red_drum, blue_drum

### 2.2 Review Steps

| Step | Action | Tool | Decision Criteria |
|------|--------|------|-------------------|
| 1 | Open Roboflow Annotate for project | Web UI | All 70 images visible |
| 2 | Filter to "Unreviewed" or "Draft" annotations | UI filter | 353 draft annotations |
| 3 | Open each image sequentially | Image viewer | Image loads correctly |
| 4 | Review each annotation box | Box overlay | Class matches object? Box tight? |
| 5 | Verify gate posts by stripe pattern | Visual inspection | Left=red+black, Right=green+black |
| 6 | Verify ball colour visually | Visual inspection | Red vs blue clearly distinguishable |
| 7 | Verify drum colour visually | Visual inspection | Matches metadata candidate |
| 8 | Approve / Reject / Correct each annotation | UI buttons | Decision recorded |
| 9 | Mark uncertain cases | "Uncertain" tag | Colour/identity ambiguous |
| 10 | Confirm negative images | Empty image | No objects present |

### 2.3 Annotation Actions

| Action | UI Button | Effect |
|--------|-----------|--------|
| Approve | Approve | Annotation becomes ground truth |
| Reject | Reject | Annotation removed |
| Correct box | Edit + drag | Bbox coordinates updated |
| Correct class | Edit + class dropdown | Class ID changed |
| Mark uncertain | Tag: "uncertain" | Kept as draft, flagged for review |

### 2.4 Progress Tracking

| Metric | Target |
|--------|--------|
| Images reviewed | 70/70 |
| Annotations reviewed | 353/353 |
| Approved | TBD (after review) |
| Rejected | TBD (after review) |
| Corrected | TBD (after review) |
| Uncertain | TBD (after review) |

### 2.5 Exit Criteria
- All 70 images reviewed
- All 353 annotations have a decision (approve/reject/correct/uncertain)
- No annotation remains in "pending" state without a decision
- All gate posts verified by stripe pattern (not screen position)
- All balls verified by colour (not HSV approximation)
- All drums verified by colour (not metadata alone)

---

## 3. Phase 2 — Remaining Dataset Annotation (~4,430 Images)

### 3.1 Selective Download Strategy

**Do not download the full 38 GB dataset.** Instead:

| Batch | Source | Images | Priority | Rationale |
|-------|--------|--------|----------|-----------|
| 1 | Drum colour verification images | ~500 | High | Metadata colour needs visual confirmation |
| 2 | Gate component images | ~500 | High | Gate left/right split needs stripe verification |
| 3 | Ball colour images | ~300 | High | Ball colour needs visual verification |
| 4 | Flare images (orange, red, yellow, blue) | ~1,000 | High | New classes 6–9 need examples |
| 5 | Golf ball images | ~300 | High | New class 10 needs examples |
| 6 | Surfacing square images | ~500 | High | New class 11 not in dataset |
| 7 | Qualification gate images | ~500 | High | New class 12 not in dataset |
| 8 | Negative/empty images | ~830 | Medium | Balance dataset |
| **Total** | | **~4,430** | | |

### 3.2 Batch Annotation Workflow

```
For each batch:
  1. Download batch images from Hugging Face (selective, not full 38 GB)
  2. Verify image count matches manifest
  3. Upload images to Roboflow project (no annotations yet)
  4. Generate AI proposals using current model (if available)
  5. OR upload metadata-assisted proposals (drums only, colour from metadata)
  6. Open in Roboflow Annotate
  7. Human review all annotations in batch
  8. Approve/reject/correct each annotation
  9. Export reviewed labels as YOLO format
  10. Validate export against local data.yaml
  11. Archive batch report
  12. Proceed to next batch
```

### 3.3 Metadata-Assisted Proposals (Drums Only)

| Condition | Action |
|-----------|--------|
| Drum object detected in image | Use metadata `world_instances[].color` as candidate class |
| Metadata colour available | Propose red_drum or blue_drum accordingly |
| Metadata colour unavailable | Mark as uncertain, require visual review |
| Metadata colour conflicts with visual | Human reviewer decides; visual takes precedence |
| Ball or gate object | **Never** use metadata for colour/class. Always visual review. |

### 3.4 Empty Background / Negative Images

| Handling | Action |
|----------|--------|
| Image with no target objects | Upload as negative image (no annotations) |
| Image with only non-target objects (flare, marker, pinger) | Upload as negative or annotate non-target classes if added to schema |
| Image with uncertain objects | Upload with uncertain tag; human review required |

### 3.5 Batch Progress Reports

| Report Item | Content |
|-------------|---------|
| Batch ID | Unique identifier |
| Images in batch | Count |
| Images uploaded | Count |
| Annotations proposed | Count |
| Annotations reviewed | Count |
| Approved / Rejected / Corrected | Counts |
| Uncertain cases | Count + list |
| Failed uploads | Count + filenames + errors |
| Duplicate detections | Count + filenames |
| Next batch recommended | Yes/No |

### 3.6 Resume After Interruption

| Scenario | Recovery Action |
|----------|-----------------|
| Upload interrupted mid-batch | Check which images uploaded via `project.search()`; resume with remaining |
| Annotation review interrupted | Check which images reviewed via Roboflow Annotate status; resume with unreviewed |
| Export interrupted | Re-export; verify label file count matches image count |
| Batch partially annotated | Do not duplicate; review only unreviewed images |

---

## 4. Annotation Quality Rules

| Rule | Enforcement |
|------|-------------|
| No guessing | If colour or identity unclear, mark uncertain |
| No HSV-only classification | Ball colour must be visually confirmed |
| No screen-position gate split | Gate left/right must use stripe pattern |
| Metadata is candidate only | Drum colour from metadata requires visual confirmation |
| No synthetic annotations | All boxes must correspond to visible objects |
| No overlapping duplicate boxes | One box per object instance |
| Negative images kept | Empty images are valid training samples |
| Uncertain cases flagged | Do not force a decision on ambiguous objects |

---

## 5. Fastest Safe Sequence

### Recommended Execution Order

```
Step 1: Approve Phase 1 workflow (human review of 70 pilot images)
        └─ Open Roboflow Annotate
        └─ Review all 353 draft annotations
        └─ Export reviewed pilot labels

Step 2: Approve schema expansion (add 7 new classes to Roboflow)
        └─ Class IDs 6–12 explicitly assigned
        └─ Verify no shift to existing IDs 0–5

Step 3: Download and annotate Batch 1 (drum colour verification, ~500 images)
        └─ Metadata-assisted proposals for drums only
        └─ Human review all annotations

Step 4: Download and annotate Batch 2 (gate component verification, ~500 images)
        └─ Gate left/right split by stripe pattern
        └─ Human review all annotations

Step 5: Download and annotate Batch 3 (ball colour verification, ~300 images)
        └─ Visual colour confirmation only
        └─ Human review all annotations

Step 6: Download and annotate Batch 4 (flare classes 6–9, ~1,000 images)
        └─ New class annotation
        └─ Human review all annotations

Step 7: Download and annotate Batch 5 (golf_ball class 10, ~300 images)
        └─ New class annotation
        └─ Human review all annotations

Step 8: Download and annotate Batch 6 (surfacing_square class 11, ~500 images)
        └─ New class annotation
        └─ Human review all annotations

Step 9: Download and annotate Batch 7 (qualification_gate class 12, ~500 images)
        └─ New class annotation
        └─ Human review all annotations

Step 10: Download and annotate Batch 8 (negative images, ~830 images)
        └─ Empty background verification
        └─ Human review all images

Step 11: Quality assurance across all batches
        └─ Verify class ID consistency
        └─ Verify split integrity
        └─ Verify no duplicates

Step 12: Create dataset version (only after all approvals)
        └─ Export YOLO dataset.yaml
        └─ Verify class ID mapping matches local configs
```

### Estimated Annotation Effort

| Phase | Images | Annotations per Image | Total Annotations | Est. Hours (40 hr/week) |
|-------|--------|----------------------|-------------------|------------------------|
| Phase 1 (pilot) | 70 | ~5 | 353 | ~40 hours (1 week) |
| Phase 2 batches | ~4,430 | ~3–5 | ~15,000–22,000 | ~600 hours (15 weeks) |
| **Total** | **~4,500** | | **~15,000–22,000** | **~640 hours (16 weeks)** |

---

## 6. Preprocessing Consistency (Documentation Only)

| Setting | Local Pipeline | Roboflow Project | Recommended Final |
|---------|---------------|------------------|-------------------|
| Input size | 640×640 | 512×512 | 640×640 |
| Aspect ratio | Preserved (letterbox) | Distorted (stretch) | Preserved (letterbox) |
| Padding | [114, 114, 114] BGR | None | [114, 114, 114] BGR |
| Auto-orient | Not specified | Enabled | Enabled (consistent) |
| Interpolation | Linear | Unknown | Linear |

**Recommendation:** Use local preprocessing (640×640 letterbox) for training. If Roboflow export is used, regenerate `data.yaml` locally with 640×640 letterbox settings after export. **Do not change any preprocessing configuration in this phase.**

**Validation before training:** Compare exported Roboflow `data.yaml` class IDs with local `configs/classes.yaml`. Verify preprocessing consistency by checking exported image dimensions match expected input size.

---

## 7. Output Files

| File | Purpose |
|------|---------|
| `docs/phase_d3_final_13_class_annotation_specification.md` | Class definitions and annotation rules |
| `docs/phase_d3_fast_annotation_workflow.md` | This file — annotation workflow |
| `docs/phase_d3_pilot_coverage_audit.md` | 70-image pilot audit |

**No Roboflow modifications, no annotation changes, no preprocessing changes made.**
