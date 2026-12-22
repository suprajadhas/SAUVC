# SAUVC 2027 Mission State Machine

**Source:** Rulebook v2027.4.1
**Navigation MUST be completed before any other task.** Other tasks may be attempted in any order after Navigation.

---

## 1. States

| State | Meaning |
|-------|---------|
| INIT | System initializing, sensor health checks |
| SEARCHING | Looking for the current task target |
| GATE_DETECTED | Navigation gate detected, not yet verified |
| GATE_INCOMPLETE | Gate detected but incomplete/miscoloured; reject |
| VERIFYING_GATE | Verifying gate geometry, colours, pattern |
| ALIGNMENT_REQUIRED | Gate verified, not yet aligned to centre |
| ALIGNED | Gate aligned within threshold |
| CROSSING_REQUESTED | Commanded to cross gate |
| CROSSING_VERIFICATION | Verifying complete gate passage |
| GATE_CROSSED | Navigation complete |
| TARGET_ACQUISITION | Dropping ball into drum |
| TARGET_REACQUISITION | Retrieving ball, holding to end |
| COMMS_LOCALIZATION | Bumping flares in specified order |
| SURFACING | Ending attempt at surface |
| SURFACING_SQUARE | Surfacing inside square (bonus) |
| DETECTION_FAILURE | Confidence too low / detection lost |
| SAFE_STOP | Emergency stop (abort condition) |
| ABORTED | Attempt ended (manual or automatic) |
| COMPLETE | Attempt finished, score computed |

---

## 2. Guarded Transitions

```
INIT --[sensors healthy]--> SEARCHING

SEARCHING --[gate detected]--> GATE_DETECTED
SEARCHING --[flare in path]--> SAFE_STOP   (orange flare avoidance)

GATE_DETECTED --[gate incomplete]--> GATE_INCOMPLETE
GATE_DETECTED --[gate complete]--> VERIFYING_GATE
GATE_INCOMPLETE --[re-detect]--> SEARCHING

VERIFYING_GATE --[pattern+geometry OK]--> ALIGNMENT_REQUIRED
VERIFYING_GATE --[verification fail]--> GATE_INCOMPLETE

ALIGNMENT_REQUIRED --[|alignment_error_x| <= threshold]--> ALIGNED
ALIGNMENT_REQUIRED --[timeout]--> DETECTION_FAILURE
ALIGNED --[cross commanded]--> CROSSING_REQUESTED

CROSSING_REQUESTED --[back of AUV clears gate]--> CROSSING_VERIFICATION
CROSSING_REQUESTED --[gate touch]--> GATE_CROSSED (with −2 penalty)
CROSSING_VERIFICATION --[complete passage confirmed]--> GATE_CROSSED
CROSSING_VERIFICATION --[incomplete/touch fail]--> ALIGNMENT_REQUIRED

GATE_CROSSED --[Navigation done]--> TARGET_ACQUISITION
GATE_CROSSED --[Navigation done]--> COMMS_LOCALIZATION
GATE_CROSSED --[Navigation done]--> SURFACING

TARGET_ACQUISITION --[first ball dropped]--> TARGET_REACQUISITION
TARGET_ACQUISITION --[timeout]--> DETECTION_FAILURE

TARGET_REACQUISITION --[left target zone]--> (re-acquire) TARGET_REACQUISITION
TARGET_REACQUISITION --[ball held to end]--> SURFACING
TARGET_REACQUISITION --[ball released early]--> DETECTION_FAILURE

COMMS_LOCALIZATION --[flare bumped in order]--> COMMS_LOCALIZATION (next flare)
COMMS_LOCALIZATION --[all 3 in order]--> COMMS_LOCALIZATION (bonus awarded)
COMMS_LOCALIZATION --[wrong order / timeout]--> DETECTION_FAILURE
COMMS_LOCALIZATION --[done]--> SURFACING

SURFACING --[surfaced]--> SURFACING_SQUARE (if Navigation done)
SURFACING --[surfaced]--> COMPLETE
SURFACING_SQUARE --[inside square, no touch]--> COMPLETE (bonus)
SURFACING_SQUARE --[touch/outside]--> COMPLETE (surfacing bonus only)

ANY_STATE --[abort / bottom-wall limit / flare contact]--> SAFE_STOP
ANY_STATE --[detection failure, recoverable]--> DETECTION_FAILURE
DETECTION_FAILURE --[recovery]--> SEARCHING
DETECTION_FAILURE --[unrecoverable]--> ABORTED
SAFE_STOP --[reset]--> ABORTED
ABORTED --[retry permitted]--> SEARCHING (new attempt, 0 points)
COMPLETE --[game end]--> INIT (next attempt)
```

**Guard rules:**
- No transition to TARGET_ACQUISITION / TARGET_REACQUISITION / COMMS_LOCALIZATION before GATE_CROSSED.
- No ball-in-drum scoring before Navigation.
- No Surfacing Square bonus before Navigation.
- Alignment decision requires confidence threshold on gate detection.

---

## 3. Entry/Exit Conditions per State

| State | Entry condition | Exit condition | Safety action on exit failure |
|-------|----------------|----------------|-------------------------------|
| INIT | System start | All sensors healthy | SAFE_STOP |
| SEARCHING | INIT exit / recovery | Target detected | Continue search |
| GATE_DETECTED | Gate bbox found | Gate verified / incomplete | GATE_INCOMPLETE |
| ALIGNED | |alignment_error_x| <= thresh | Cross commanded / timeout | DETECTION_FAILURE |
| CROSSING_REQUESTED | ALIGNED + command | Passage confirmed / incomplete | ALIGNMENT_REQUIRED |
| SAFE_STOP | Abort condition | Manual reset | Hold motors off |

---

## 4. Timeouts

| State | Timeout | Action on timeout |
|-------|---------|-------------------|
| ALIGNMENT_REQUIRED | configurable (e.g. 30 s) | DETECTION_FAILURE |
| TARGET_ACQUISITION | configurable | DETECTION_FAILURE |
| COMMS_LOCALIZATION per flare | configurable | DETECTION_FAILURE |
| Overall game | 15 min | End attempt |

---

## 5. Confidence Gates

- Gate detection confidence >= threshold before VERIFYING_GATE.
- Drum colour confidence >= threshold before selecting drum.
- Flare colour confidence >= threshold before bumping.
- Below confidence → DETECTION_FAILURE → SEARCHING (never blind forward).
