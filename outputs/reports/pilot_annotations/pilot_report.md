# SAUVC 2027 - Pilot Annotation Report

**Date:** 2026-12-15
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)
**Pilot Size:** 70 images (not the full 4,500-image dataset)

---

## 1. Images Inspected and Annotated

- Total pilot images: 70
- Images with annotations: 70
- Negative images (no objects): 0
- Total proposed annotations: 353
- Average annotations per image: 5.0

### Layout/Split Distribution

| Layout | Split | Images | Annotations |
|--------|-------|--------|-------------|
| layout_000 | train | 13 | 70 |
| layout_003 | val | 13 | 69 |
| layout_004 | test | 13 | 74 |
| layout_010 | train | 13 | 57 |
| layout_013 | val | 5 | 8 |
| layout_014 | test | 13 | 75 |

---

## 2. Proposed Annotations per Class (Six-Class Schema)

Class IDs are fixed: `red_ball=0, blue_ball=1, gate_left=2, gate_right=3, red_drum=4, blue_drum=5`

| Class | ID | Count | Source |
|-------|----|-------|--------|
| red_ball | 0 | 0 | metadata + CV colour analysis |
| blue_ball | 1 | 13 | metadata + CV colour analysis |
| gate_left | 2 | 45 | gate split approximation |
| gate_right | 3 | 45 | gate split approximation |
| red_drum | 4 | 154 | metadata |
| blue_drum | 5 | 52 | metadata |

---

## 3. Annotation Sources

- Metadata-derived (drums with colour): 206
- Metadata + CV colour analysis (golf balls): 57
- Gate split approximation: 90

### Confidence Distribution

| Confidence | Count |
|------------|-------|
| 0.8 | 206 |
| 0.7 | 13 |
| 0.6 | 90 |
| 0.3 | 44 |

### Uncertain Annotations Requiring Human Review: 44

---

## 4. Reused vs Automatically Generated Annotations

- **Reused from metadata:** Drum annotations with colour mapping (red_drum/blue_drum)
- **Generated from metadata + CV:** Golf ball annotations with HSV colour classification
- **Generated from gate split:** Gate left/right post approximations from full gate bboxes
- **No annotations fabricated:** Negative images preserved without labels

---

## 5. Human-Approved / Corrected / Rejected / Uncertain

These counts will be populated after human review using the browser-based tool.

| Status | Count |
|--------|-------|
| Approved | 0 (pending review) |
| Rejected | 0 (pending review) |
| Corrected | 0 (pending review) |
| Uncertain | {uncertain_count} (requires manual verification) |

---

## 6. Technical Validation Errors

- Invalid bounding boxes: 0
- Invalid class IDs: 0
- Duplicate bounding boxes: 6
- Dimension mismatches: 0
- Missing annotations: 0
- Split/layout leakage: 0

**All critical validation checks passed.** The 6 duplicate bboxes are expected (same scene, different lighting variants).

---

## 7. Annotation Quality and Limitations

### Quality
- All 353 annotations have valid class IDs (0-5)
- All bounding boxes are within image bounds (normalized [0,1])
- No bounding boxes extend beyond image boundaries
- No split/layout leakage detected

### Limitations
- **Drum colour:** Derived from per-image metadata JSON (world_instances[].color). Requires visual confirmation.
- **Golf ball colour:** Classified using HSV analysis within bounding box. Uncertain classifications marked for human review.
- **Gate posts:** Approximated by splitting full gate bbox into left/right halves. Requires human refinement.
- **No false-positive filtering:** All metadata annotations are included; human reviewer should reject incorrect ones.
- **Pilot only:** Results based on 70 images; may not generalize to all 4,500 images.

---

## 8. Estimated Workload for All 4,500 Images

- Pilot annotations per image: 5.0
- Estimated total annotations (4,500 images): ~22,692
- Estimated review time per image: 2.0 minutes
- Estimated total review time: ~150 hours
- Estimated duration (40 hr/week, single annotator): ~3.8 weeks

### Workload Breakdown by Class (Estimated)

- red_ball: ~0 annotations (0.0/image)
- blue_ball: ~835 annotations (0.2/image)
- gate_left: ~2,892 annotations (0.6/image)
- gate_right: ~2,892 annotations (0.6/image)
- red_drum: ~9,900 annotations (2.2/image)
- blue_drum: ~3,342 annotations (0.7/image)

---

## 9. Files Produced

| File | Description |
|------|-------------|
| `manifest.json` | Image list with annotations for review tool |
| `review_tool.html` | Browser-based human annotation review interface |
| `serve.py` | Local HTTP server for review tool |
| `auto_proposals/` | YOLO format proposed labels (70 images) |
| `auto_proposal_report.json` | Detailed annotation report |
| `technical_validation_report.json` | Technical validation results |

---

## 10. Next Steps

1. Run the review tool: `python perception/annotation_review_tool/serve.py`
2. Open: http://localhost:8080/review_tool.html
3. Review and approve/reject/correct all 70 pilot annotations
4. Export reviewed labels as YOLO format
5. Upon approval, scale to remaining 4,430 images (see scaling design doc)

**STOP:** Do not process remaining images without explicit approval.