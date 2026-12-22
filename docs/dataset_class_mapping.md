# SAUVC 2027 — Dataset Class Mapping

**Source:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Inspection basis:** metadata.jsonl (4,500 records), README.md, per-image metadata JSON (3 samples)  
**Six-class schema:** Fixed, unchanged (IDs 0–5)

---

## 1. Six-Class Schema (Fixed)

| ID | Class | Source category | Reuse basis |
|----|-------|-----------------|-------------|
| 0 | red_ball | golf_ball | Visual colour verification required |
| 1 | blue_ball | golf_ball | Visual colour verification required |
| 2 | gate_left | gate | Component-level annotation required (left post) |
| 3 | gate_right | gate | Component-level annotation required (right post) |
| 4 | red_drum | drum | Metadata colour + visual verification |
| 5 | blue_drum | drum | Metadata colour + visual verification |

**Constraint:** Class IDs and names are fixed. No renaming or changes without explicit approval.

---

## 2. Native Category → Target Class Mapping Status

| Native category | Annotation count | Colour info in metadata.jsonl? | Colour info in per-image JSON? | Mappable to target class? | Mapping method |
|-----------------|-----------------|-------------------------------|-------------------------------|--------------------------|----------------|
| gate | 2,736 | No | No (colour=None) | No — gate_left/gate_right | Component-level annotation required |
| drum | 10,278 | No | Yes (world_instances[].color) | Partially — red_drum/blue_drum | Metadata colour + visual verification |
| flare | 3,069 | No | Yes (flare_red/blue/yellow) | No — not a target class | Preserve as-is, not mapped |
| golf_ball | 2,997 | No | No (colour=None) | No — red_ball/blue_ball | Visual colour verification required |
| marker | 387 | No | Yes | No — not a target class | Preserve as-is, not mapped |
| pinger | 180 | No | Yes | No — not a target class | Preserve as-is, not mapped |

**Key finding:** The dataset does NOT natively contain red_ball, blue_ball, gate_left, gate_right, red_drum, or blue_drum as separate category IDs. All six target classes require either metadata colour join or additional annotation.

---

## 3. Reusable Annotations (Verified Counts)

### Source: metadata.jsonl analysis (4,500 records, 19,647 annotations)

| Native category | Count | Reusable without colour? | Reusable with colour metadata? | Requires new annotation? |
|-----------------|-------|-------------------------|-------------------------------|--------------------------|
| gate | 2,736 | No (component split needed) | No | 2,736 (component-level) |
| drum | 10,278 | No | Partially (sample: 12/19,647 across 3 files) | ~10,266 (estimate) |
| golf_ball | 2,997 | No | No | 2,997 (visual colour) |
| flare | 3,069 | Yes (preserve) | N/A | 0 |
| marker | 387 | Yes (preserve) | N/A | 0 |
| pinger | 180 | Yes (preserve) | N/A | 0 |

**Verified reusable count:** 0 annotations can be directly mapped to a target class without additional verification or annotation.

**Why zero:**
- gate: single object, no left/right component separation, no colour
- drum: colour NOT in metadata.jsonl; colour only in per-image JSON (sampled 3 files, found 12 total with colour)
- golf_ball: no colour information anywhere

---

## 4. Gate Component Separation Rules

**Prohibited:**
- Directly renaming a full `gate` bounding box to `gate_left` or `gate_right`
- Automatically splitting one gate bbox into two post bboxes without visual verification

**Required:**
- Create separate bounding boxes for left post and right post
- Left post → `gate_left` (ID 2)
- Right post → `gate_right` (ID 3)
- Verify stripe pattern: left = red+black alternating, right = green+black alternating
- Top bar: auxiliary annotation class (optional, NOT in six-class schema)

**Top bar decision:** Investigate whether top bar should be an auxiliary class. It is NOT one of the six target classes but may be useful for gate completeness verification.

---

## 5. Drum Colour Mapping Rules

**Source of colour:** per-image metadata JSON files (`metadata/<sample_id>.json`), field `world_instances[].color`

**Rules:**
- Metadata colour is a candidate label only
- Must be reliably matched to the correct image object (by instance_id/object_id)
- Must be visually verified before final assignment
- Verified red drum → `red_drum` (ID 4)
- Verified blue drum → `blue_drum` (ID 5)
- Uncertain cases → manual review, not auto-assigned

**Sampled evidence (3 metadata JSON files):**
- layout_000__layout_000_view_02__light_0_haze_0.json: drum_1=blue, drum_2=red, drum_3=red, drum_4=red
- Colours available in `world_instances[].color` and `semantic_class` (e.g., "drum_red", "drum_blue")

---

## 6. Non-Target Categories (Preserve, Do Not Map)

| Category | Count | Action |
|----------|-------|--------|
| flare | 3,069 | Preserve as-is, not a target class |
| marker | 387 | Preserve as-is, not a target class |
| pinger | 180 | Preserve as-is, not a target class |

**Negative images:** 900 explicit negative images preserved, no target labels fabricated.

---

## 7. Files That Must Not Change

- Original `annotations.json` (v2) — read-only
- Original `annotations/v3/annotations.json` — read-only
- Original `metadata.jsonl` — read-only
- Original image files — read-only
- Layout-based train/val/test splits — preserved

---

## 8. Summary Table

| Item | Verified count | Estimate | Basis |
|------|---------------|----------|-------|
| Total native annotations | 19,647 | — | metadata.jsonl |
| Directly reusable target annotations | 0 | — | No colour/component separation natively |
| Drum annotations with colour metadata | 12 | ~10,266 | 3 sampled metadata JSON files |
| Gate objects needing component split | 2,736 | — | All gate objects |
| Golf balls needing colour verification | 2,997 | — | All golf_ball objects |
| Non-target annotations preserved | 3,636 | — | flare+marker+pinger |
| Negative images preserved | 900 | — | metadata.jsonl |
