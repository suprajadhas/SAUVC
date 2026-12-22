# SAUVC Phase D.3 — Pilot Coverage Audit (70 Images)

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Roboflow Project:** `sauvc-workspace/sauvc-2027-six-class` (Private, Object Detection)  
**Report date:** 2026-12-16  
**Status:** DOCUMENTATION AND READ-ONLY AUDIT ONLY — no modifications made

---

## 1. Pilot Dataset Inventory

### Image Counts by Location

| Location | Image Count | Label Count | Empty Labels | Notes |
|----------|-------------|-------------|--------------|-------|
| `outputs/reports/pilot_images/` | 70 | N/A | N/A | Source images |
| `outputs/annotated_pilot/images/` | 70 | N/A | N/A | Mirror copy |
| `outputs/pilot_yolo_export/images/train` | 26 | 26 | 4 | Split: train |
| `outputs/pilot_yolo_export/images/val` | 18 | 18 | 4 | Split: val |
| `outputs/pilot_yolo_export/images/test` | 26 | 26 | 4 | Split: test |
| **YOLO export total** | **70** | **70** | **12** | All splits |
| `outputs/reports/pilot_annotations/auto_proposals/` | N/A | 70 | 12 | Complete proposals |
| `outputs/reports/pilot_annotations/labels/` | N/A | 58 | 3 | Drum-only subset |
| `outputs/reports/pilot_annotations/proposed_labels/` | N/A | 58 | 3 | Drum-only verified subset |

**Verification:** 70 images, 70 label files (including 12 empty negatives), 0 mismatches across all sources.

### Filename Format

```
layout_XXX__layout_XXX_view_XX__light_X_haze_X.png
```

- 6 layouts: layout_000, 003, 004, 010, 013, 014
- 3 splits: train (26), val (18), test (26)
- 0 duplicate filenames across splits

---

## 2. Annotation Coverage by Class

### Per-Class Counts (from `auto_proposals/`, the complete source)

| Class | ID | Count | Source Basis | Verification Status |
|-------|----|-------|--------------|---------------------|
| red_ball | 0 | 44 | HSV colour analysis | **Unverified** |
| blue_ball | 1 | 13 | HSV colour analysis | **Unverified** |
| gate_left | 2 | 45 | Gate split approximation | **Unverified** |
| gate_right | 3 | 45 | Gate split approximation | **Unverified** |
| red_drum | 4 | 154 | Metadata colour | **Candidate only** |
| blue_drum | 5 | 52 | Metadata colour | **Candidate only** |
| **Total** | | **353** | | |

**All 353 annotations are unverified AI proposals.** None have human review decisions.

### Classes with No Proposals (0 count)

| Class | ID | Status | Reason |
|-------|----|--------|--------|
| orange_flare | 6 | Not in schema | Not part of six-class pilot |
| red_flare | 7 | Not in schema | Not part of six-class pilot |
| yellow_flare | 8 | Not in schema | Not part of six-class pilot |
| blue_flare | 9 | Not in schema | Not part of six-class pilot |
| golf_ball | 10 | Not in schema | Not part of six-class pilot |
| surfacing_square | 11 | Not in schema | Not part of six-class pilot |
| qualification_gate | 12 | Not in schema | Not part of six-class pilot |

**The 70 pilot images only cover the six original classes. The seven proposed new classes have zero annotations.**

---

## 3. Annotation Source Comparison

### Source Directory Analysis

| Directory | File Count | Classes Covered | Total Boxes | Complete? |
|-----------|------------|-----------------|-------------|-----------|
| `auto_proposals/` | 70 | All 6 (0–5) | 353 | **Yes** — complete |
| `labels/` | 58 | Only 4, 5 | 206 | **No** — missing classes 0, 2, 3 |
| `proposed_labels/` | 58 | Only 4, 5 | 206 | **No** — missing classes 0, 2, 3 |
| `pilot_yolo_export/labels/` | 70 | All 6 (0–5) | 353 | **Yes** — matches auto_proposals |

### Why `labels/` is Missing Classes 0, 2, and 3

The `outputs/reports/pilot_annotations/labels/` directory was generated from drum metadata colour export only. It contains **only classes 4 (red_drum) and 5 (blue_drum)** — 206 boxes total. Classes 0, 1, 2, 3 (balls and gate posts) were added later to `auto_proposals/` but not backported to `labels/`.

**`auto_proposals/` is the correct, complete source** for all 353 annotations.

### Gate Box Type

**Individual posts, not full gates.** Example from `auto_proposals/layout_000__layout_000_view_02__light_0_haze_0.txt`:

```
2 0.445052 0.501667 0.040104 0.088333   # gate_left (ID 2)
3 0.485417 0.501667 0.040625 0.088333   # gate_right (ID 3)
```

The full gate bbox was split at screen center. **Neither post verified by stripe pattern.** This is an approximation requiring human review.

### Ball Colour Basis

Classes 0 and 1 were assigned via HSV colour analysis — **not visually verified**. Ball colour semantics are unresolved (rulebook §2.3 says "team colour," not red or blue).

---

## 4. Roboflow Upload Verification

### Verification Results (via `project.image()` and `project.search()`)

| Check | Result |
|-------|--------|
| Images in Roboflow | 70 / 70 ✅ |
| Duplicate filenames | 0 ✅ |
| Missing images | 0 ✅ |
| Extra images | 0 ✅ |
| Negative images (empty) | 12 / 12 ✅ |
| Non-negative images with annotations | 58 / 58 ✅ |
| Total annotation boxes | 353 / 353 ✅ |
| Per-class counts match local | All 6 classes match ✅ |
| Bounding box coordinates match | ✅ (pixel coordinates verified) |

### Upload Source

Roboflow received annotations from **`auto_proposals/`** (complete source with all 6 classes), confirmed by the presence of class 0, 2, and 3 annotations that exist only in `auto_proposals/`.

### All Annotations Uploaded as Drafts

| Setting | Value |
|---------|-------|
| `is_prediction` | True |
| Review status | pending |
| Human-approved | 0 |

---

## 5. Classes Requiring Human Visual Verification

| Class | ID | Pilot Count | Verification Required | Reason |
|-------|----|-------------|----------------------|--------|
| red_ball | 0 | 44 | **Yes** | HSV colour analysis; ruleball colour unspecified |
| blue_ball | 1 | 13 | **Yes** | HSV colour analysis; ruleball colour unspecified |
| gate_left | 2 | 45 | **Yes** | Screen-position split; stripe pattern not verified |
| gate_right | 3 | 45 | **Yes** | Screen-position split; stripe pattern not verified |
| red_drum | 4 | 154 | **Recommended** | Metadata colour; visual confirmation recommended |
| blue_drum | 5 | 52 | **Recommended** | Metadata colour; visual confirmation recommended |

**All 353 annotations require human review.** None are approved as ground truth.

---

## 6. Objects Needing New Annotation (Seven Additional Classes)

| Class | Proposed ID | Pilot Count | Status |
|-------|-------------|-------------|--------|
| orange_flare | 6 | 0 | Not annotated |
| red_flare | 7 | 0 | Not annotated |
| yellow_flare | 8 | 0 | Not annotated |
| blue_flare | 9 | 0 | Not annotated |
| golf_ball | 10 | 0 | Not annotated |
| surfacing_square | 11 | 0 | Not annotated |
| qualification_gate | 12 | 0 | Not annotated |

**The pilot images may contain these objects, but they were not annotated in the six-class pilot.** New annotation required for all seven classes.

---

## 7. Pilot Review Feasibility in Roboflow Annotate

| Factor | Assessment |
|--------|------------|
| Images already uploaded | ✅ Yes (70 images) |
| Annotations already uploaded | ✅ Yes (353 draft predictions) |
| Class names match local schema | ✅ Yes (6 names) |
| Human review interface available | ✅ Yes (Roboflow Annotate) |
| Export after review possible | ✅ Yes (Version.download/export) |
| Class ID verification needed | ⚠️ Requires dataset version creation (not yet approved) |
| Preprocessing mismatch | ⚠️ Roboflow 512×512 stretch vs local 640×640 letterbox |

**Conclusion:** The 70 pilot images can be efficiently reviewed in Roboflow Annotate. All annotations are already uploaded as drafts. The reviewer needs to approve/reject/correct each of the 353 annotations.

---

## 8. Unresolved Questions

| Question | Impact |
|----------|--------|
| Ball colour (red_ball/blue_ball) not specified in rulebook §2.3 | Classes 0/1 colour semantics unresolved |
| AUV approach direction not documented | Gate left/right identity relies on stripe pattern only |
| Roboflow internal class IDs not exposed | Cannot verify ID mapping without dataset version |
| Preprocessing mismatch (512×512 stretch vs 640×640 letterbox) | May affect training consistency |
| Pilot images may contain unannotated new-class objects | Seven new classes have zero pilot annotations |

---

## 9. Output Files

| File | Purpose |
|------|---------|
| `docs/phase_d3_pilot_coverage_audit.md` | This file — 70-image pilot audit |
| `docs/phase_d3_final_13_class_annotation_specification.md` | Class definitions |
| `docs/phase_d3_fast_annotation_workflow.md` | Annotation workflow |

**No Roboflow modifications, no annotation changes, no preprocessing changes made.**
