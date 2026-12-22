# SAUVC Phase D — Roboflow Migration Preparation & 70-Image Reconciliation

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Roboflow Project:** `sauvc-workspace/sauvc-2027-six-class` (Private, Object Detection)  
**Report date:** 2026-12-16  
**Status:** PREPARATION AND READ-ONLY VERIFICATION ONLY — no modifications made

---

## 1. 70-Image Reconciliation Results

### Image Counts

| Location | Images | Label Files | Empty Labels |
|----------|--------|-------------|--------------|
| `outputs/reports/pilot_images/` | 70 | N/A | N/A |
| `outputs/annotated_pilot/images/` | 70 | N/A | N/A |
| `outputs/pilot_yolo_export/images/train` | 26 | 26 | 4 |
| `outputs/pilot_yolo_export/images/val` | 18 | 18 | 4 |
| `outputs/pilot_yolo_export/images/test` | 26 | 26 | 4 |
| **YOLO export total** | **70** | **70** | **12** |
| `outputs/reports/pilot_annotations/auto_proposals/` | N/A | 70 | 12 |
| `outputs/reports/pilot_annotations/labels/` | N/A | 58 | 3 |

**Verification:** All 70 images have corresponding label files across all sources. 12 negative images have empty labels (correct).

### Filename Consistency

All 70 images have consistent filenames across all sources:
- Format: `layout_XXX__layout_XXX_view_XX__light_X_haze_X.png`
- 6 layouts: layout_000, 003, 004, 010, 013, 014
- 3 splits: train (26), val (18), test (26)
- 0 duplicate filenames

### Per-Class Annotation Counts by Source

| Class | ID | auto_proposals | labels/ | yolo_export | Manifest Summary |
|-------|----|---------------|---------|-------------|-----------------|
| red_ball | 0 | 44 | 0 | 44 | 44 |
| blue_ball | 1 | 13 | 0 | 13 | 13 |
| gate_left | 2 | 45 | 0 | 45 | 45 |
| gate_right | 3 | 45 | 0 | 45 | 45 |
| red_drum | 4 | 154 | 154 | 154 | 154 |
| blue_drum | 5 | 52 | 52 | 52 | 52 |
| **Total** | | **353** | **206** | **353** | **353** |

---

## 2. Local Annotation Source Comparison

### Source Directories

| Directory | Purpose | Contains Classes 0,2,3? | Source |
|-----------|---------|------------------------|--------|
| `outputs/reports/pilot_annotations/auto_proposals/` | Complete automatic proposals | **Yes** (all 6 classes) | Full annotation pipeline output |
| `outputs/reports/pilot_annotations/labels/` | Drum-only labels | **No** (only classes 4,5) | Drum metadata export only |
| `outputs/pilot_yolo_export/labels/` | YOLO export for training | **Yes** (all 6 classes) | Copied from auto_proposals |
| `outputs/reports/pilot_annotations/proposed_labels/` | Verified drum labels | **No** (only classes 4,5) | Verified drum subset |

### Why `labels/` is Missing Classes 0, 2, and 3

The `outputs/reports/pilot_annotations/labels/` directory contains only **drum annotations** (classes 4 and 5) derived from metadata colour. It was generated before the gate component and ball colour annotations were added to `auto_proposals/`. The `labels/` directory is an **intermediate/incomplete** export.

The `auto_proposals/` directory contains **all 353 annotations** including classes 0, 2, and 3, and is the **complete and correct source** for the 70 pilot images.

### Gate Annotations — Full Gates or Individual Posts?

**Individual posts approximated from full gate bboxes.** Evidence from `auto_proposals/layout_000__layout_000_view_02__light_0_haze_0.txt`:

```
2 0.445052 0.501667 0.040104 0.088333   # gate_left (ID 2)
3 0.485417 0.501667 0.040625 0.088333   # gate_right (ID 3)
```

The full gate bbox was split at screen center. Neither post has been verified for actual stripe pattern (red+black vs green+black). These are **unverified predictions**.

### Ball and Gate Identity — Predictions or Human-Verified?

**All predictions.** The annotation_summary.json confirms:
- "All annotations are UNVERIFIED automatic proposals. Human review required before use in training."
- Gate left/right: "Gate split approximation" (not stripe-verified)
- Golf balls: "HSV colour analysis" (uncertain)
- Drums: "Metadata colour verified" (visual confirmation recommended)

**No human verification has been performed.** All 353 annotations have `review_status: "pending"`.

---

## 3. Roboflow Upload-Source Verification

### Verification Method

Compared all 70 Roboflow image records against local `auto_proposals/` annotations using `project.image()` to retrieve annotation boxes (class IDs, bounding boxes, pixel coordinates).

### Results

| Check | Result |
|-------|--------|
| Total images in Roboflow | 70 / 70 ✅ |
| Duplicate filenames | 0 ✅ |
| Missing images | 0 ✅ |
| Extra images | 0 ✅ |
| Negative images (empty annotations) | 12 / 12 ✅ |
| Non-negative images with annotations | 58 / 58 ✅ |
| Total annotation boxes | 353 / 353 ✅ |
| Per-class counts match | All 6 classes match ✅ |
| Bounding box coordinates match | ✅ (pixel coordinates verified) |

### Per-Class Counts (Roboflow vs Local)

| Class | ID | Local | Roboflow | Match |
|-------|----|-------|----------|-------|
| red_ball | 0 | 44 | 44 | ✅ |
| blue_ball | 1 | 13 | 13 | ✅ |
| gate_left | 2 | 45 | 45 | ✅ |
| gate_right | 3 | 45 | 45 | ✅ |
| red_drum | 4 | 154 | 154 | ✅ |
| blue_drum | 5 | 52 | 52 | ✅ |

### Upload Source Confirmation

Roboflow received annotations from **`auto_proposals/`** (the complete source with all 6 classes), NOT from `labels/` (which only has drum annotations). This was confirmed by verifying that Roboflow contains class 0, 2, and 3 annotations that exist only in `auto_proposals/`.

**All annotations uploaded as predictions/drafts** (`is_prediction=True`) — none are human-approved ground truth.

---

## 4. Existing Class-ID Verification Status

| ID | Class | Local data.yaml | Roboflow Class Name | Match |
|----|-------|-----------------|---------------------|-------|
| 0 | red_ball | ✅ | red_ball | ✅ |
| 1 | blue_ball | ✅ | blue_ball | ✅ |
| 2 | gate_left | ✅ | gate_left | ✅ |
| 3 | gate_right | ✅ | gate_right | ✅ |
| 4 | red_drum | ✅ | red_drum | ✅ |
| 5 | blue_drum | ✅ | blue_drum | ✅ |

**Note:** Roboflow does not expose internal class IDs via the API. Class IDs are assigned internally when a dataset version is created. The class **names** match exactly. A round-trip export/import test would be needed to verify Roboflow's internal ID assignment before training.

---

## 5. Proposed 13-Class Schema

### Preserved Six Classes (IDs Fixed)

| ID | Class | Rulebook Basis |
|----|-------|----------------|
| 0 | red_ball | §2.3 — Team ball (colour not fixed by rulebook) |
| 1 | blue_ball | §2.3 — Team ball (colour not fixed by rulebook) |
| 2 | gate_left | §2.1, Fig 11 — Left post (red+black stripes) |
| 3 | gate_right | §2.1, Fig 11 — Right post (green+black stripes) |
| 4 | red_drum | §2.3 — Red drum |
| 5 | blue_drum | §2.3 — Blue drum |

### Proposed Additional Classes (IDs TBD — Not Yet Assigned)

| Class | Visual Definition | Rulebook Basis | Dataset Availability | Manual Annotation? |
|-------|-------------------|----------------|---------------------|-------------------|
| orange_flare | Orange cylindrical flare, 150 cm tall | §2.2 | flare (object_id) | Yes |
| red_flare | Red flare, 80 cm tall | §2.5 | flare (object_id) | Yes |
| yellow_flare | Yellow flare, 80 cm tall | §2.5 | flare (object_id) | Yes |
| blue_flare | Blue flare, 80 cm tall | §2.5 | flare (object_id) | Yes |
| golf_ball | White ball on flare top | §2.5 | golf_ball | Yes |
| surfacing_square | 200×200 cm PVC frame with blue markers below | §2.6 | Not native | Yes |
| qualification_gate | Orange-marked gate, surface-hanging | §4 | Not native | Yes |

### Excluded from Detector Classes

| Item | Category | Reason |
|------|----------|--------|
| top_bar | Geometric feature | Part of gate geometry; validate via posts + opening |
| pinger | Acoustic detection | 45 kHz hydrophone, not visual |
| gate completeness | Geometric validation | Derived from two posts + clear opening |
| kill switch | Hardware state | Not camera-detectable |
| depth/IMU | Sensor data | Not camera-detectable |

---

## 6. Safe Migration Sequence

### Phase 1: Preserve Existing Roboflow State

| Action | Reason |
|--------|--------|
| Do NOT add or rename Roboflow classes | Preserve existing project ID |
| Do NOT change existing class IDs (0–5) | Maintain compatibility with local data.yaml |
| Do NOT approve AI predictions as ground truth | All 353 annotations are unverified drafts |
| Do NOT delete or re-upload images | Preserve existing image records |
| Do NOT create a dataset version | Wait for human annotation completion |

### Phase 2: Human Review in Roboflow Annotate

| Step | Action |
|------|--------|
| 1 | Open Roboflow Annotate for `sauvc-2027-six-class` |
| 2 | Review all 70 pilot images (353 draft annotations) |
| 3 | Approve/reject/correct each annotation based on visual evidence |
| 4 | Gate posts: verify stripe pattern (left=red+black, right=green+black) |
| 5 | Balls: verify red vs blue colour visually |
| 6 | Drums: verify metadata colour visually |
| 7 | Negative images: confirm no objects present |

### Phase 3: Schema Expansion (After Review Complete)

| Step | Action | Approval Required |
|------|--------|-------------------|
| 1 | Add 7 new classes to Roboflow project | Yes (schema change) |
| 2 | Assign new class IDs (6–12) | Yes |
| 3 | Annotate new classes on pilot images | Yes |
| 4 | Download selective remaining images (~4,430) | Yes |
| 5 | Annotate remaining images batch by batch | Yes |

### Phase 4: Export and Local Validation

| Step | Action |
|------|--------|
| 1 | Export reviewed dataset from Roboflow (YOLO format) |
| 2 | Compare exported `data.yaml` class IDs with local `data.yaml` |
| 3 | Verify no class ID remapping occurred |
| 4 | Copy exported labels to local `outputs/pilot_yolo_export/labels/` |
| 5 | Run technical validation (bbox validity, class ID range, split integrity) |

### Phase 5: Training Preparation (After Approval)

| Step | Action | Approval Required |
|------|--------|-------------------|
| 1 | Create Roboflow dataset version | Yes |
| 2 | Verify export matches local preprocessing (640×640 letterbox) | Yes |
| 3 | Begin YOLO training (Phase 8) | Yes |

---

## 7. Roboflow Annotate Human-Review Workflow

### Where to Open

Open the Roboflow web UI at `https://app.roboflow.com/` and navigate to:
- Workspace: **SAUVC Workspace**
- Project: **sauvc-2027-six-class**
- Section: **Annotate**

### Review Steps

| Step | Action | Decision Criteria |
|------|--------|-------------------|
| 1 | Open each of 70 images | All images must be reviewed |
| 2 | Review each draft annotation bounding box | Verify class, position, size |
| 3 | Gate left/right | Verify stripe pattern: left=red+black, right=green+black. **Not** screen position. |
| 4 | Balls (red_ball/blue_ball) | Verify colour visually. **Not** HSV approximation. |
| 5 | Drums (red_drum/blue_drum) | Verify metadata colour visually. |
| 6 | Negative images | Confirm no objects present. |
| 7 | Approve/reject/correct each annotation | Mark review decision. |
| 8 | Export reviewed labels | Only after all 70 images reviewed. |

### Progress Tracking

| Metric | Target |
|--------|--------|
| Images reviewed | 70/70 |
| Annotations reviewed | 353/353 |
| Approved | TBD (after review) |
| Rejected | TBD (after review) |
| Corrected | TBD (after review) |
| Uncertain | TBD (after review) |

---

## 8. Local Export and Validation Workflow

### Export Structure (From Roboflow)

```
exported_dataset/
├── train/
│   ├── images/  (26 images)
│   └── labels/  (26 .txt files)
├── val/
│   ├── images/  (18 images)
│   └── labels/  (18 .txt files)
└── test/
    ├── images/  (26 images)
    └── labels/  (26 .txt files)
└── data.yaml
```

### Validation Checks

| Check | Method | Pass Criterion |
|-------|--------|----------------|
| Class ID range | Validate class_id ∈ {0–5} | 100% of annotations |
| Bbox validity | x_min ≥ 0, y_min ≥ 0, x_max ≤ width, y_max ≤ height | 100% |
| Positive dimensions | width > 0, height > 0 | 100% |
| Class ID match | Roboflow data.yaml vs local data.yaml | Exact match |
| Split integrity | Layouts disjoint across train/val/test | 0 leaked layouts |
| Negative images | 12 negatives, no labels | 12 images, 0 annotations |
| Duplicate images | Same filename once per split | 0 duplicates |

### Preprocessing Compatibility

| Setting | Local (configs/preprocessing.yaml) | Roboflow Project | Compatible? |
|---------|-----------------------------------|------------------|-------------|
| Input size | 640×640 | 512×512 (stretch) | ❌ No |
| Aspect ratio | Preserved (letterbox) | Distorted (stretch) | ❌ No |
| Pad color | [114, 114, 114] BGR | None | ❌ No |

**Recommendation:** Use local preprocessing (640×640 letterbox) for training. If Roboflow-exported data is used, regenerate `data.yaml` locally with 640×640 letterbox settings after export. **Do not change Roboflow project settings without approval.**

---

## 9. Risks, Unresolved Questions, and Approvals Required

### Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| Ball colour (red_ball/blue_ball) not specified in rulebook | High | Classes 0, 1 have no rulebook colour basis; require visual annotation |
| Gate left/right identity from screen position | High | Must be re-verified by stripe pattern in Roboflow Annotate |
| Roboflow preprocessing (512×512 stretch) vs local (640×640 letterbox) | Medium | Use local preprocessing for training; verify export compatibility |
| Class ID assignment in Roboflow export unknown | Medium | Must verify exported data.yaml matches local IDs |
| 353 pilot annotations are unverified predictions | High | All require human review before training |

### Unresolved Questions

1. **Ball colour:** Rulebook §2.3 states "team colour" — not red or blue. Classes 0/1 have no rulebook colour basis.
2. **AUV approach direction:** Not documented. Gate left/right identity must be determined per-image from stripe patterns.
3. **Roboflow class ID assignment:** Not exposed via API. Must verify via export round-trip.
4. **New class IDs (6–12):** Not yet assigned. Requires schema change approval.

### Approvals Still Required

| # | Action | Approval Type |
|---|--------|---------------|
| 1 | Approve expanded 13-class schema | Schema change |
| 2 | Add 7 new classes to Roboflow project | Project modification |
| 3 | Assign new class IDs (6–12) | Schema change |
| 4 | Download selective remaining images (~4,430) | Dataset download |
| 5 | Human review of 70 pilot annotations | Human review |
| 6 | Upload reviewed labels to Roboflow | Data upload |
| 7 | Create Roboflow dataset version | Version creation |
| 8 | Begin YOLO training | Training start |

---

## Strict Safety Restrictions — All Honored

- ✅ No Roboflow classes added or renamed
- ✅ No existing class IDs changed (0–5 preserved)
- ✅ No annotations modified or overwritten
- ✅ No images deleted or re-uploaded
- ✅ No AI predictions approved as ground truth
- ✅ No additional images uploaded
- ✅ No remaining 4,430 images downloaded
- ✅ No dataset version created
- ✅ No training started
- ✅ No dataset exported or replaced
- ✅ No API credentials exposed

---

**STOPPED** — Awaiting explicit approval on the migration plan before any Roboflow modifications or additional annotation work proceeds.
