# SAUVC 2027 — Human Review Plan (Phase 8)

**Date:** 2026-12-15  
**Pilot Size:** 70 images (completed)  
**Remaining:** 4,430 images  
**Status:** Design only — NOT implemented

---

## 1. Review Objectives

The human review process validates and corrects automatic annotation proposals before they are used for training. The goal is to ensure high-quality training data while minimizing human effort.

### Review Principles

| Principle | Rule |
|-----------|------|
| Human-in-the-loop | All automatic proposals require human confirmation |
| No automatic approval | Uncertain annotations are never auto-approved |
| Persistent storage | All decisions saved to local JSON file |
| Original preservation | Original images and annotations never modified |
| Split preservation | Train/val/test layout-based splits maintained |

---

## 2. Review Interface

### Browser-Based Tool

- **URL:** `http://localhost:8080/perception/annotation_review_tool/review_tool.html`
- **Server:** `perception/annotation_review_tool/serve.py` (Python HTTP server)
- **Manifest:** `perception/annotation_review_tool/manifest.json`
- **Persistent storage:** `outputs/reports/pilot_annotations/review_data.json`

### Review Actions

| Action | Key | Effect |
|--------|-----|--------|
| Approve | `1` | Mark annotation as correct |
| Reject | `2` | Mark annotation as incorrect (excluded from export) |
| Uncertain | `3` | Mark as needing further review |
| Edit | Click annotation | Modify class ID or bounding box |
| Save | `S` | Persist decisions to disk |
| Reload | `R` | Reload saved decisions from disk |

### Review Workflow

```
1. Open review tool in browser
2. Load manifest (70 images per batch)
3. Navigate through images (arrow keys or Prev/Next)
4. For each annotation: verify class and bbox
5. Apply decision: Approve / Reject / Uncertain / Edit
6. Save progress periodically
7. Export reviewed labels (upon approval)
```

---

## 3. Review Priorities

### Priority 1: Uncertain Annotations

These require immediate human attention:

| Annotation Type | Count (pilot) | Reason |
|-----------------|---------------|--------|
| Golf ball colour | 57 | HSV classification may be wrong |
| Gate post separation | 45 | Split from full gate bbox |
| Drum colour | 206 | Metadata colour needs visual confirmation |

**Total uncertain: 353 (all annotations in pilot)**

### Priority 2: Negative Images

| Item | Count | Action |
|------|-------|--------|
| Negative images | 12 | Confirm no objects present |

### Priority 3: All Other Annotations

| Item | Count | Action |
|------|-------|--------|
| Verified drum annotations | 206 | Quick visual confirmation |

---

## 4. Review Progress Persistence

### Storage Format

Review data is saved to `outputs/reports/pilot_annotations/review_data.json`:

```json
{
  "sample_id_1": {
    "status": "approved",
    "annotations": [
      {
        "class_id": 4,
        "class_name": "red_drum",
        "bbox": [x, y, w, h],
        "review_status": "approved",
        "original_class_id": 4
      }
    ]
  },
  "sample_id_2": {
    "status": "rejected",
    "annotations": [...]
  }
}
```

### Save Triggers

- After every annotation decision (auto-save)
- After clicking "Save Progress" button
- Before navigating away (if implemented)

### Reload on Reopen

When the review tool is opened:
1. Fetch review data from `GET /api/review`
2. Populate `reviewData` with saved decisions
3. Restore last reviewed position
4. Update dashboard counters

---

## 5. Review Dashboard

### Live Counters

| Counter | Definition |
|---------|------------|
| Reviewed | Images with status ≠ "pending" |
| Pending | Images with status = "pending" |
| Approved | Images with status = "approved" |
| Rejected | Images with status = "rejected" |
| Uncertain | Images with status = "uncertain" |
| Negative | Images flagged as negative |

### Progress Bar

Shows percentage of images reviewed:
```
Progress: [████████████████████████████████████████] 100%
```

---

## 6. View Modes

| Mode | Description |
|------|-------------|
| All | Show all images (default) |
| Pending | Show only unreviewed images |

---

## 7. Time Estimates

| Task | Time per Image | Total (4,500 images) |
|------|---------------|---------------------|
| Drum colour verification | 15 seconds | ~19 hours |
| Golf ball colour verification | 30 seconds | ~38 hours |
| Gate post bbox refinement | 45 seconds | ~56 hours |
| Negative image confirmation | 10 seconds | ~2 hours |
| Uncertain annotation review | 60 seconds | ~7 hours |
| **Total estimated** | **~2.1 min/image** | **~158 hours** |

---

## 8. Quality Assurance

### Before Export

| Check | Criterion |
|-------|-----------|
| Class IDs | All in range 0-5 |
| Bounding boxes | All normalized [0,1] |
| No boxes beyond bounds | x_min ≥ 0, y_min ≥ 0, x_max ≤ 1, y_max ≤ 1 |
| No duplicate bboxes | IoU threshold 0.3 |
| Negative images | Empty label files |
| Split integrity | No layout in multiple splits |

### Rejection Criteria

| Condition | Action |
|-----------|--------|
| Wrong class | Reject annotation |
| Wrong bbox | Correct or reject |
| Missing object | Add new annotation |
| Extra object | Reject annotation |
| Uncertain colour | Mark uncertain |

---

## 9. Exit Criteria

| Criterion | Threshold |
|-----------|-----------|
| All pilot images reviewed | 100% |
| All annotations classified | approved/rejected/uncertain |
| No invalid bboxes | 0 |
| No invalid class IDs | 0 |
| No split leakage | 0 |

---

## 10. Restrictions

| Restriction | Status |
|-------------|--------|
| No full 38 GB dataset download | ✅ |
| No process remaining 4,430 images | ✅ |
| No Roboflow connection | ✅ |
| No model training | ✅ |
| No export YOLO labels without approval | ✅ |
| Six-class schema unchanged | ✅ |
| Original annotations unchanged | ✅ |

---

## 11. Next Steps

1. Open review tool at `http://localhost:8080/perception/annotation_review_tool/review_tool.html`
2. Review all 70 pilot images
3. Approve/reject/correct annotations
4. Save progress
5. Export reviewed labels (upon approval)
6. Scale to remaining 4,430 images (upon approval)

**STOP:** Awaiting explicit approval before processing remaining images.
