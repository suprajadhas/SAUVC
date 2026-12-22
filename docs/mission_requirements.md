# SAUVC 2027 Mission Requirements

**Source:** Rulebook v2027.4.1 (23 November 2026)
**Scope:** Perception and mission-control software requirements derived from the official rulebook.

---

## 1. Mandatory Task Sequence

1. **Navigation** — MUST be completed first. No other task may be attempted before Navigation.
2. **Target Acquisition** — optional, after Navigation.
3. **Target Reacquisition** — optional, after Target Acquisition and after leaving target zone.
4. **Communication & Localization** — optional, after Navigation, any order relative to 2 and 3.
5. **Surfacing** — ends the attempt.

> Rulebook enforcement: The mission controller must guard the Navigation → other-tasks transition. Attempting Target Acquisition/Reacquisition/Comms before Navigation is an invalid operation.

---

## 2. Perception Requirements by Task

### 2.1 Navigation
- Detect the navigation gate (150 cm × 150 cm).
- Verify left post (red + black stripes) and right post (green + black stripes).
- Detect top horizontal bar (black) per figure 11; verify clear opening between posts.
- Estimate gate centre and image-space horizontal alignment error.
- Classify gate as COMPLETE or INCOMPLETE.
- Detect the orange flare (navigation obstacle, 4 m–8 m zone before gate) for avoidance.
- Output: gate detected, gate complete, alignment error, alignment status, flare presence.

### 2.2 Target Acquisition
- Detect drums on the green target mat (8 m × 2 m).
- Classify drum colour: blue vs red.
- Detect the team ball (3.5–4.5 cm) being dropped into a drum.
- Detect pinger presence acoustically (45 kHz) — identifies the 50-point red drum.
- Output: drum bboxes, drum colours, ball-in-drum event, pinger present/absent.

### 2.3 Target Reacquisition
- Re-detect the target drum after leaving the target zone.
- Detect the ball held by the AUV manipulator until end of attempt.
- Output: ball-held status, target drum reacquired.

### 2.4 Communication & Localization
- Detect red, yellow, blue flares (80 cm tall, ~1.6 cm).
- Detect golf ball on top of each flare.
- Accept an externally specified flare order (R/Y/B notation).
- Detect ball-drop event per flare.
- Output: flare bboxes + colours, golf-ball presence, ball-drop events, order progress.

### 2.5 Surfacing
- Detect the Surfacing Square frame (200 × 200 cm) with blue markers below.
- Determine whether AUV surfaces inside the square without touching a side.
- Output: square detected, surface-location status.

---

## 3. Required Perception Outputs (structured)

All perception modules emit structured JSON-like outputs containing:
- `detected`: boolean
- `class`: string (from fixed class configuration)
- `confidence`: float [0,1]
- `bbox`: [x_min, y_min, x_max, y_max] in image pixels
- `center`: [x, y]
- `colour`: string where applicable
- `timestamp`
- Gate-specific: `gate_complete`, `left_post_verified`, `right_post_verified`, `top_bar_verified`, `pattern_verified`, `alignment_error_x`, `alignment_status`

---

## 4. Class Configuration Requirements

Six target classes (final model configuration, maintained consistently across training/export/inference):

| ID | Class | Rulebook basis |
|----|-------|----------------|
| 0 | red_ball | Team ball (colour not fixed by rulebook; dataset has golf_ball only) |
| 1 | blue_ball | Not a native rulebook ball colour; candidate only |
| 2 | gate_left | Gate left post (red/black striped) |
| 3 | gate_right | Gate right post (green/black striped) |
| 4 | red_drum | Red drum (10 or 50 pts) |
| 5 | blue_drum | Blue drum (30 pts) |

**Dataset gap:** The `jack-www/sauvc-v1` dataset does NOT contain these six classes as native category IDs. It contains `gate`, `drum`, `marker`, `flare`, `golf_ball`, `pinger` with colours in metadata. No automatic mapping is permitted. A colour-disambiguation or additional-annotation workflow is required before training.

Additional rulebook-relevant categories to support (perception, may be separate modules):
- `orange_flare` (navigation obstacle)
- `red_flare`, `yellow_flare`, `blue_flare` (comms & localization)
- `golf_ball` (on flares)
- `surfacing_square`
- `qualification_gate` (orange markings)

---

## 5. Mission Controller Requirements

- Separate from perception; does NOT directly drive motors.
- Rulebook-driven state machine with guarded transitions.
- Sensor health checks (camera, hydrophone, depth, IMU).
- Detection confidence gating before acting.
- Timeouts (15-minute game; per-state timeouts).
- Invalid-detection handling (revert to SEARCHING, not blind forward).
- Obstacle information (orange flare → abort).
- Depth and IMU feedback where available.
- Emergency stop / safe-stop.
- Recovery conditions.
- Never issue forward command based only on a visual detection.
- Image-space alignment is NOT proof of safe gate crossing.

---

## 6. Safety Requirements

- Kill switch interface (hardware).
- Emergency stop on automatic-abort conditions (bottom/wall contact limits).
- No blind motion.
- Perception never commands low-level motors directly.

---

## 7. Input/Output Requirements

- Image input (single, multiple).
- Video input (file).
- Live camera input.
- ONNX Runtime inference.
- Structured JSON detection output.
- ROS2-ready message interfaces (future).

---

## 8. Non-Functional Requirements

- Preprocessing identical between training and inference.
- Class IDs consistent across entire pipeline.
- Reproducible dependency configuration (Colab and VS Code).
- No fabricated annotations or uncertain class mappings.
- No claim of 100% accuracy.
- No claim of real underwater validation without hardware tests.
