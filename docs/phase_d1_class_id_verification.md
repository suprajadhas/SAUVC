# SAUVC Phase D.1 — Roboflow Class-ID and Export Round-Trip Verification

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Roboflow Project:** `sauvc-workspace/sauvc-2027-six-class` (Private, Object Detection)  
**Report date:** 2026-12-16  
**Status:** READ-ONLY verification — no Roboflow modifications made

---

## 1. Existing Class Mapping Verification

### Local Configuration (`configs/classes.yaml` and `outputs/pilot_yolo_export/data.yaml`)

| ID | Class |
|----|-------|
| 0 | red_ball |
| 1 | blue_ball |
| 2 | gate_left |
| 3 | gate_right |
| 4 | red_drum |
| 5 | blue_drum |

### Roboflow Project Class Configuration

**`project.classes` attribute (SDK):**

| Key | Value | Interpretation |
|-----|-------|----------------|
| `red_ball` | 0 | Annotation count for class "red_ball" |
| `blue_ball` | 0 | Annotation count for class "blue_ball" |
| `gate_left` | 0 | Annotation count for class "gate_left" |
| `gate_right` | 0 | Annotation count for class "gate_right" |
| `red_drum` | 0 | Annotation count for class "red_drum" |
| `blue_drum` | 0 | Annotation count for class "blue_drum" |
| `0` | 44 | Annotation count for class ID 0 |
| `1` | 13 | Annotation count for class ID 1 |
| `2` | 45 | Annotation count for class ID 2 |
| `3` | 45 | Annotation count for class ID 3 |
| `4` | 154 | Annotation count for class ID 4 |
| `5` | 52 | Annotation count for class ID 5 |

### Critical Finding: Class IDs Are NOT Exposed via API

The Roboflow API/SDK does **not** expose internal class ID assignments. The `classes` dict maps **class identifiers** (both names and numeric IDs) to **annotation counts**, not class ID → name mappings.

- Class **names** are confirmed: `red_ball`, `blue_ball`, `gate_left`, `gate_right`, `red_drum`, `blue_drum`
- Class **IDs** are **NOT exposed** — they are assigned internally by Roboflow when a dataset version is created
- Numeric keys `'0'`–`'5'` in the `classes` dict are annotation count keys (44, 13, 45, 45, 154, 52), matching the per-class annotation counts

**Conclusion:** It is **NOT possible** to verify Roboflow's internal class ID mapping through read-only API calls. The assumption that Roboflow class ID 0 = `red_ball`, ID 1 = `blue_ball`, etc. is **unverified and potentially incorrect**.

---

## 2. Export Round-Trip Feasibility

### Export Method Availability

| Method | Available | Requires Version Creation? | Read-Only? |
|--------|-----------|---------------------------|------------|
| `project.export()` | **Does not exist** | N/A | N/A |
| `project.generate_version(settings)` | Yes | **Yes** — creates dataset version | **No** (mutation) |
| `project.version(version_number)` | Yes | N/A (reads existing version) | Yes |
| `project.list_versions()` | Yes | No | Yes |
| `project.versions` | Yes | No | Yes |

### Current Version State

| Field | Value |
|-------|-------|
| `project.versions` | `[]` (empty) |
| `project.list_versions()` | Empty list |
| Dataset versions created | **0** |

### Conclusion

**No non-mutating export is possible.** The Roboflow SDK's `project.export()` method does not exist. Exporting annotated data requires calling `project.generate_version(settings)`, which creates a dataset version — a **mutation** that is prohibited under Phase D.1 restrictions.

**No existing export artifact exists locally.** There is no `dataset.yaml`, `train/`, `val/`, or `test/` directory from a Roboflow export in the project workspace.

**Export feasibility: NOT VERIFIED.** A round-trip export/import test cannot be performed without creating a dataset version, which is prohibited.

---

## 3. Proposed Additional Class Compatibility

### Proposed Classes (IDs Not Yet Assigned)

| Proposed ID | Class |
|-------------|-------|
| 6 | orange_flare |
| 7 | red_flare |
| 8 | yellow_flare |
| 9 | blue_flare |
| 10 | golf_ball |
| 11 | surfacing_square |
| 12 | qualification_gate |

### Can These Be Added While Preserving IDs 0–5?

**Cannot be verified read-only.** The Roboflow SDK does not expose a method to query or test class ID assignment without creating a dataset version. The following cannot be determined:

- Whether Roboflow assigns class IDs in name-alphabetical order, insertion order, or another scheme
- Whether adding new classes would shift existing class IDs
- Whether existing class IDs (0–5) would remain stable after schema changes

**Safest verification method (requires approval):** Create a dataset version with the current 6 classes, export the `dataset.yaml`, and inspect the assigned class IDs. Then add new classes and create another version to verify ID stability. Both steps require dataset version creation — prohibited under current restrictions.

---

## 4. Preprocessing Compatibility

### Local Preprocessing (`configs/preprocessing.yaml`)

| Setting | Value |
|---------|-------|
| Input width | 640 |
| Input height | 640 |
| Preserve aspect ratio | true |
| Pad color | [114, 114, 114] BGR |
| Interpolation | linear |
| Input space | BGR |
| Model space | RGB |
| Normalize | true (ImageNet mean/std) |
| Output layout | NCHW |
| Output dtype | float32 |

### Roboflow Project Preprocessing

| Setting | Value |
|---------|-------|
| Auto-orient | true |
| Resize format | Stretch to |
| Resize width | 512 |
| Resize height | 512 |

### Comparison

| Aspect | Local | Roboflow | Compatible? |
|--------|-------|----------|-------------|
| Target size | 640×640 | 512×512 | ❌ No |
| Aspect ratio | Preserved (letterbox) | Distorted (stretch) | ❌ No |
| Padding | [114, 114, 114] BGR | None | ❌ No |
| Auto-orient | Not specified | Enabled | ❌ No |

**Recommendation:** Use local preprocessing (640×640 letterbox with [114, 114, 114] BGR padding) for training and inference. If Roboflow-exported data is used, regenerate `data.yaml` locally with 640×640 letterbox settings after export. **Do not change Roboflow project preprocessing settings without approval.**

---

## 5. Current Roboflow State Verification

### Verified State (Read-Only)

| Check | Value | Status |
|-------|-------|--------|
| Project name | `sauvc-2027-six-class` | ✅ Unchanged |
| Project type | object-detection | ✅ Unchanged |
| Project visibility | Private | ✅ Unchanged |
| Project ID | `sauvc-workspace/sauvc-2027-six-class` | ✅ Unchanged |
| Images via `search()` | 70 | ✅ All present |
| Duplicate filenames | 0 | ✅ No duplicates |
| Negative images | 12 | ✅ Correctly empty |
| Non-negative images with annotations | 58 | ✅ All present |
| Total annotation boxes | 353 | ✅ All present |
| Per-class annotation counts | 44, 13, 45, 45, 154, 52 | ✅ Match local |
| Class names | red_ball, blue_ball, gate_left, gate_right, red_drum, blue_drum | ✅ All present |
| Dataset versions | 0 | ✅ None created |
| Annotations modified | No | ✅ All unverified drafts |

### State Preservation Summary

| Item | Before | After | Changed? |
|------|--------|-------|----------|
| Image count | 70 | 70 | No |
| Annotation count | 353 | 353 | No |
| Class names | 6 names | 6 names | No |
| Dataset versions | 0 | 0 | No |
| Annotations approved | 0 | 0 | No |

**All current state preserved. No mutations performed.**

---

## 5. Remaining Risks and Blockers

| Risk | Impact | Status |
|------|--------|--------|
| Roboflow internal class IDs not exposed via API | High | Cannot verify ID mapping without dataset version |
| Export requires `generate_version()` (mutation) | High | Cannot perform round-trip test under current restrictions |
| Roboflow preprocessing (512×512 stretch) vs local (640×640 letterbox) | Medium | May cause training/inference mismatch |
| Class ID assignment after adding new classes (6–12) | High | Cannot verify ID stability without version creation |
| `project.images` attribute reports 0 (stale) vs `search()` finds 70 | Low | API inconsistency, does not affect annotations |

---

## 6. Exact Next Approval Required

**To proceed with class-ID verification, the following approval is required:**

> **Permission to create one (1) Roboflow dataset version** for the purpose of exporting the `dataset.yaml` and verifying internal class ID assignments. This version would:
> - Contain the current 70 pilot images with their 353 unverified draft annotations
> - Use the current 6 classes (IDs 0–5)
> - Use Roboflow's default preprocessing settings
> - NOT be used for training
> - NOT be published or shared

**Without this approval, class ID mapping cannot be verified, and any assumption about Roboflow's internal ID assignments remains unverified.**

---

**All strict restrictions honored:** No classes added/renamed/deleted, no images uploaded/deleted/re-uploaded, no annotations edited/approved/overwritten, no dataset version created, no training started, no remaining images downloaded, no local configuration changed, no API credentials exposed.

**STOPPED** — Awaiting explicit approval to create one dataset version for class-ID verification, or alternative instructions.
