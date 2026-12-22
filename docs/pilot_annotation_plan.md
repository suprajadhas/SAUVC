# SAUVC 2027 — Pilot Annotation Plan

**Objective:** Select a representative pilot batch of 50–100 images for annotation testing before committing to the estimated 247-hour workload.  
**Constraint:** Do not download pilot images yet. Plan only.  
**Source:** metadata.jsonl (4,500 records) + cached metadata JSON (3,601 files)

---

## 1. Pilot Batch Size

| Parameter | Value |
|-----------|-------|
| Target images | 75 (within 50–100 range) |
| Layouts covered | 6 |
| Splits covered | train, val, test |
| Images per layout | ~12–13 |

---

## 2. Layout Selection

Selected 6 layouts (2 per split) from cached metadata (layouts 000–039):

| Split | Layout | Rationale |
|-------|--------|-----------|
| Train | layout_000 | First training layout, full variant coverage |
| Train | layout_010 | Mid-training layout, different arena geometry |
| Val | layout_003 | First validation layout |
| Val | layout_013 | Mid-validation layout |
| Test | layout_004 | First test layout |
| Test | layout_014 | Mid-test layout |

**Layout/split integrity:** All selected layouts are fully cached (3,601 files cover layouts 000–039). No leakage between splits.

---

## 3. Variant Selection (Lighting × Visibility)

Each layout has 9 variants: light_0-2 × haze_0-2 (3 lighting × 3 haze = 9). Visibility settings: 80m, 50m, 15m.

Selected variants per layout (4 of 9):

| Variant | Lighting | Visibility | Purpose |
|---------|----------|------------|---------|
| light_0_haze_0 | light_0 | 80 m | Clear water, baseline |
| light_1_haze_1 | light_1 | 50 m | Moderate conditions |
| light_2_haze_2 | light_2 | 15 m | Stress condition, low visibility |
| light_0_haze_2 | light_0 | 15 m | Low visibility, different lighting |

---

## 4. Object-Type Distribution per Layout

Per layout (12–13 images), selected to cover all object types:

| Image type | Count per layout | Selection criteria |
|------------|-----------------|-------------------|
| Gate images | 3 | Images with `gate` in world_instances, visible=True |
| Drum images | 3 | Images with `drum` in world_instances, mix of red/blue |
| Golf ball images | 3 | Images with `golf_ball` in world_instances, visible=True |
| Negative images | 2 | Images with `negative: true` |
| Mixed/misc | 1–2 | Images with multiple object types or flares/markers |
| **Total per layout** | **12–13** | |

**Total pilot:** 6 layouts × 12–13 = **72–78 images**

---

## 5. Specific Image Selection Rules

### Gate images
- Select images where `gate` category exists in world_instances with `visible: true`
- Prefer images where gate is centrally located (good for alignment testing)
- Include at least one gate image per visibility condition (80m, 50m, 15m)

### Drum images
- Select images where `drum` category exists with `visible: true`
- Mix of red and blue drums (colour available in metadata)
- Include images with multiple drums (typical target zone has 4 drums)

### Golf ball images
- Select images where `golf_ball` category exists with `visible: true`
- Golf balls appear on flare tops (flare_golf_ball relationship via owning_flare_id)

### Negative images
- Select images where `negative: true`
- Verify no objects in world_instances with `visible: true`

### Mixed images
- Images with multiple object types (e.g., gate + drum + flare)
- Useful for testing multi-object detection

---

## 6. Pilot Batch Summary Table

| Split | Layout | Gate | Drum | Golf ball | Negative | Mixed | Total |
|-------|--------|------|------|-----------|----------|-------|-------|
| Train | layout_000 | 3 | 3 | 3 | 2 | 1 | 12 |
| Train | layout_010 | 3 | 3 | 3 | 2 | 1 | 12 |
| Val | layout_003 | 3 | 3 | 3 | 2 | 1 | 12 |
| Val | layout_013 | 3 | 3 | 3 | 2 | 1 | 12 |
| Test | layout_004 | 3 | 3 | 3 | 2 | 2 | 13 |
| Test | layout_014 | 3 | 3 | 3 | 2 | 2 | 13 |
| **Total** | **6** | **18** | **18** | **18** | **12** | **9** | **75** |

---

## 7. Variant Coverage per Layout

| Layout | light_0_haze_0 | light_1_haze_1 | light_2_haze_2 | light_0_haze_2 |
|--------|---------------|---------------|---------------|---------------|
| layout_000 | 3 images | 3 images | 3 images | 3 images |
| layout_010 | 3 images | 3 images | 3 images | 3 images |
| layout_003 | 3 images | 3 images | 3 images | 3 images |
| layout_013 | 3 images | 3 images | 3 images | 3 images |
| layout_004 | 4 images | 3 images | 3 images | 3 images |
| layout_014 | 4 images | 3 images | 3 images | 3 images |

---

## 8. What the Pilot Will Test

| Test | Purpose |
|------|---------|
| Drum colour from metadata | Verify metadata colour matches visual appearance |
| Golf ball colour verification | Measure time and difficulty of visual colour assignment |
| Gate component splitting | Measure time to create separate left/right post bboxes |
| Negative image handling | Verify no false labels on empty frames |
| Multi-object scenes | Test annotation efficiency with multiple objects |
| Low visibility (15m) | Assess annotation difficulty under stress conditions |
| Split integrity | Confirm train/val/test layout separation |

---

## 9. Deliverables from Pilot

1. **Annotated pilot dataset** (75 images, YOLO format, six-class labels)
2. **Actual time measurements** per image and per object
3. **Colour verification error rate** (metadata vs visual)
4. **Gate component splitting success rate**
5. **Revised workload estimate** based on pilot observations
6. **Go/no-go recommendation** for full annotation

---

## 10. Restrictions

- Do not download pilot images yet (plan only)
- Do not connect Roboflow
- Do not create a project or upload images
- Do not modify original annotations
- Preserve original train/val/test and layout assignments
- Do not fabricate labels
