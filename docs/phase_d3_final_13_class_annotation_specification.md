# SAUVC Phase D.3 — Final 13-Class Annotation Specification

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Report date:** 2026-12-16  
**Status:** DOCUMENTATION ONLY — no Roboflow modifications, no annotation changes

---

## 1. Preserved Six Classes (IDs Fixed)

| ID | Class | Object Qualifies | Visual ID Criteria | BBox Rules | Partially Visible / Occluded | Difficult Lighting / Blur / Visibility | Similar-Object Confusion | Negative Examples | Mark Uncertain When |
|----|-------|------------------|-------------------|------------|------------------------------|----------------------------------------|------------------------|-------------------|---------------------|
| 0 | red_ball | Team ball used in drum task (3.5–4.5 cm) | Spherical, red colour | Tight around visible ball surface | Box around visible portion only; do not include occluded area | Increase contrast; do not guess colour | Orange/red drum at distance; red flare | Blue drum, blue ball, orange flare | Colour not clearly red; too small to resolve |
| 1 | blue_ball | Team ball used in drum task (3.5–4.5 cm) | Spherical, blue colour | Tight around visible ball surface | Box around visible portion only | Increase contrast; do not guess colour | Blue drum at distance; blue flare | Red drum, red ball, yellow flare | Colour not clearly blue; too small to resolve |
| 2 | gate_left | Left post of navigation gate (port side) | Vertical post, red+black alternating stripes | Box around post surface including stripes | Box around visible stripe portion | Verify stripe colour under blur | Gate_right post; orange_flare post | Full gate box without post separation | Stripe pattern not clearly red+black |
| 3 | gate_right | Right post of navigation gate (starboard side) | Vertical post, green+black alternating stripes | Box around post surface including stripes | Box around visible stripe portion | Verify stripe colour under blur | Gate_left post; blue_flare post | Full gate box without post separation | Stripe pattern not clearly green+black |
| 4 | red_drum | Red drum on target mat (60 cm diameter, 30 cm depth) | Cylindrical object, red colour | Tight around drum body; include visible rim | Box around visible drum surface | Verify colour under water haze | Blue drum; orange_flare | Any non-cylindrical red object | Colour not clearly red; partially occluded beyond recognition |
| 5 | blue_drum | Blue drum on target mat (60 cm diameter, 30 cm depth) | Cylindrical object, blue colour | Tight around drum body; include visible rim | Box around visible drum surface | Verify colour under water haze | Red drum; blue_flare | Any non-cylindrical blue object | Colour not clearly blue; partially occluded beyond recognition |

**Rulebook references:** §2.1 (gate), §2.3 (drums, ball), Figure 11 (gate markings)

---

## 2. Proposed Seven Additional Classes (IDs TBD — Not Yet Assigned)

| Proposed ID | Class | Object Qualifies | Visual ID Criteria | BBox Rules | Partially Visible / Occluded | Difficult Lighting / Blur / Visibility | Similar-Object Confusion | Negative Examples | Mark Uncertain When |
|-------------|-------|------------------|-------------------|------------|------------------------------|----------------------------------------|------------------------|-------------------|---------------------|
| 6 | orange_flare | Orange cylindrical flare obstacle (150 cm tall) | Cylindrical, orange colour | Full object height and width | Box around visible flare body | Orange may look red under haze | red_flare; red_drum | Red flare; red drum | Colour not clearly orange vs red |
| 7 | red_flare | Red flare (80 cm tall, ~1.6 cm diameter, golf ball on top) | Cylindrical, red colour | Full object including golf ball top | Box around visible flare body | Red may look orange under haze | orange_flare; red_drum | Orange flare; red drum | Colour not clearly red vs orange; golf ball not visible |
| 8 | yellow_flare | Yellow flare (80 cm tall, ~1.6 cm diameter, golf ball on top) | Cylindrical, yellow colour | Full object including golf ball top | Box around visible flare body | Yellow may look green/white under haze | blue_flare; white golf ball | Blue flare; golf ball alone | Colour not clearly yellow |
| 9 | blue_flare | Blue flare (80 cm tall, ~1.6 cm diameter, golf ball on top) | Cylindrical, blue colour | Full object including golf ball top | Box around visible flare body | Blue may look black under haze | blue_drum; gate_right post | Blue drum; gate right post | Colour not clearly blue |
| 10 | golf_ball | White golf ball on flare top (standard golf ball) | Small spherical, white | Tight around ball surface only | Box around visible ball surface | White may look grey under haze | red_ball; blue_ball | Ball alone (not on flare) | Colour not clearly white; on flare not confirmed |
| 11 | surfacing_square | 200×200 cm PVC frame floating on surface with blue markers below | Large square frame, blue markers hanging ~30 cm below | Full frame including marker area | Box around visible frame portion | Frame edges may blur with water surface | qualification_gate; gate | Any non-square frame | Frame corners not visible; blue markers not confirmed |
| 12 | qualification_gate | Orange-marked gate, surface-hanging (150 cm wide) | Gate structure with orange markings on both posts | Full gate including posts and top bar | Box around visible gate structure | Orange markings may blur | navigation_gate; gate_left/right | Navigation gate (red/green posts) | Markings not clearly orange vs red/green |

**Rulebook references:** §2.1 (gate), §2.2 (orange flare), §2.3 (drums, ball), §2.5 (flares R/Y/B, golf ball), §2.6 (surfacing), §4 (qualification gate)

**Unresolved:** Ball colour in drum task (rulebook §2.3 says "team colour," not red or blue). AUV approach direction not documented (affects gate left/right identity beyond stripe pattern).

---

## 3. Mission-Specific Annotation Rules

| Rule | Description | Enforcement |
|------|-------------|-------------|
| Gate left/right by stripe pattern | Left = port post = red+black stripes; Right = starboard post = green+black stripes. Never use screen position alone. | Mandatory for class 2/3 assignment |
| No generic gate-to-post split | Do not classify a full gate bbox as separate gate posts without visual evidence of both posts and their stripe patterns. | Mandatory for class 2/3 |
| Drum colour by verified visual | red_drum vs blue_drum based on confirmed drum colour (metadata is candidate only). | Mandatory for class 4/5 |
| Task ball vs golf ball | Task balls (red_ball/blue_ball) are 3.5–4.5 cm team balls. Golf ball (class 10) is white, standard, on flare top. Different objects. | Mandatory for class 0/1 vs 10 |
| No golf-ball colour assumption | Golf ball is white per rulebook §2.5. Do not assume red/blue golf balls. | Mandatory for class 10 |
| Qualification gate ≠ navigation gate | Physically distinct: orange markings, surface-hanging vs red/green posts, floor-standing. | Mandatory for class 12 vs 2/3 |
| Surfacing square = complete frame | Box covers complete 200×200 cm PVC frame. Blue markers verified separately as part of same object. No separate top_bar class. | Mandatory for class 11 |
| Pinger is acoustic, not visual | Pinger (45 kHz hydrophone) is not a camera detector class. | Excluded from all 13 classes |
| Red drum with pinger = red_drum | Visual class remains red_drum; pinger presence confirmed acoustically, not visually. | Mandatory for class 4 |

**Unresolved rulebook details:**
- Ball colour for drum task: rulebook §2.3 says "team colour," not specified as red or blue. Classes 0/1 colour semantics are unresolved.
- AUV approach direction relative to gate: not documented. Gate left/right identity relies on stripe pattern only.

---

## 4. Annotation Difficulty Levels

| Level | Description | Example Objects |
|-------|-------------|-----------------|
| Easy | Full object visible, clear colour, good lighting | red_drum, blue_drum, orange_flare in clear water |
| Medium | Partial occlusion, moderate haze, small object | gate_left/right posts, golf_ball, flares at distance |
| Hard | Heavy occlusion, low visibility, blur, colour ambiguity | red_ball/blue_ball, blue_flare in blue water, qualification_gate markings |
| Uncertain | Cannot reliably identify class or colour | Mark uncertain, do not guess |

---

## 5. Output Files

This specification is documented in:
- `docs/phase_d3_final_13_class_annotation_specification.md` (this file)

Companion documents:
- `docs/phase_d3_fast_annotation_workflow.md` — annotation workflow
- `docs/phase_d3_pilot_coverage_audit.md` — 70-image pilot audit

**No Roboflow modifications, no annotation changes, no preprocessing changes made.**
