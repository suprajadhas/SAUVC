# SAUVC Phase C.1 — Audit Corrections and Evidence Verification

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1 (23 November 2026)  
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Report date:** 2026-12-16  
**Status:** READ-ONLY audit — no modifications made

---

## 1. Object Identity Ambiguities — Resolved

### 1.1 Are `red_ball` / `blue_ball` and `golf_ball` physically different objects?

**UNRESOLVED — Conflicting evidence.**

| Source | Statement |
|--------|-----------|
| Rulebook §2.3 (Target Acquisition) | "Ball: **3.5–4.5 cm diameter, max 200 g in air, team-provided.**" — One ball type, team-provided, no colour specified in rulebook text. |
| Rulebook §2.5 (Comms & Localization) | "**3 coloured flares**: red, yellow, blue. **80 cm tall, ~1.6 cm diameter, golf ball on top of each.**" — Golf ball on flare top. |
| Rulebook Table 6 | "Ball | Team colour | 3.5–4.5 cm | Dropped/retrieved | Yes" — Ball colour is "team colour," not fixed to red or blue. |
| Rulebook Table 6 | "Golf ball | White (standard) | on flare top | Comms & localization | Yes" — Golf ball is explicitly white, on flare top. |

**Conclusion:** The rulebook describes **two physically different balls**:
1. **Team ball** (3.5–4.5 cm, team-provided, "team colour") — used in drum task
2. **Golf ball** (white, standard, on flare top) — used in comms task

However, `red_ball` / `blue_ball` in the six-class schema do not correspond to any rulebook-specified ball colour. The rulebook never specifies red or blue balls. The six-class schema's `red_ball`/`blue_ball` classes require **additional annotation** — colour cannot be derived from the rulebook or dataset metadata.

---

### 1.2 Is the golf ball on top of a flare the same object as the ball used in the drum task?

**NO — Different objects with different roles.**

| Attribute | Drum-task ball | Flare-top golf ball |
|-----------|---------------|---------------------|
| Rulebook source | §2.3 | §2.5 |
| Size | 3.5–4.5 cm | Standard golf ball |
| Colour | Team colour (unspecified) | White (standard) |
| Role | Dropped into drum | On top of flare |
| Dataset category | golf_ball | golf_ball |

**Conclusion:** These are **different objects** sharing only the dataset category name `golf_ball`. The six-class schema's `red_ball`/`blue_ball` refers to the drum-task ball, while `golf_ball` (if added as a separate class) would refer to the flare-top ball.

---

### 1.3 Is `qualification_gate` physically distinct from the navigation gate?

**YES — Physically distinct structure.**

| Attribute | Navigation Gate | Qualification Gate |
|-----------|----------------|--------------------|
| Rulebook source | §2.1 | §4 |
| Size | 150 cm × 150 cm | 150 cm wide, ~100 cm deep |
| Mounting | Standing on pool floor | Hanging from surface |
| Markings | Red/green striped posts | Orange markings on both sides |
| Task | Navigation (mandatory first) | Qualification round |
| Touching penalty | −2 points | Failure (any side) |

**Conclusion:** `qualification_gate` is a **physically distinct structure** with different markings (orange vs red/green), mounting (surface-hanging vs floor-standing), and task role. It cannot be treated as a variant of the navigation gate.

---

### 1.4 Is `top_bar` required as an independent detection class?

**NO — Gate geometry validation should handle it.**

| Consideration | Assessment |
|---------------|------------|
| Rulebook §2.1 | Mentions gate structure but does not specify top bar as a separately detectable object |
| Rulebook Figure 11 | Shows top bar as part of gate structure |
| Detection purpose | Verify gate completeness / clear opening |
| Alternative | Gate geometry validation (posts + opening) can infer top bar presence |
| Six-class schema impact | Top bar is NOT one of the six target classes |

**Recommendation:** Do **not** add `top_bar` as a detector class. Gate completeness should be verified through geometry validation (left post + right post + clear opening between them). Top bar, if annotated, should be treated as auxiliary/geometric feature, not a detector class.

---

### 1.5 Does surfacing require detecting the complete frame, blue markers, or both?

**BOTH — Frame AND blue markers.**

| Element | Rulebook source | Requirement |
|---------|----------------|-------------|
| Surfacing Square frame | §2.6 | "200 × 200 cm PVC frame floating on surface" |
| Blue markers | §2.6 | "blue markers hanging ~30 cm below frame" |
| Bonus condition | §2.6 | "Must surface inside square without touching any side for the bonus" |

**Conclusion:** Both the **frame** and the **blue markers** must be detected. The frame defines the boundary; the blue markers hang below and help identify the square visually. A `surfacing_square` detector class should encompass both elements as a single object class.

---

### 1.6 Gate-left and gate-right identity relative to AUV approach direction

**UNRESOLVED — Rulebook does not document AUV approach direction.**

| Aspect | Rulebook evidence |
|--------|-------------------|
| Left post | §2.1: "Left (port) post: red and black striped" |
| Right post | §2.1: "Right (starboard) post: green and black striped" |
| Approach direction | Not specified in rulebook |
| Image-screen position | Not a valid proxy for port/starboard identity |

**Conclusion:** Gate-left = port post = red+black stripes. Gate-right = starboard post = green+black stripes. **Identity must be verified by stripe pattern and physical orientation, NOT by image-screen position.** The rulebook does not document the AUV's approach direction relative to the gate, so left/right identity must be determined from the actual gate geometry visible in each image.

---

### 1.7 Red drum with pinger — visually `red_drum`, pinger detected acoustically

**CONFIRMED.**

| Aspect | Evidence |
|--------|----------|
| Red drum with pinger | §2.3: "One red drum (random) contains an acoustic pinger" |
| Pinger type | §2.3: "Pinger: RJE International ULB-362B, 45 kHz" |
| Pinger detection | §7, §8: Acoustic (45 kHz hydrophone), NOT visual |
| Drum visual appearance | §2.3: "Drum: 60 cm diameter, 30 cm depth" — red drum is red |
| Scoring | §2.3: "Ball in red drum with pinger: 50 points" |

**Conclusion:** `red_drum` remains the visual class for all red drums including the one with a pinger. Pinger presence is **separately detected acoustically** via hydrophone (45 kHz) and is **not** a visual class. The mission controller combines visual `red_drum` detection with acoustic pinger confirmation to claim 50 points.

---

## 2. Dataset Statistics and Mapping Reconciliation

### 2.1 Native Annotation Counts — Type of Count

From `docs/dataset_report.md` Section 6 and `docs/final_report_and_approval.md` Section 1:

| Category | Count | Count Type | Source |
|----------|-------|------------|--------|
| gate | 2,736 | Bounding-box annotations | metadata.jsonl records |
| drum | 10,278 | Bounding-box annotations | metadata.jsonl records |
| flare | 3,069 | Bounding-box annotations | metadata.jsonl records |
| golf_ball | 2,997 | Bounding-box annotations | metadata.jsonl records |
| marker | 387 | Bounding-box annotations | metadata.jsonl records |
| pinger | 180 | Bounding-box annotations | metadata.jsonl records |
| **Total** | **19,647** | **Bounding-box annotations** | metadata.jsonl |

**Confirmation:** These are **bounding-box annotation counts**, not object-instance counts or metadata records. Each count represents one annotated bounding box in the COCO-compatible `annotations.json`.

---

### 2.2 Zero Directly Reusable Annotations — Clarification

**Statement:** "Zero of 19,647 native annotations are directly reusable for the six target classes."

**Clarification — This is correct but requires nuance:**

| Annotation Type | Count | Reusable for Six Classes? | Reason |
|-----------------|-------|---------------------------|--------|
| gate → gate_left/gate_right | 2,736 | **No** | Full gate bbox cannot be auto-split into left/right posts; no colour info |
| drum → red_drum/blue_drum | 10,278 | **Partially** | Drum colour NOT in metadata.jsonl; colour only in per-image JSON (requires join) |
| golf_ball → red_ball/blue_ball | 2,997 | **No** | No colour info anywhere in metadata |
| flare (any) | 3,069 | **No** | Not a target class |
| marker | 387 | **No** | Not a target class |
| pinger | 180 | **No** | Not a target class; acoustic only |
| **Directly reusable** | **0** | — | No annotation maps directly to a target class without additional verification |

**Why drums are not directly reusable:** Drum colour is NOT in `metadata.jsonl`. It exists only in per-image metadata JSON files (`world_instances[].color`), which requires a separate download and join step. Even then, metadata colour is a **candidate label only** — must be visually verified before assignment.

---

### 2.3 Annotation Category Classification

| Category | Count | Disposition |
|----------|-------|-------------|
| Directly reusable bounding boxes (target classes) | **0** | No native target-class annotations exist |
| Boxes requiring class remapping | **0** | No automatic mapping permitted (per master prompt) |
| Boxes requiring visual colour verification | ~13,263 | Golf balls (2,997) + drums (~10,278) |
| Objects requiring manual annotation (gate component split) | 2,736 | All gate objects need separate left/right post bboxes |
| Metadata-only objects without usable boxes | 0 | All native categories have boxes; colour info is separate |
| Non-target annotations (preserve, do not map) | 3,636 | flare (3,069) + marker (387) + pinger (180) |

**Key finding:** The statement "zero directly reusable" is accurate because even drum colour metadata requires a join step and visual verification — no annotation can be used as-is for a target class.

---

### 2.4 Metadata Reliability

| Metadata Field | Reliability | Verification Required |
|----------------|-------------|----------------------|
| `metadata.jsonl` category_id | 100% (verified on 3,601 samples) | No |
| `metadata.jsonl` object_id → per-image JSON match | 100% (verified on 3,601 samples) | No |
| `world_instances[].color` (drum colour) | Available for all cached drums (8,643 red, 2,881 blue) | Yes — visual confirmation recommended |
| `world_instances[].color` (gate colour) | Always None | N/A — no colour info |
| `world_instances[].color` (golf_ball colour) | Always None | N/A — no colour info |
| Bounding box validity | 100% within image bounds (sampled) | Yes — technical validation passed |

**Conclusion:** Object ID matching between `metadata.jsonl` and per-image JSON is **100% reliable**. Drum colour metadata is **available but candidate-only** — visual verification required.

---

## 3. 70-Image Pilot Verification

### 3.1 File Counts

| Location | File Count | Notes |
|----------|------------|-------|
| `outputs/reports/pilot_images/` | 70 PNG images | All present |
| `outputs/annotated_pilot/images/` | 70 PNG images | All present |
| `outputs/pilot_yolo_export/images/` | 70 (train:26, val:18, test:26) | All present |
| `outputs/pilot_yolo_export/labels/` | 70 txt files (including 12 empty) | All present |
| `outputs/reports/pilot_annotations/labels/` | 58 txt files | Non-negative images only |
| `outputs/reports/pilot_annotations/proposed_labels/` | 58 txt files | Non-negative images only |
| Empty labels (negative images) | 12 | Correctly empty |

**Verification:** 70 images, 70 label files (including 12 empty negatives), 0 mismatches. Every image has its corresponding label file.

### 3.2 Per-Class Annotation Counts

| Class | ID | Count | Source |
|-------|----|-------|--------|
| red_ball | 0 | 44 | HSV colour analysis (uncertain) |
| blue_ball | 1 | 13 | HSV colour analysis (uncertain) |
| gate_left | 2 | 45 | Gate split approximation |
| gate_right | 3 | 45 | Gate split approximation |
| red_drum | 4 | 154 | Metadata colour |
| blue_drum | 5 | 52 | Metadata colour |
| **Total** | | **353** | |

**All 353 proposals are still present** and unverified (review_status: "pending").

### 3.3 Gate Boxes — Full Gates or Individual Posts?

**Individual posts approximated from full gate bboxes.**

Evidence from `auto_proposals/layout_000__layout_000_view_02__light_0_haze_0.txt`:
- Line 2: `2 0.445052 0.501667 0.040104 0.088333` — gate_left
- Line 3: `3 0.485417 0.501667 0.040625 0.088333` — gate_right

These are **approximations** — the full gate bbox was split at screen center. Neither post has been verified for actual stripe pattern (red+black vs green+black). Human review required.

### 3.4 New Proposed Object Classes in Pilot Images

**Not yet annotated.** The pilot images may contain flares, golf balls, qualification gates, etc., but these were **not annotated** in the pilot (only the six target classes were annotated). New class annotation requires human review of the pilot images.

---

## 4. Corrected Schema Proposal

### Preserved Six Classes (IDs Fixed)

| ID | Class | Visual Definition | BBox Criteria | Colour Verification | Rulebook Ref |
|----|-------|-------------------|---------------|---------------------|--------------|
| 0 | red_ball | Team ball dropped in drum | Small circular bbox | Visual: red vs blue | §2.3 |
| 1 | blue_ball | Team ball dropped in drum | Small circular bbox | Visual: red vs blue | §2.3 |
| 2 | gate_left | Left post of navigation gate | Vertical post bbox | Red+black alternating stripes | §2.1, Fig 11 |
| 3 | gate_right | Right post of navigation gate | Vertical post bbox | Green+black alternating stripes | §2.1, Fig 11 |
| 4 | red_drum | Red drum on target mat | Cylindrical object bbox | Metadata + visual: red | §2.3 |
| 5 | blue_drum | Blue drum on target mat | Cylindrical object bbox | Metadata + visual: blue | §2.3 |

### Proposed Additional Detector Classes (IDs TBD)

| Class | Visual Definition | BBox Criteria | Colour Verification | Rulebook Ref | Dataset Availability | Manual Annotation? |
|-------|-------------------|---------------|---------------------|--------------|---------------------|-------------------|
| orange_flare | Orange cylindrical flare, 150 cm tall | Full object bbox | Orange HSV | §2.2 | flare (object_id) | Yes |
| red_flare | Red flare, 80 cm tall | Full object bbox | Red HSV | §2.5 | flare (object_id) | Yes |
| yellow_flare | Yellow flare, 80 cm tall | Full object bbox | Yellow HSV | §2.5 | flare (object_id) | Yes |
| blue_flare | Blue flare, 80 cm tall | Full object bbox | Blue HSV | §2.5 | flare (object_id) | Yes |
| golf_ball | White ball on flare top | Small circular bbox | White HSV | §2.5 | golf_ball | Yes |
| surfacing_square | 200×200 cm PVC frame with blue markers | Large frame bbox | Blue markers | §2.6 | Not native | Yes |
| qualification_gate | Orange-marked gate, surface-hanging | Full gate bbox | Orange markings | §4 | Not native | Yes |

### NOT Detector Classes (Geometric Features / Acoustic / Mission States)

| Item | Category | Reason |
|------|----------|--------|
| top_bar | Geometric feature | Part of gate geometry, not separate object |
| pinger | Acoustic detection | 45 kHz hydrophone, not visual |
| gate completeness | Geometric validation | Derived from left/right posts + opening |
| kill switch | Hardware state | Not camera-detectable as primary |
| depth/IMU | Sensor data | Not camera-detectable |
| ball drop/release | Mechanical actuator | Not camera-detectable as primary |
| flare bump sequence | Mission controller state | Derived from detection + contact |

**Recommendation:** Do **not** add `top_bar` as a detector class. Gate completeness should be validated through geometry (two posts + clear opening). Top bar is an auxiliary geometric feature.

---

## 5. Unresolved Questions and Risks

| # | Question | Risk Level | Impact |
|---|----------|------------|--------|
| 1 | Ball colour (red_ball/blue_ball) not specified in rulebook | High | Six-class schema includes classes with no rulebook basis |
| 2 | AUV approach direction not documented | Medium | Gate left/right identity cannot be determined from rulebook alone |
| 3 | Gate top bar detection not specified | Low | Optional auxiliary class |
| 4 | Dataset colour metadata requires join + visual verification | High | Additional annotation workload |
| 5 | Qualification gate and surfacing square not in dataset | High | Requires entirely new annotation |
| 6 | Pilot annotations are unverified (HSV approximations) | High | 353 proposals need human review before training |

---

## 6. Recommended Roboflow Migration Plan

| Phase | Action | Approval Required |
|-------|--------|-------------------|
| 1 | Complete human review of 70 pilot images (approve/reject/correct 353 annotations) | Yes |
| 2 | Export reviewed pilot labels as YOLO format | Yes |
| 3 | Propose expanded class schema to existing `sauvc-2027-six-class` project | Yes (schema change) |
| 4 | Add new classes (orange_flare, flares R/Y/B, golf_ball, surfacing_square, qualification_gate) | Yes |
| 5 | Download selective remaining images from Hugging Face (not full 38 GB) | Yes |
| 6 | Annotate remaining images batch by batch | Yes |
| 7 | Technical validation (bbox validity, class ID range, split integrity) | Yes |
| 8 | Create dataset version only after all human annotation complete and approved | Yes |

---

## 7. Annotation Workflow for Complete Dataset

```
Phase 1: Pilot Review (70 images)
  → Human review all 353 annotations in Roboflow Annotate
  → Approve/reject/correct each annotation
  → Export reviewed YOLO labels

Phase 2: Schema Expansion
  → Add new classes to Roboflow project
  → Verify class names match rulebook §2.1-2.6

Phase 3: Remaining Dataset (~4,430 images)
  → Download selective images from Hugging Face
  → Batch annotation: drums, gates, balls, flares, square, qualification gate
  → Human review of uncertain annotations

Phase 4: Quality Assurance
  → Technical validation (bbox, class ID, split integrity)
  → Duplicate detection
  → Export YOLO dataset.yaml

Phase 5: Training Preparation
  → Verify class ID mapping between local configs and Roboflow export
  → Create dataset version (after approval)
  → Begin training (Phase 8)
```

---

**All restrictions honored:** Read-only audit only, no schema modifications, no Roboflow changes, no annotation edits, no uploads/downloads beyond existing 70 images, no training, no version creation.

**STOPPED** — Awaiting explicit approval on the corrected schema proposal before any migration or annotation work proceeds.
