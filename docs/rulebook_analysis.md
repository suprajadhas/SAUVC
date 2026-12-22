# SAUVC 2027 Rulebook Analysis

**Source:** https://sauvc.org/rulebook/
**Competition:** The Singapore AUV Challenge 2027 (SAUVC 2027)
**Rulebook version:** 2027.4.1
**Last updated:** 23 November 2026
**Status:** Retrieved and analyzed in full. No limitations.

---

## 1. Competition Overview

| Item | Value |
|------|-------|
| Arena | Olympic swimming pool, 50 m × 25 m |
| Game length | 15 minutes per team, including all retries |
| Setup time | 5 minutes before game |
| Qualification | Top 15 teams advance to finals |
| Mandatory first task | Navigation (must be completed before any other task) |
| Other tasks | Target Acquisition, Target Reacquisition, Communication & Localization, Surfacing (any order after Navigation) |
| End of attempt | AUV surfaces, team requests abort, or automatic abort |

---

## 2. Tasks and Scoring

### 2.1 Navigation (Mandatory, first task)

- Swim through a gate located ~12 m from the starting zone, on a horizontal line parallel to the pool side.
- Gate: **150 cm wide and 150 cm tall**, standing on the pool floor.
- Markings: **striped red and green markings on port and starboard sides respectively**.
  - Left (port) post: red and black striped.
  - Right (starboard) post: green and black striped.
- Touching the gate costs a **−2 point penalty** but does not fail the task.
- Points: **15 points** for passing through the gate.

### 2.2 Navigation obstacle — Orange flare

- An **orange flare** may be located in a rectangular zone 4 m–8 m from the side of the arena, before the gate.
- **150 cm tall, ~15 cm diameter, orange.**
- The AUV must **avoid touching** it. Any contact causes an **immediate abort** of the attempt.

### 2.3 Target Acquisition

- Target zone: green mat on pool floor, **8 m × 2 m**.
- **4 drums** on the mat. One is **blue**, the rest are **red**. One red drum (random) contains an acoustic **pinger**.
- Drum: **60 cm diameter, 30 cm depth**.
- Ball: **3.5–4.5 cm diameter, max 200 g in air**, team-provided.
- Pinger: RJE International ULB-362B, 45 kHz.
- Points:
  - Ball in blue drum: **30 points**
  - Ball in red drum with pinger: **50 points**
  - Ball in any other red drum: **10 points**
- Only the **first ball** dropped counts.

### 2.4 Target Reacquisition

- Only attemptable after successful Target Acquisition.
- AUV must leave the target zone (every part clears it) before reacquiring.
- Pick up the dropped ball and **hold it until end of attempt**.
- Points: **60 points**.

### 2.5 Communication & Localization

- **3 coloured flares**: red, yellow, blue.
- **80 cm tall, ~1.6 cm diameter**, golf ball on top of each.
- A specified order (e.g. R-B-Y) is communicated to the team after Navigation completes; the team may relay it to the AUV.
- Points:
  - Ball drops from any flare (contact/proximity): **20 points per flare**
  - All 3 flares in specified order: **60 extra points**

### 2.6 Surfacing

- Surfacing ends the attempt.
- Surfacing bonus: **5 points**.
- Surfacing Square bonus (only if Navigation completed): **20 points**.
- Surfacing Square: **200 × 200 cm** PVC frame floating on surface, **blue markers hanging ~30 cm below** frame.
- Must surface inside square **without touching any side** for the bonus.

---

## 3. Penalties and Abort Conditions

| Condition | Penalty / Effect |
|-----------|-----------------|
| Touching the gate | −2 points |
| Touching bottom or wall | −5 points |
| Touching orange flare | Immediate abort |
| Bottom/wall contact cumulative > 10 s or 5 discrete touches | Automatic abort |
| Outer drum / vehicle body contact | Same as floor touch (−5) |
| Actuator touching inner drum during deploy/retrieve | No penalty |

---

## 4. Qualification Round

- Swim from qualification starting line, pass completely through qualification gate, U-turn, pass through again.
- Qualification gate: **150 cm wide, ~100 cm deep**, hanging from surface, **orange markings on both port and starboard sides**.
- Touching any of the 3 sides of the qualification gate = failure.
- Passing forward = 1 qualification point; forward + reverse = 2 points.

---

## 5. AUV Specification (relevant to AI/system)

| Item | Requirement |
|------|-------------|
| Size | Must fit 140 × 100 × 100 cm box |
| Size bonus | < 70 × 50 × 50 cm = +10 points |
| Weight | Max 52 kg in air |
| Weight bonus | < 42 kg in air = +10 points |
| Power | Self-contained, max 24 VDC, no tethers (except calibration) |
| Kill switch | Required, diver-reachable underwater, bright colour, same as video |
| Comms | Untethered allowed in main arena; top-side equipment in starting zone |
| Safety | Shrouded thrusters, no leaks, no explosives/fire/hazardous chemicals, lasers class 2 or lower |

---

## 6. Perception-Relevant Objects (from rulebook)

| Object | Colour | Size | Role | Detection needed? |
|--------|--------|------|------|-------------------|
| Navigation gate | Red/green striped posts | 150 cm × 150 cm | Navigation task | Yes (primary) |
| Gate left post | Red + black stripes | vertical post | Gate component | Yes |
| Gate right post | Green + black stripes | vertical post | Gate component | Yes |
| Orange flare | Orange | 150 cm tall, 15 cm diameter | Navigation obstacle (avoid) | Yes |
| Blue drum | Blue | 60 cm × 30 cm | Target acquisition (30 pts) | Yes |
| Red drum | Red | 60 cm × 30 cm | Target acquisition (10/50 pts) | Yes |
| Red drum + pinger | Red | 60 cm × 30 cm | Target acquisition (50 pts) | Yes (pinger is acoustic) |
| Ball | Team colour | 3.5–4.5 cm | Dropped/retrieved | Yes |
| Red flare | Red | 80 cm tall, 1.6 cm | Comms & localization | Yes |
| Yellow flare | Yellow | 80 cm tall, 1.6 cm | Comms & localization | Yes |
| Blue flare | Blue | 80 cm tall, 1.6 cm | Comms & localization | Yes |
| Golf ball | White (standard) | on flare top | Comms & localization | Yes |
| Surfacing Square | Blue markers below | 200 × 200 cm frame | Surfacing bonus | Yes |
| Qualification gate | Orange markings | 150 cm wide | Qualification | Yes |

---

## 7. Dataset-vs-Rulebook Class Gap Analysis

The selected Hugging Face dataset `jack-www/sauvc-v1` contains these canonical categories (colours/states in metadata, NOT separate category IDs):

| Dataset category | Count | Colour info location |
|------------------|-------|---------------------|
| gate | 2,736 | metadata (not per-colour category) |
| drum | 10,278 | metadata |
| marker | 387 | metadata |
| flare | 3,069 (v3: 2,997) | metadata |
| golf_ball | 2,997 | metadata |
| pinger | 180 | metadata |

**There are no separate `red_ball`, `blue_ball`, `gate_left`, `gate_right`, `red_drum`, `blue_drum` categories in the dataset.** The desired final six classes from the master prompt are NOT native dataset labels:

| Desired class (ID) | Native dataset support | Mapping verdict |
|--------------------|------------------------|-----------------|
| 0 red_ball | No (only golf_ball, single ball type) | Forbidden to auto-map |
| 1 blue_ball | No | Forbidden to auto-map |
| 2 gate_left | No (single `gate` category) | Forbidden to auto-map |
| 3 gate_right | No (single `gate` category) | Forbidden to auto-map |
| 4 red_drum | No (single `drum`, colour in metadata) | Forbidden to auto-map |
| 5 blue_drum | No (single `drum`, colour in metadata) | Forbidden to auto-map |

**Conclusion:** The six-class target configuration cannot be trained directly from native dataset category IDs. A colour-disambiguation workflow using per-image/world-object metadata is required, OR additional annotation is required. No automatic class mapping will be performed.

---

## 8. Sensor Requirements (from rulebook)

- Camera(s) for visual perception (implied by vision-based tasks).
- Acoustic hydrophone for pinger detection (45 kHz) — Target Acquisition.
- Depth sensor / pressure — navigation and depth control.
- IMU — orientation and turn measurement (180° clockwise turn in video).
- Kill switch (safety, hardware).
- Communications equipment (optional, top-side or underwater).

---

## 9. Mission Controller Requirements (from rulebook)

- Navigation MUST be completed before any other task (guarded dependency).
- Tasks 2–4 can be attempted in any order after Navigation.
- Surfacing ends the attempt.
- Timeouts: 15-minute game window.
- Abort handling: manual abort (Game Master) and automatic abort (bottom/wall contact limits).
- Confidence checks: avoid blind forward motion on visual detection alone.
- Obstacle avoidance: orange flare contact = immediate abort.

---

## 10. Limitations and Uncertainties

1. The rulebook states dimensions have a ±5% margin of error unless otherwise stated; AUV size/weight limits are hard maximums.
2. Flare order is communicated per-attempt and may vary; the AI system must accept an external order input (not hardcoded).
3. Pinger detection is acoustic (45 kHz), not visual — outside pure computer-vision scope but relevant to mission controller.
4. The dataset is synthetic (Isaac Sim 5.1 + OceanSim); real-water performance is not guaranteed.
5. Dataset colour information resides in metadata, requiring a join step to produce colour-classified training labels.
6. No model checkpoint or inference runtime is bundled with the dataset.

---

## 11. Mapping of Rulebook Requirements to Software Modules

| Rulebook requirement | Software module | Perception output | Sensor info | Mission controller behaviour | Test cases | Completion criteria |
|----------------------|-----------------|-------------------|-------------|------------------------------|------------|---------------------|
| Navigation gate detection | perception/gate | gate bbox, left/right post, alignment error | camera | SEARCHING → ALIGNED → CROSSING_REQUESTED | gate present/absent, complete/incomplete | Gate detected and aligned before crossing |
| Orange flare avoidance | perception/objects | orange flare bbox | camera | Abort if flare within collision zone | flare near/far | No flare contact |
| Blue drum detection | perception/objects | blue drum bbox | camera | Target Acquisition state | blue vs red drum | Correct drum selected |
| Red drum + pinger | perception/objects + sensor interface | red drum bbox + acoustic detection | camera + hydrophone | Confirm pinger before 50-pt claim | pinger present/absent | Pinger confirmed acoustically |
| Flare detection (R/Y/B) | perception/objects | flare bbox + colour | camera | Comms & localization state | flare colour, order | Flare bumped in specified order |
| Golf ball on flare | perception/objects | ball bbox | camera | Confirm ball drop | ball present/absent | Ball drop verified |
| Surfacing Square | perception/objects | square frame bbox | camera | Surfacing state | inside/outside square | Surface in square without touch |
| State transitions | mission/state_machine | current state | all sensors | Guarded transitions | invalid transition | No illegal state change |
| Safe stop | mission/safety_manager | safe-stop flag | all sensors | Emergency stop on abort | abort triggered | Motors stop immediately |
