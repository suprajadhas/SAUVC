# SAUVC 2027 — Roboflow Annotation Workflow

**Status:** Workflow plan only. No annotation performed, no project created, no upload done.

---

## 1. Workflow Overview

```
Local annotation (dataset_tools) → Export YOLO → Upload to Roboflow (pending approval)
     ↓
Roboflow assisted annotation (suggestions only)
     ↓
Human verification (required for all labels)
     ↓
Export validated dataset (YOLO format)
```

---

## 2. Step-by-Step Workflow

### Step 1: Local Annotation Preparation (No Roboflow upload)

| Action | Tool | Output |
|--------|------|--------|
| Load metadata.jsonl | inspect_dataset.py | Annotation records |
| Validate bboxes/classes | validate_annotations.py | Validation report |
| Map classes (no auto-mapping) | map_classes.py | Mapping report |
| Convert to YOLO format | convert_annotations.py | YOLO .txt labels |
| Prepare splits | prepare_dataset.py | Train/val/test directories |
| Generate reports | generate_reports.py | Quality reports |

### Step 2: Colour Verification

| Object type | Verification method | Decision |
|-------------|-------------------|----------|
| Golf ball | Visual inspect each bbox | red_ball / blue_ball / uncertain |
| Drum | Metadata colour + visual inspect | red_drum / blue_drum / uncertain |
| Gate post | Visual inspect + stripe pattern | gate_left / gate_right / uncertain |

**Rule:** Uncertain colours → manual review queue, not auto-assigned.

### Step 3: Gate Component Annotation

| Action | Detail |
|--------|--------|
| Load gate bbox and image | From metadata.jsonl + image |
| Create left post bbox | Separate from full gate bbox |
| Create right post bbox | Separate from full gate bbox |
| Verify left post stripes | Red + black alternating |
| Verify right post stripes | Green + black alternating |
| Optional: top bar | Auxiliary class, not in six-class schema |

**Prohibited:** Renaming full gate bbox to gate_left or gate_right.

### Step 4: Assisted Annotation (Roboflow, if available)

| Principle | Rule |
|-----------|------|
| Model suggestions only | SAM masks / predictions are suggestions, not ground truth |
| Human verification required | Every assisted label must be reviewed |
| No automatic acceptance | No label accepted without human confirmation |

### Step 5: Manual Review Queue

| Queue | Contents |
|-------|----------|
| Uncertain colour | Balls/drums where colour cannot be determined |
| Occluded objects | Partially hidden objects |
| Low confidence | Model suggestions below confidence threshold |
| Gate components | Posts needing visual stripe verification |

---

## 3. Tracking and Status

| Status | Definition | Action |
|--------|------------|--------|
| Accepted | Verified and mapped to target class | Include in export |
| Rejected | Invalid bbox, wrong class, duplicate | Exclude from export |
| Uncertain | Colour/class uncertain | Manual review required |
| Newly created | Gate post bboxes, etc. | Include after verification |

---

## 4. Split Integrity Rules

| Rule | Enforcement |
|------|-------------|
| Layout-based splits | Every view/state/variant of a layout stays in one split |
| No data leakage | Train/val/test layouts are disjoint |
| Negative images preserved | 900 negative images kept in appropriate split |
| Original splits maintained | train 2,700 / val 900 / test 900 |

---

## 5. What Not to Do

| Prohibited action | Reason |
|-------------------|--------|
| Auto-assign uncertain colours | Violates no-fabrication rule |
| Rename gate to gate_left/gate_right | Component split required |
| Upload to Roboflow without approval | Restriction |
| Create public project | Restriction |
| Create paid subscription | Restriction |
| Modify original annotations | Source dataset unchanged |
| Fabricate labels | No fabrication rule |
| Treat model output as ground truth | Human verification required |

---

## 6. Exit Criteria (Before Export)

- All six-class IDs correct (0–5)
- All bbox coordinates valid (within image bounds)
- No missing labels for verified objects
- No duplicate images
- No incorrect class mappings
- No uncertain colour labels unresolved
- Gate components separated (left_post / right_post)
- Split integrity verified
- Negative images preserved

**STOP:** No export, upload, or annotation without explicit approval.
