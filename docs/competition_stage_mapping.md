# SAUVC 2027 Competition Stage Mapping

**Source:** Rulebook v2027.4.1
**Purpose:** Map each competition stage/task to software modules, perception outputs, sensors, mission-controller behaviour, tests, and completion criteria.

---

## 1. Qualification Stage (pre-finals)

| Rulebook element | Software module | Perception output | Sensor info | Mission controller behaviour | Test cases | Completion criteria |
|------------------|-----------------|-------------------|-------------|------------------------------|------------|---------------------|
| Pass qualification gate (150 cm wide, orange markings both sides), U-turn, pass again | perception/gate | gate bbox, gate complete, alignment | camera | Qualification state machine (forward → U-turn → reverse) | gate centred / off-centre / partial | Gate crossed completely both directions, no touch |
| Do not touch gate sides | perception/gate | touch-proximity estimate | camera + depth | Abort on touch | near-touch | Zero gate touches |
| Time measured forward run to second gate pass | mission/state_machine | run time | internal clock | Record qualification time | n/a | Time recorded |

---

## 2. Navigation Stage (mandatory, first)

| Rulebook element | Software module | Perception output | Sensor info | Mission controller behaviour | Test cases | Completion criteria |
|------------------|-----------------|-------------------|-------------|------------------------------|------------|---------------------|
| Detect navigation gate (150×150 cm) | perception/gate | gate detected, gate complete, left/right post, top bar, opening | camera | SEARCHING → GATE_DETECTED → VERIFYING_GATE → ALIGNED | gate present, gate partial, no gate | Complete gate detected |
| Left post red/black, right post green/black | perception/gate | left_post_verified, right_post_verified, pattern_verified | camera | Reject incomplete/miscoloured gate | wrong colours | Pattern verified |
| Estimate gate centre + alignment error | perception/gate/gate_alignment | gate_center, alignment_error_x, alignment_status | camera | ALIGNMENT_REQUIRED → ALIGNED when within threshold | centre/left/right | Alignment within threshold |
| Avoid orange flare (150 cm tall, 15 cm, 4–8 m zone) | perception/objects | orange_flare detected, bbox | camera | Abort if flare in collision path | flare near path, flare clear | No flare contact |
| Pass completely through gate | perception/gate + mission | crossing event | camera + depth | CROSSING_REQUESTED → CROSSING_VERIFICATION → GATE_CROSSED | full cross / partial cross | Back of AUV clears gate plane |
| Touching gate = −2 penalty | mission/safety_manager | touch penalty flag | camera + depth | Log penalty, continue | touch / no touch | Penalty applied correctly |
| Navigation must precede other tasks | mission/state_machine | state guard | n/a | Block tasks 2–4 until GATE_CROSSED | premature task attempt | Guard enforced |

---

## 3. Target Acquisition Stage

| Rulebook element | Software module | Perception output | Sensor info | Mission controller behaviour | Test cases | Completion criteria |
|------------------|-----------------|-------------------|-------------|------------------------------|------------|---------------------|
| Detect drums on green mat (8×2 m) | perception/objects | drum bboxes, drum colour (red/blue) | camera | Enter Target Acquisition state | blue drum, red drums | Drums detected and coloured |
| Identify blue drum (30 pts) | perception/objects | blue_drum detected | camera | Select blue drum as target | blue among reds | Blue drum selected |
| Identify red drum with pinger (50 pts) | perception/objects + sensor/acoustic | red_drum detected + pinger present | camera + hydrophone (45 kHz) | Prefer pinger drum if acoustically confirmed | pinger present/absent | Pinger confirmed acoustically |
| Drop ball into drum | perception/objects | ball-in-drum event | camera + manipulator feedback | Record first ball drop only | ball dropped / not dropped | First drop recorded |
| Only first ball counts | mission/state_machine | ball-drop count | camera | Ignore subsequent drops | multiple drops | Only first counts |
| 4 drums, 1 blue, rest red, 1 red has pinger | mission/state_machine | drum inventory | camera | Track which drums visited | drum permutations | All drums accounted |

---

## 4. Target Reacquisition Stage

| Rulebook element | Software module | Perception output | Sensor info | Mission controller behaviour | Test cases | Completion criteria |
|------------------|-----------------|-------------------|-------------|------------------------------|------------|---------------------|
| Only after Target Acquisition | mission/state_machine | state guard | n/a | Block until acquisition complete | premature attempt | Guard enforced |
| Leave target zone (all of AUV clears) | mission/state_machine | zone-exit event | camera + depth | Confirm outside zone before reacquire | partial/full exit | Full exit confirmed |
| Reacquire target drum | perception/objects | target drum re-detected | camera | Re-enter acquisition area | drum re-found / lost | Target reacquired |
| Pick up ball and hold until end | perception/objects + manipulator | ball-held status | camera + gripper feedback | Hold ball, do not release | hold / release | Ball held to end |
| 60 points | mission/state_machine | score accrual | n/a | Award on successful hold | success / fail | Score applied |

---

## 5. Communication & Localization Stage

| Rulebook element | Software module | Perception output | Sensor info | Mission controller behaviour | Test cases | Completion criteria |
|------------------|-----------------|-------------------|-------------|------------------------------|------------|---------------------|
| 3 flares: red, yellow, blue (80 cm tall, 1.6 cm) | perception/objects | flare bboxes + colours | camera | Enter Comms state | R, Y, B flares | All flare colours detected |
| Golf ball on each flare | perception/objects | golf_ball on flare | camera | Confirm ball presence | ball on / off | Ball detected |
| Specified order (R/Y/B notation) communicated per attempt | mission/state_machine | flare_order input | external (team comms) | Accept external order, do not hardcode | R-B-Y, B-R-Y, etc. | Order accepted and stored |
| Bump flares in specified order | mission/state_machine | order progress index | camera + proximity | Bump flares in given sequence | correct/wrong order | Order followed |
| Ball drop per flare = 20 pts | mission/state_machine | ball-drop event per flare | camera | Award 20 pts per drop | drop / no drop | Points awarded |
| All 3 in order = 60 extra pts | mission/state_machine | order-complete flag | camera | Award bonus on full in-order completion | partial/full order | Bonus awarded |

---

## 6. Surfacing Stage

| Rulebook element | Software module | Perception output | Sensor info | Mission controller behaviour | Test cases | Completion criteria |
|------------------|-----------------|-------------------|-------------|------------------------------|------------|---------------------|
| Surface ends attempt | mission/state_machine | surface event | depth/pressure | End attempt, compute score | surface / no surface | Attempt ended |
| Surfacing bonus 5 pts | mission/state_machine | surface flag | n/a | Award 5 pts on surface | surfaced | Points awarded |
| Surfacing Square 200×200 cm, blue markers below | perception/objects | square detected, surface-inside flag | camera | Check surface location | inside/outside square | Location determined |
| Inside square without touching side = 20 extra pts | mission/state_machine | square-bonus flag | camera + depth | Award 20 pts only if Navigation done + inside + no touch | touch / no touch / outside | Bonus rules applied |
| Square bonus requires Navigation completed | mission/state_machine | state guard | n/a | Block square bonus if no Navigation | no nav + surface | Guard enforced |

---

## 7. Scoring Summary (for mission controller)

| Event | Points |
|-------|--------|
| Navigation (gate pass) | 15 |
| Ball in blue drum | 30 |
| Ball in red drum with pinger | 50 |
| Ball in other red drum | 10 |
| Ball held to end (reacquisition) | 60 |
| Ball drop from any flare | 20 per flare |
| All 3 flares in specified order | 60 extra |
| Surfacing | 5 |
| Surfacing Square (after Navigation, no touch) | 20 |
| Timing bonus (>= 2 tasks incl. Navigation) | (900 − run_time) × 0.03 |
| Touch gate | −2 |
| Touch bottom/wall | −5 |
| Size bonus (<70×50×50 cm) | +10 |
| Weight bonus (<42 kg) | +10 |

---

## 8. Abort / Failure Mapping

| Rulebook condition | Software response |
|--------------------|-------------------|
| Touch orange flare | Immediate abort → SAFE_STOP |
| Bottom/wall contact >10 s cumulative or 5 discrete touches | Automatic abort → SAFE_STOP |
| Manual abort (Game Master) | ABORTED → end attempt, score so far |
| Detection failure / low confidence | DETECTION_FAILURE → revert to SEARCHING, no blind forward |
