# SAUVC 2027 - Pilot Human-Review Report

**Date:** 2026-12-15
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)
**Pilot Size:** 70 images

---

## 1. Review Tool Status

The browser-based review tool (`perception/annotation_review_tool/review_tool.html`)
was made available at `http://localhost:8080/perception/annotation_review_tool/review_tool.html`.

**Review Decision Storage:**
- Review decisions are saved to browser `localStorage` (key: `sauvc_review_data`).
- **No saved review data was found** in Chrome or Edge localStorage.
- All annotations remain in `pending` status awaiting human review.

---

## 2. Image Coverage

- Total pilot images: 70
- Images with annotations: 58
- Negative images (no targets): 12

### Images by Split

| Split | Images |
|-------|--------|
| test | 26 |
| train | 26 |
| val | 18 |

### Images by Layout

| Layout | Split | Images |
|--------|-------|--------|
| layout_000 | train | 13 |
| layout_003 | val | 13 |
| layout_004 | test | 13 |
| layout_010 | train | 13 |
| layout_013 | val | 5 |
| layout_014 | test | 13 |

### Negative Images

- images/layout_000__layout_000_view_08__light_0_haze_0.png
- images/layout_000__layout_000_view_09__light_0_haze_0.png
- images/layout_003__layout_003_view_08__light_0_haze_0.png
- images/layout_003__layout_003_view_09__light_0_haze_0.png
- images/layout_004__layout_004_view_08__light_0_haze_0.png
- images/layout_004__layout_004_view_09__light_0_haze_0.png
- images/layout_010__layout_010_view_08__light_0_haze_0.png
- images/layout_010__layout_010_view_09__light_0_haze_0.png
- images/layout_013__layout_013_view_08__light_0_haze_0.png
- images/layout_013__layout_013_view_09__light_0_haze_0.png
- images/layout_014__layout_014_view_08__light_0_haze_0.png
- images/layout_014__layout_014_view_09__light_0_haze_0.png

---

## 3. Annotation Counts by Status

| Status | Count | Notes |
|--------|-------|-------|
| Approved | 0 | No review decisions saved |
| Rejected | 0 | No review decisions saved |
| Corrected | 0 | No review decisions saved |
| Pending / Unreviewed | 353 | All annotations pending human review |
| **Total** | **353** | |

---

## 4. Proposed Annotation Class Distribution

Class IDs are fixed: `red_ball=0, blue_ball=1, gate_left=2, gate_right=3, red_drum=4, blue_drum=5`

| Class | ID | Count | Basis |
|-------|----|-------|-------|
| red_ball | 0 | 44 | HSV colour analysis |
| blue_ball | 1 | 13 | HSV colour analysis |
| gate_left | 2 | 45 | Gate split approximation |
| gate_right | 3 | 45 | Gate split approximation |
| red_drum | 4 | 154 | Metadata colour verified |
| blue_drum | 5 | 52 | Metadata colour verified |

**Total: 353 annotations**

---

## 5. Uncertain Annotations Requiring Human Review

All 353 annotations are currently `pending` and require human review.

### Uncertain by Category

| Category | Count | Reason |
|----------|-------|--------|
| Golf balls (red_ball / blue_ball) | 57 | Colour classified via HSV analysis - visual confirmation needed |
| Gate posts (gate_left / gate_right) | 90 | Split from full gate bbox approximation - needs refinement |
| Drums (red_drum / blue_drum) | 206 | Colour from metadata JSON - visual confirmation recommended |

**Total uncertain: 353**

---

## 6. Corrected Bounding Boxes and Class IDs

No corrections have been made yet - all annotations remain as originally generated.

### Validation Status
- All class IDs are valid (0-5): ✅
- All bounding boxes are normalized [0,1]: ✅
- No bounding boxes extend beyond image bounds: ✅
- No split/layout leakage: ✅

---

## 7. Original Annotation Preservation

| Item | Status |
|------|--------|
| Original annotations (annotations.json) | ✅ Unchanged |
| Original images | ✅ Unchanged |
| Original metadata.jsonl | ✅ Unchanged |
| Original label files | ✅ Unchanged |
| Proposed corrections | Stored separately in `proposed_labels/` |

---

## 8. Estimated Workload for All 4,500 Images

- Pilot annotations per image: 5.0
- Estimated total annotations (4,500 images): ~22,692
- Estimated review time per image: ~2 minutes
- Estimated total review time: ~150 hours
- Estimated duration (40 hr/week, single annotator): ~3.8 weeks

### Workload Breakdown by Class (Estimated for Full Dataset)

- red_ball: ~2,828 annotations (0.6/image)
- blue_ball: ~835 annotations (0.2/image)
- gate_left: ~2,892 annotations (0.6/image)
- gate_right: ~2,892 annotations (0.6/image)
- red_drum: ~9,900 annotations (2.2/image)
- blue_drum: ~3,342 annotations (0.7/image)

---

## 9. Next Steps

1. Complete human review of the 70 pilot images using the browser tool.
2. Export reviewed labels as YOLO format (upon approval).
3. Scale to remaining 4,430 images (see scaling design doc).

**STOP:** Awaiting explicit approval before processing remaining 4,430 images.
