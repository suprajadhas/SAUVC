# SAUVC Phase D.5 — Human Review Progress Integration

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Report date:** 2026-12-16  
**Status:** DOCUMENTATION ONLY — no Roboflow modifications

---

## 1. Progress Tracking Schema

### Review Decision Categories

| Category | Meaning | Action |
|----------|---------|--------|
| approved | Annotation verified correct by human | Keep as ground truth |
| rejected | Annotation incorrect (wrong class or bbox) | Remove annotation |
| corrected | Box or class adjusted by human | Update with corrected values |
| added | New annotation added for missed object | Create new annotation |
| uncertain | Class or colour ambiguous | Flag for second review |
| negative_confirmed | Image verified to have no target objects | Mark as negative |

### Progress Report Structure

```json
{
  "timestamp": "ISO-8601",
  "pilot_images": {
    "total": 70,
    "reviewed": N,
    "pending": 70 - N
  },
  "pilot_annotations": {
    "total": 353,
    "reviewed": N,
    "approved": N,
    "rejected": N,
    "corrected": N,
    "added": N,
    "uncertain": N,
    "pending": 353 - N
  },
  "per_class": {
    "0_red_ball": {"total": 44, "reviewed": N, "approved": N, ...},
    "1_blue_ball": {"total": 13, "reviewed": N, "approved": N, ...},
    ...
  },
  "negative_images": {
    "total": 12,
    "confirmed": N,
    "pending": 12 - N
  },
  "uncertain_cases": [
    {"image": "filename.png", "box_id": K, "reason": "colour ambiguous"}
  ],
  "rofoflow_sync": {
    "last_sync": "ISO-8601",
    "images_in_roboflow": 70,
    "annotations_in_roboflow": 353
  }
}
```

---

## 2. Progress Update Mechanism

### Data Sources

| Source | Data Captured | Frequency |
|--------|--------------|-----------|
| Roboflow Annotate UI | Approve/reject/correct decisions | Manual export |
| Roboflow API (future) | Review status per image | Automated (when approved) |
| Local review manifest | Local tracking of decisions | After each review session |

### Integration Points

| Integration Point | Method | Status |
|-------------------|--------|--------|
| Export review decisions from Roboflow Annotate | Manual CSV/JSON export | Available |
| Import decisions into local progress report | Python script merge | To be built |
| Sync corrected labels back to local YOLO export | File copy + validation | To be built |
| Sync new class annotations (IDs 6–12) | Future schema expansion | Blocked (approval needed) |

---

## 3. Progress Update Rules

| Rule | Enforcement |
|------|-------------|
| Never mark an image reviewed without human confirmation | Strict |
| Never convert AI prediction to ground truth without review | Strict |
| Never approve uncertain annotation | Strict |
| Never overwrite original proposal without audit trail | Strict |
| Track every change with before/after values | Strict |
| Preserve split assignments (train/val/test) | Strict |
| Preserve class IDs 0–5 | Strict |

---

## 4. Progress Update Workflow

```
1. Human reviews image in Roboflow Annotate
2. Human makes decisions: approve/reject/correct/add/uncertain
3. Export review decisions from Roboflow (CSV/JSON)
4. Run local script to merge decisions into progress report
5. Update per-class counts
6. Flag uncertain cases for second review
7. Export corrected labels as YOLO format
8. Validate corrected labels against local data.yaml
9. Archive batch report
10. Proceed to next unreviewed image
```

### Merge Logic

| Decision | Effect on Progress Report |
|----------|---------------------------|
| Approve | `approved += 1`, `reviewed += 1` |
| Reject | `rejected += 1`, `reviewed += 1` |
| Correct | `corrected += 1`, `reviewed += 1`, record old→new values |
| Add | `added += 1`, `total_annotations += 1` |
| Uncertain | `uncertain += 1`, `reviewed += 1` |
| Negative confirmed | `negative_confirmed += 1` |

---

## 5. Progress Report Update Script (Template)

```python
# Template for merging Roboflow review decisions into local progress
import json
from pathlib import Path

def merge_review_decisions(
    progress_path: Path,
    decisions_path: Path,  # Exported from Roboflow Annotate
) -> dict:
    with open(progress_path) as f:
        progress = json.load(f)
    with open(decisions_path) as f:
        decisions = json.load(f)
    
    for decision in decisions:
        img = decision["image"]
        box_id = decision["box_id"]
        action = decision["action"]  # approve/reject/correct/add/uncertain
        
        # Update per-image status
        # Update per-class counts
        # Record audit trail (before → after values)
        pass
    
    return progress
```

**Note:** This script template is not yet implemented. Implementation requires Roboflow export format specification.

---

## 6. Output Files

| File | Purpose |
|------|---------|
| `outputs/reports/pilot_annotations/phase_d4_review_progress.json` | Existing progress report (updated) |
| Future: Roboflow export CSV/JSON | Human review decisions |

**Current progress report state:**
- Images reviewed: 0
- Annotations reviewed: 0
- All 353 annotations pending human review

**No Roboflow modifications made. No annotations changed.**
