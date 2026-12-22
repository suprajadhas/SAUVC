# SAUVC 2027 — Annotation Strategy

**Objective:** Reuse existing annotations wherever possible; create additional annotations only where six-class labels are missing.  
**Constraint:** Do not annotate the entire dataset from scratch.  
**Schema:** Six fixed classes (red_ball=0, blue_ball=1, gate_left=2, gate_right=3, red_drum=4, blue_drum=5).

---

## 1. Reuse Principles

| Principle | Rule |
|-----------|------|
| No fabrication | Do not invent labels or bounding boxes |
| No automatic colour assignment | Uncertain colours → manual review |
| No gate auto-splitting | Full gate bbox → not renamed to gate_left/right |
| Preserve originals | Original annotations and source dataset unchanged |
| Preserve splits | Layout-based train/val/test splits maintained |
| Preserve negatives | 900 negative images kept, no labels fabricated |
| Human verification | SAM masks and model predictions not ground truth without human review |

---

## 2. Per-Category Reuse Strategy

### 2.1 Golf Balls → red_ball / blue_ball

| Step | Action |
|------|--------|
| 1 | Import existing `golf_ball` bounding boxes |
| 2 | Visually verify each ball's colour (red vs blue) |
| 3 | Verified red → `red_ball` (ID 0) |
| 4 | Verified blue → `blue_ball` (ID 1) |
| 5 | Uncertain colour → manual review queue |
| 6 | Do not assign uncertain colours automatically |

**Source count:** 2,997 golf_ball annotations  
**Reusable without colour verification:** 0  
**Requires colour verification:** 2,997

### 2.2 Gates → gate_left / gate_right

| Step | Action |
|------|--------|
| 1 | Import existing `gate` bounding boxes and images |
| 2 | Do NOT rename full gate bbox to gate_left or gate_right |
| 3 | Create separate bounding box for left post → `gate_left` (ID 2) |
| 4 | Create separate bounding box for right post → `gate_right` (ID 3) |
| 5 | Verify left post: red + black alternating stripes |
| 6 | Verify right post: green + black alternating stripes |
| 7 | Investigate top bar as auxiliary class (not in six-class schema) |

**Source count:** 2,736 gate annotations  
**Reusable as-is:** 0 (component split required)  
**Requires component annotation:** 2,736

### 2.3 Drums → red_drum / blue_drum

| Step | Action |
|------|--------|
| 1 | Inspect all available metadata JSON files for colour |
| 2 | Use metadata `world_instances[].color` as candidate label only |
| 3 | Match colour to correct image object by instance_id/object_id |
| 4 | Visually verify drum colour |
| 5 | Verified red → `red_drum` (ID 4) |
| 6 | Verified blue → `blue_drum` (ID 5) |
| 7 | Uncertain → manual review |

**Source count:** 10,278 drum annotations  
**Reusable with metadata colour:** Partially (sampled: 12/19,647 across 3 files)  
**Requires visual verification:** ~10,266 (estimate)

### 2.3 Non-Target Categories (Preserve)

| Category | Count | Action |
|----------|-------|--------|
| flare | 3,069 | Preserve as-is |
| marker | 387 | Preserve as-is |
| pinger | 180 | Preserve as-is |

### 2.4 Negative Images

| Item | Count | Action |
|------|-------|--------|
| Negative images | 900 | Preserve, no labels fabricated |

---

## 3. Annotation Workflow Stages

### Stage 1: Import (No upload yet)
- Load metadata.jsonl annotations into local validation tool
- Validate bbox correctness (within image bounds, positive dimensions)
- Validate class names against native categories

### Stage 2: Colour Verification (Balls and Drums)
- For each golf_ball: visually verify red vs blue
- For each drum: check metadata colour candidate, then visually verify
- Record verification decision (accepted/rejected/uncertain)

### Stage 3: Gate Component Annotation
- For each gate: create left_post and right_post bounding boxes
- Verify stripe patterns
- Optional: annotate top bar as auxiliary class

### Stage 4: Manual Review
- Uncertain colour objects → manual review
- Occluded objects → manual review
- Low-confidence model suggestions → human verification only

### Stage 5: Export Preparation
- Validate six-class IDs
- Validate bbox coordinates
- Check split integrity
- Prepare for YOLO format export (not yet exported)

---

## 4. Tracking Categories

| Category | Definition |
|----------|------------|
| Accepted | Annotation verified and mapped to target class |
| Rejected | Annotation invalid (wrong bbox, wrong class, duplicate) |
| Uncertain | Colour or class uncertain, needs manual review |
| Newly created | New bounding box created (gate posts, etc.) |

---

## 5. Constraints

- Do not download the complete 38 GB dataset
- Do not upload images to Roboflow yet
- Do not modify original annotations
- Do not fabricate labels
- SAM masks and model predictions are suggestions only, not ground truth
