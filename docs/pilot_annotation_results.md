# SAUVC 2027 — Pilot Annotation Review Report (Phase 7, Option 1)

**Date:** 2026-12-15  
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Pilot size:** 70 images (locally downloaded, not the full 38 GB dataset)  
**Verification method:** Local annotation verification — no Roboflow, no additional downloads, no model training

---

## 1. Image Count Discrepancy: 70 vs 75

**Planned:** 75 images (6 layouts × ~12-13 images each)  
**Actual:** 70 images

**Reason:** layout_013 (validation split) only contains 5 images in the approved variants (light_0_haze_0 only). All other approved variants for layout_013 contain no gate/drum/golf_ball objects in the cached metadata. All other 5 layouts have 13 images each.

| Split | Layout | Planned | Actual | Reason |
|-------|--------|---------|--------|--------|
| Train | layout_000 | 13 | 13 | Full variant coverage available |
| Train | layout_010 | 13 | 13 | Full variant coverage available |
| Val | layout_003 | 13 | 13 | Full variant coverage available |
| Val | layout_013 | 13 | 5 | Only gate objects in approved variants |
| Test | layout_004 | 13 | 13 | Full variant coverage available |
| Test | layout_014 | 13 | 13 | Full variant coverage available |
| **Total** | **6** | **75** | **70** | layout_013 limited to 5 images |

No additional images were downloaded (per restrictions).

---

## 2. Pilot Dataset Inventory

| Metric | Value |
|--------|-------|
| Total images downloaded | 70 |
| Images with annotations | 58 |
| Negative images | 12 |
| Total annotations | 377 |
| Valid annotations | 377 (100%) |
| Invalid annotations | 0 |
| Layouts covered | 6 |
| Splits covered | Train (26), Val (18), Test (26) |

### Per-Split Breakdown

| Split | Layouts | Images | Negative | Annotated |
|-------|---------|--------|----------|-----------|
| Train | layout_000, layout_010 | 26 | 4 | 22 |
| Val | layout_003, layout_013 | 18 | 4 | 14 |
| Test | layout_004, layout_014 | 26 | 4 | 22 |

---

## 3. Annotation Verification Results

### Six-Class Schema (PRESERVED EXACTLY)

| ID | Class | Proposed Count | Verification Basis |
|----|-------|----------------|-------------------|
| 0 | red_ball | 0 | Not available — golf ball colour not in metadata |
| 1 | blue_ball | 0 | Not available — golf ball colour not in metadata |
| 2 | gate_left | 0 | Not available — gates need component-level split |
| 3 | gate_right | 0 | Not available — gates need component-level split |
| 4 | red_drum | 154 | Metadata colour verified (world_instances[].color) |
| 5 | blue_drum | 52 | Metadata colour verified (world_instances[].color) |
| **Total** | | **206** | |

### Verification Status Summary

| Status | Count | Description |
|--------|-------|-------------|
| verified | 206 | Drums with colour from per-image metadata JSON |
| uncertain | 0 | No uncertain drum colours (all drums have colour metadata) |
| needs_review | 102 | Golf balls (57) + Gates (45) |
| invalid | 0 | All bboxes valid |

### Detailed Breakdown

| Annotation Type | Count | Action Required |
|-----------------|-------|-----------------|
| red_drum (verified) | 154 | Visual confirmation recommended |
| blue_drum (verified) | 52 | Visual confirmation recommended |
| golf_ball (needs visual) | 57 | Manual colour verification (red vs blue) |
| gate (needs component split) | 45 | Separate left_post/right_post bboxes |
| flare/marker/pinger (non-target) | 69 | Preserved, not mapped to six-class schema |
| Negative images | 12 | Confirmed empty, no labels |

---

## 4. Per-Image Verification Summary

All 70 images were verified. Key findings:

- **12 negative images** confirmed empty (no objects, valid negative samples)
- **58 images with annotations**, all bboxes valid (0 invalid)
- **45 images have uncertain annotations** requiring manual review
- **13 images have only verified drum annotations** (no uncertain items)

Images requiring manual review (uncertain > 0): 45 out of 70 (64%)
Images with only verified annotations: 13 out of 70 (19%)
Negative images: 12 out of 70 (17%)

---

## 5. Proposed Labels (YOLO Format)

**Location:** `outputs/reports/pilot_annotations/proposed_labels/`

- 58 label files created (one per non-negative image)
- Format: `<class_id> <x_center> <y_center> <width> <height>` (normalized [0,1])
- Only verified drum annotations included (class_id 4=red_drum, 5=blue_drum)
- No labels written for uncertain annotations (golf balls, gates)
- Original labels in `outputs/reports/pilot_annotations/labels/` are **not modified**

### Example Proposed Label (red_drum):
```
0.468490 0.505000 0.021354 0.018333
```
(class_id=4, x_center=0.468, y_center=0.505, w=0.021, h=0.018)

---

## 6. Original Dataset Preservation

| Item | Status |
|------|--------|
| Original annotations (annotations.json) | Not modified |
| Original images | Not modified |
| Original metadata.jsonl | Not modified |
| Original label files | Not modified |
| Proposed corrections | Stored separately in `proposed_labels/` |
| Train/val/test splits | Preserved |
| Layout-based separation | Preserved |

---

## 7. Validation Report Details

### Missing Labels
- 0 images missing expected labels (all 58 non-negative images have label files)
- 12 negative images correctly have no object labels

### Invalid Boxes
- 0 invalid bounding boxes (all 377 annotations pass validation)

### Uncertain Annotations Requiring Manual Review

| Type | Count | Reason |
|------|-------|--------|
| Golf ball colour | 57 | No colour in metadata — visual inspection required |
| Gate component split | 45 | Single gate bbox — needs separate left/right posts |
| **Total uncertain** | **102** | |

---

## 8. Six-Class Schema Compliance

| Requirement | Status |
|-------------|--------|
| Class IDs 0-5 unchanged | ✅ Verified |
| Class names unchanged | ✅ Verified |
| No auto-mapping (gate→gate_left/gate_right) | ✅ Verified |
| No auto-mapping (golf_ball→red_ball/blue_ball) | ✅ Verified |
| No auto-mapping (drum→red_drum/blue_drum without colour) | ✅ Verified |
| All proposed labels use fixed class IDs | ✅ Verified |

---

## 9. Restrictions Verified (All Honored)

| Restriction | Status |
|-------------|--------|
| No full 38 GB dataset download | ✅ Verified (70 images only) |
| No Roboflow connection | ✅ Verified |
| No Roboflow upload | ✅ Verified |
| No model training | ✅ Verified |
| No six-class schema changes | ✅ Verified |
| No original annotation modification | ✅ Verified |
| No paid services | ✅ Verified |
| No fabricated labels | ✅ Verified |

---

## 9. Test Results

**File:** `tests/test_pilot_verification.py`

| Test | Result |
|------|--------|
| test_six_class_schema_fixed | PASS |
| test_validate_bbox_valid | PASS |
| test_validate_bbox_invalid | PASS |
| test_get_drum_colour_from_metadata | PASS |
| test_get_drum_colour_unknown_instance | PASS |
| test_verify_pilot_annotations_runs | PASS |
| test_proposed_labels_directory_exists | PASS |
| test_yolo_label_format | PASS |
| test_no_original_labels_modified | PASS |
| **Total** | **9 passed, 0 failed** |

---

## 10. Files Created/Modified

| File | Path |
|------|------|
| Verification tool | `dataset_tools/verify_pilot_annotations.py` |
| Verification test | `tests/test_pilot_verification.py` |
| Selection analysis | `dataset_tools/analyze_pilot_selection.py` |
| Verification report (JSON) | `outputs/reports/pilot_verification/verification_report.json` |
| Verification report (MD) | `outputs/reports/pilot_verification/verification_report.md` |
| Proposed labels | `outputs/reports/pilot_annotations/proposed_labels/` (58 txt files) |
| Pilot review report | `docs/pilot_annotation_results.md` (this document) |

---

## 11. Go/No-Go Assessment

**Recommendation: PROCEED TO MANUAL ANNOTATION VERIFICATION**

The pilot verification is complete and successful:
- All 70 images downloaded and verified
- All 377 annotations validated (0 invalid)
- 206 drum annotations verified from metadata (154 red_drum + 52 blue_drum)
- 102 annotations marked for manual review (57 golf balls + 45 gates)
- 12 negative images confirmed
- Six-class schema preserved exactly
- All 9 tests pass

**Next steps requiring approval:**
1. Manual visual verification of 57 golf ball colours (red vs blue)
2. Manual component-level annotation of 45 gates (left_post/right_post)
3. Revised workload estimate based on pilot timing
4. Roboflow connection/upload (separate approval)
5. Full dataset download (38 GB, separate approval)
6. Model training (Phase 8)

**STOP.** Awaiting explicit approval before any manual annotation work, Roboflow connection, full dataset download, or training.
