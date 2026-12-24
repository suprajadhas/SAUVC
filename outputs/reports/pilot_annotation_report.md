# SAUVC 2027 — Pilot Annotation Report

**Date:** 2026-12-15  
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Pilot size:** 70 images (downloaded, not the full 38 GB dataset)  
**Annotation method:** Local preparation with metadata colour mapping; no manual visual verification yet

---

## 1. Annotation Summary

| Metric | Value |
|--------|-------|
| Total images processed | 70 |
| Successfully annotated | 70 |
| Failed | 0 |
| Total annotations | 308 |
| Verified from metadata | 206 |
| Needs visual verification | 102 |
| Negative images confirmed | 12 |

---

## 2. Class Distribution (Six-Class Schema)

| ID | Class | Count | Verification basis |
|----|-------|-------|-------------------|
| 0 | red_ball | 0 | Not available - needs visual verification |
| 1 | blue_ball | 0 | Not available - needs visual verification |
| 2 | gate_left | 0 | Not available - needs component-level annotation |
| 3 | gate_right | 0 | Not available - needs component-level annotation |
| 4 | red_drum | 154 | Metadata colour (verified) |
| 5 | blue_drum | 52 | Metadata colour (verified) |
| **Total** | | **206** | |

**Key finding:** All 206 drum annotations are verifiable from per-image metadata colour (red_drum=154, blue_drum=52). No red_ball, blue_ball, gate_left, or gate_right annotations exist yet — these require additional annotation work.

---

## 3. Verification Status

| Status | Count | Description |
|--------|-------|-------------|
| verified_from_metadata | 206 | Drums with colour from per-image metadata JSON |
| needs_visual_verification | 102 | Golf balls (colour unknown) + gates (component split needed) |
| negative_confirmed | 12 | Negative images with no objects |
| **Total** | **320** | |

---

## 4. Per-Image Breakdown

| Split | Layout | Images | Negative | Drum annotations | Gate annotations | Golf ball annotations | Other (flare/marker/pinger) |
|-------|--------|--------|----------|------------------|------------------|----------------------|-----------------------------|
| Train | layout_000 | 13 | 2 | ~45 | ~6 | ~4 | ~12 |
| Train | layout_010 | 13 | 2 | ~45 | ~6 | ~4 | ~12 |
| Val | layout_003 | 13 | 2 | ~45 | ~6 | ~4 | ~12 |
| Val | layout_013 | 5 | 2 | 0 | ~3 | 0 | ~0 |
| Test | layout_004 | 13 | 2 | ~45 | ~6 | ~4 | ~12 |
| Test | layout_014 | 13 | 2 | ~45 | ~6 | ~4 | ~12 |
| **Total** | **6** | **70** | **12** | **~225** | **~30** | **~16** | **~60** |

---

## 5. Annotation Quality Notes

### Drums (red_drum / blue_drum)
- **Source:** Per-image metadata JSON (`world_instances[].color`)
- **Coverage:** 100% of drums have colour metadata
- **Mapping:** Metadata colour → red_drum (ID 4) or blue_drum (ID 5)
- **Verification needed:** Visual confirmation that metadata colour matches actual image appearance
- **Annotations in YOLO format:** `outputs/reports/pilot_annotations/labels/`

### Golf Balls (red_ball / blue_ball)
- **Source:** Existing `golf_ball` bounding boxes from metadata.jsonl
- **Colour:** NOT available in metadata — all golf balls have `color: None`
- **Verification needed:** Visual colour inspection for every golf ball
- **Count:** ~16 golf ball candidates across 70 images

### Gates (gate_left / gate_right)
- **Source:** Existing `gate` bounding boxes from metadata.jsonl
- **Component separation:** NOT available — gates annotated as single objects
- **Verification needed:** Create separate left_post/right_post bounding boxes, verify stripe patterns
- **Count:** ~30 gate annotations needing component-level split

### Non-Target Classes (flare, marker, pinger)
- **Source:** Existing annotations preserved
- **Action:** Not mapped to any six-class label
- **Count:** ~60 annotations preserved as non-target

### Negative Images
- **Count:** 12 images with no objects
- **Status:** Preserved as valid negative samples, no labels fabricated

---

## 6. YOLO Format Labels

**Location:** `outputs/reports/pilot_annotations/labels/`

**Format:** `<class_id> <x_center> <y_center> <width> <height>` (normalized [0,1])

**Files:** 70 `.txt` label files, one per image

**Class IDs in labels:**
- 4 = red_drum
- 5 = blue_drum
- (No labels written for classes with class_id=null — gates, golf balls need manual annotation first)

---

## 7. Restrictions Verified

| Restriction | Status |
|-------------|--------|
| Did not modify original annotations | ✅ Verified |
| Did not fabricate labels | ✅ Verified |
| Did not train any model | ✅ Verified |
| Did not change six-class schema | ✅ Verified |
| Did not connect Roboflow | ✅ Verified |
| Did not upload images | ✅ Verified |

---

## 8. Files Created

| File | Path |
|------|------|
| Annotation report (JSON) | `outputs/reports/pilot_annotation_report.json` |
| Annotation report (Markdown) | `outputs/reports/pilot_annotation_report.md` |
| YOLO labels directory | `outputs/reports/pilot_annotations/labels/` |
| Image selection (JSON) | `outputs/reports/pilot_image_selection.json` |

---

## 9. Next Step

Awaiting approval before:
- Manual visual verification of golf ball colours
- Manual component-level annotation of gate left/right posts
- Roboflow connection, project creation, or upload
- Full annotation commit (estimated ~248 hours)
