# SAUVC Phase D.5 — 13-Class Schema Migration Readiness

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Roboflow Project:** `sauvc-workspace/sauvc-2027-six-class` (Private, Object Detection)  
**Report date:** 2026-12-16  
**Status:** READ-ONLY investigation — no Roboflow modifications

---

## 1. Current Schema State

### Existing Six Classes (IDs 0–5)

| ID | Class | In Local `classes.yaml` | In Roboflow Project |
|----|-------|------------------------|---------------------|
| 0 | red_ball | Yes | Yes |
| 1 | blue_ball | Yes | Yes |
| 2 | gate_left | Yes | Yes |
| 3 | gate_right | Yes | Yes |
| 4 | red_drum | Yes | Yes |
| 5 | blue_drum | Yes | Yes |

**Verification:** All 6 class names match between local config and Roboflow project. No missing or extra classes.

### Roboflow Class ID Status

| Attribute | Value |
|-----------|-------|
| Class names exposed via API | Yes |
| Class IDs exposed via API | **No** |
| Internal class ID assignment | Unknown (set on version creation) |
| Class ID mapping verifiable read-only | **No** |

**Finding:** The Roboflow API does not expose internal class IDs. The `classes` dict maps class names/IDs to annotation counts, not class ID → name mappings. Any assumption about Roboflow's internal ID assignment is unverified.

---

## 2. Proposed Seven Additional Classes

| Proposed ID | Class | Rulebook Reference | Visual Definition |
|-------------|-------|-------------------|-------------------|
| 6 | orange_flare | §2.2 | Orange cylindrical flare, 150 cm tall |
| 7 | red_flare | §2.5 | Red flare, 80 cm tall, golf ball on top |
| 8 | yellow_flare | §2.5 | Yellow flare, 80 cm tall, golf ball on top |
| 9 | blue_flare | §2.5 | Blue flare, 80 cm tall, golf ball on top |
| 10 | golf_ball | §2.5 | White golf ball on flare top |
| 11 | surfacing_square | §2.6 | 200×200 cm PVC frame with blue markers below |
| 12 | qualification_gate | §4 | Orange-marked gate, surface-hanging |

**Status:** IDs are **proposed only**. Not assigned in Roboflow. Not added to any configuration.

---

## 3. Supported SDK/API Operations for Adding Classes

### Available Read-Only Operations

| Operation | Method | Read-Only? | Purpose |
|-----------|--------|------------|---------|
| `project.classes` | Property | Yes | Returns class names → annotation counts |
| `project.search()` | Method | Yes | Returns image metadata |
| `project.image(image_id)` | Method | Yes | Returns image details with annotations |
| `project.colors` | Property | Yes | Returns class display colours |

### Available Write Operations (Require Approval)

| Operation | Method | Read-Only? | Purpose |
|-----------|--------|------------|---------|
| Add class | Not exposed in SDK | **No** | Add new class to project |
| `generate_version(settings)` | Method | **No** | Create dataset version |
| `project.delete()` | Method | **No** | Delete project |

**Finding:** The Roboflow Python SDK does **not** expose a method to add classes to an existing project. Class management appears to be UI-only (via Roboflow web interface). This must be confirmed via Roboflow documentation or UI.

---

## 4. Can Existing IDs 0–5 Be Guaranteed Unchanged?

**Cannot be guaranteed read-only.** The following are unknown:

| Question | Status |
|----------|--------|
| Does Roboflow assign class IDs alphabetically? | Unknown |
| Does Roboflow assign class IDs by insertion order? | Unknown |
| Will adding classes 6–12 shift existing IDs 0–5? | Unknown |
| Are class IDs stable across version creations? | Unknown |
| Does Roboflow reassign IDs on project schema change? | Unknown |

**Risk:** Adding new classes could potentially change existing class ID assignments, breaking compatibility with local `configs/classes.yaml` and `data.yaml`.

---

## 5. Safe Verification Procedure (Before and After Schema Expansion)

### Before Schema Expansion (Requires Dataset Version Creation — Not Approved)

| Step | Action | Status |
|------|--------|--------|
| 1 | Create dataset version with current 6 classes | Blocked (mutation) |
| 2 | Export `dataset.yaml` from version | Blocked |
| 3 | Record class ID assignments | Blocked |
| 4 | Compare with local IDs 0–5 | Blocked |

**Alternative:** Accept that class IDs cannot be verified until a dataset version is created with explicit approval.

### After Schema Expansion (Future, Requires Approval)

| Step | Action |
|------|--------|
| 1 | Add 7 new classes via Roboflow UI |
| 2 | Create dataset version |
| 3 | Export `dataset.yaml` |
| 4 | Verify IDs 0–5 unchanged |
| 5 | Verify IDs 6–12 assigned as expected |
| 6 | Update local `configs/classes.yaml` if needed |

---

## 6. Schema Migration Readiness Summary

| Item | Status |
|------|--------|
| Existing 6 classes match local ↔ Roboflow | ✅ Confirmed |
| 7 new classes defined | ✅ Documented |
| Roboflow class addition method identified | ❌ Not in SDK (UI only) |
| Class ID stability guaranteed | ❌ Unknown |
| Safe verification procedure | ⚠️ Requires version creation |
| Schema expansion approved | ❌ Not approved |

**Blocker:** Cannot add classes to Roboflow project without UI interaction and schema expansion approval. Cannot verify class ID stability without dataset version creation.

**Recommendation:** Proceed with local 13-class schema definition. When schema expansion is approved, add classes via Roboflow UI, create a version, export `dataset.yaml`, and verify ID mapping before training.

---

## 7. Output File

- `docs/phase_d5_schema_migration_readiness.md` (this file)

**No Roboflow modifications made.**
