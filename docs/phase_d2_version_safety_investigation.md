# SAUVC Phase D.2 — Dataset Version Safety Investigation

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Roboflow Project:** `sauvc-workspace/sauvc-2027-six-class` (Private, Object Detection)  
**Report date:** 2026-12-16  
**Status:** INVESTIGATION ONLY — no Roboflow modifications made

---

## 1. Roboflow SDK Source Inspection

### `project.generate_version(settings)` Source

The `generate_version` method is located in `roboflow/core/project.py`. Key findings:

| Aspect | Finding |
|--------|---------|
| Method signature | `generate_version(settings)` where `settings` is a dict |
| Required keys | `augmentation` and `preprocessing` (both required; empty dicts acceptable) |
| HTTP endpoint | POST `{API_URL}/{workspace}/{project_name}/generate?api_key={api_key}` |
| Returns | `int` — the version number being generated |
| Creates version | **Yes** — a mutation that creates a dataset version on Roboflow |

### Settings Structure

The `settings` dict requires two keys:
```python
{
    "augmentation": {...},  # dict, can be empty {}
    "preprocessing": {...}  # dict, can be empty {}
}
```

### Preprocessing Options Available

| Preprocessing Option | Description |
|---------------------|-------------|
| `auto-orient` | Auto-orient images |
| `contrast` | Contrast stretching |
| `filter-null` | Filter null annotations |
| `grayscale` | Convert to grayscale |
| `isolate` | Isolate objects |
| `remap` | Remap class names (`original_class_name: new_class_name`) |
| `resize` | Resize to width/height with format (e.g., "Stretch to") |
| `static-crop` | Static crop region |
| `tile` | Tile rows/columns |

**Default preprocessing if not specified:** The SDK requires both keys. An empty dict `{}` means no preprocessing operations. However, the Roboflow project already has preprocessing configured (`auto-orient: true`, resize: Stretch to 512×512), and it's unclear whether `generate_version` uses the project's existing preprocessing or only the settings dict.

---

## 2. Prediction Annotation (`is_prediction=True`) Handling

### Key Finding from Source Code

In `roboflow/adapters/rfapi.py`, the `save_annotation` function includes this comment:

> "Prediction uploads never add the image to the Dataset."

This means:
- Annotations uploaded with `is_prediction=True` are stored as predictions/drafts
- They do **not** contribute to the project's dataset image count
- They are **not** included in dataset versions unless explicitly promoted

### What Happens During `generate_version`?

The SDK source code for `generate_version` does **not** mention predictions, ground truth, or annotation promotion. It sends the settings dict to the Roboflow API, which generates a version based on the project's current state.

**UNKNOWN:** Whether `is_prediction=True` annotations are included in a generated dataset version. The SDK source does not address this. The Roboflow API documentation would need to be consulted.

### What Happens to Annotation Review Status?

**UNKNOWN:** Whether generating a version converts prediction annotations to ground-truth annotations or changes their review status. The SDK source does not address this.

---

## 3. Version Generation and Preprocessing/Augmentation

### Does `generate_version` Apply Preprocessing?

**Partially confirmed:**
- The `settings` dict requires `preprocessing` key (can be empty `{}`)
- If `preprocessing` is empty `{}`, no preprocessing operations are specified
- However, the Roboflow project already has preprocessing configured (`auto-orient: true`, resize: Stretch to 512×512)
- **UNKNOWN:** Whether `generate_version({})` uses the project's existing preprocessing or applies none

### Does `generate_version` Apply Augmentation?

**Partially confirmed:**
- The `settings` dict requires `augmentation` key (can be empty `{}`)
- If `augmentation` is empty `{}`, no augmentation operations are specified
- **UNKNOWN:** Whether `generate_version({})` applies any default augmentation

**Risk:** If `generate_version({})` applies the project's existing preprocessing (Stretch to 512×512), the exported dataset would have distorted images, incompatible with the local 640×640 letterbox pipeline.

---

## 4. Version Inspection and Export Without Training

### Version Object Methods

| Method | Purpose | Read-Only? |
|--------|---------|------------|
| `Version.download(model_format, location, overwrite)` | Download ZIP of dataset | Yes (downloads to local) |
| `Version.export(model_format)` | Request dataset generation for download | Yes (triggers async export) |
| `Version.delete()` | Delete the version | **No** (mutation) |
| `Version.restore()` | Restore a deleted version | **No** (mutation) |
| `Version.train()` | Start training | **No** (mutation) |
| `Version.create_training()` | Create training job | **No** (mutation) |

### Export Without Training

**Yes.** `Version.download()` and `Version.export()` do not require training. They download/export the annotated dataset in YOLO or other formats.

### Can a Version Be Deleted?

**Yes.** `Version.delete()` exists. However:
- Deletion is a mutation
- **UNKNOWN:** Whether deletion fully reverses all side effects (e.g., whether generated dataset files are fully removed from Roboflow storage)
- **UNKNOWN:** Whether deletion affects project state, class IDs, or annotation records

---

## 5. Billing, Quota, and Irreversible Effects

### Known Effects of `generate_version`

| Effect | Confirmed? | Notes |
|--------|------------|-------|
| Creates a dataset version on Roboflow | Yes | Confirmed by SDK source |
| Returns a version number | Yes | Confirmed |
| Triggers asynchronous dataset generation | Yes | Confirmed by `export()` docstring |
| May apply preprocessing/augmentation | Partially | Depends on settings dict and project config |
| Consumes Roboflow storage/quota | Likely | Not confirmed by SDK source |
| Irreversible without `delete()` | Likely | `delete()` exists but reversibility unconfirmed |

### Billing/Quota

**UNKNOWN:** The SDK source does not document billing, quota, or cost implications of creating a dataset version. This would need to be confirmed via Roboflow's pricing documentation or support.

---

## 6. Class-ID Verification via Version

### Can a Generated Version Reveal Class IDs?

**Partially:**
- `Version.download(model_format='yolo')` would download a ZIP containing `data.yaml`
- The exported `data.yaml` would contain `names` mapping class IDs to names
- This would reveal Roboflow's internal class ID assignments

**However:**
- This requires creating a version first (mutation)
- The exported IDs would reflect Roboflow's internal assignment at version creation time
- Adding new classes later could potentially shift IDs (UNKNOWN)

### Would Adding Classes 6–12 Alter IDs 0–5?

**UNKNOWN:** The SDK source does not address class ID stability when new classes are added. This would need to be tested empirically (requires version creation).

---

## 7. Safer Alternatives for ID Verification

| Alternative | Feasible Read-Only? | Description |
|-------------|---------------------|-------------|
| `project.search()` | Yes | Returns image metadata with labels, but labels appear empty for predictions |
| `project.image(image_id)` | Yes | Returns annotation boxes with class labels (numeric IDs as strings) |
| Raw API `GET /{project_id}` | Yes | Returns project config including `classes` dict (annotation counts, not IDs) |
| `project.versions()` | Yes | Returns empty list (no versions exist) |
| Create dataset version | No | Requires mutation |

**Key finding:** `project.image(image_id)` returns annotation boxes with class labels as **strings** (e.g., `"label": "5"`, `"label": "4"`). These are the **same numeric values** as the local class IDs. However, this confirms Robloflow uses the same numeric labels, not that Roboflow's internal class ID assignment matches the local schema.

**Limitation:** The `project.image()` annotation boxes show class labels as strings that happen to match local IDs (0–5), but this does not prove Roboflow's internal class ID assignment is identical. Roboflow could internally assign different IDs and simply display/store them differently.

---

## 8. Current State Preservation

| Item | Before Investigation | After Investigation | Changed? |
|------|---------------------|---------------------|----------|
| Image count | 70 | 70 | No |
| Annotation count | 353 | 353 | No |
| Class names | 6 names | 6 names | No |
| Dataset versions | 0 | 0 | No |
| Annotations approved | 0 | 0 | No |
| Roboflow project modified | No | No | No |

**All current state preserved. No mutations performed.**

---

## 9. Recommendation

### DO NOT CREATE VERSION

**Reasons:**

| Reason | Explanation |
|--------|-------------|
| Mutation required | `generate_version()` creates a dataset version on Roboflow — prohibited under Phase D.1 restrictions |
| Cannot verify ID mapping read-only | Class IDs are not exposed via any read-only API method |
| Preprocessing risk | `generate_version()` may apply Roboflow's 512×512 stretch preprocessing, incompatible with local 640×640 letterbox |
| Reversibility unconfirmed | `Version.delete()` exists but full reversibility is unconfirmed |
| Billing/quota unknown | Cost implications of version creation not documented in SDK |
| Limited information gain | Even with a version, class ID stability when adding new classes (6–12) remains unknown |

### Recommended Approach

**Do not create a dataset version.** Instead:

1. **Accept the uncertainty:** Roboflow's internal class ID assignment cannot be verified read-only
2. **Use local class IDs as authoritative:** `configs/classes.yaml` and `data.yaml` define IDs 0–5
3. **Verify on export:** When a dataset version is eventually created (with approval), immediately inspect the exported `data.yaml` to confirm class ID mapping before training
4. **Add new classes with explicit IDs:** When adding classes 6–12, explicitly specify class IDs in Roboflow's project settings to prevent automatic reassignment
5. **Always validate export:** Before training, compare exported `data.yaml` class mappings with local `configs/classes.yaml`

---

## 10. Remaining Risks and Blockers

| Risk | Impact | Mitigation |
|------|--------|------------|
| Roboflow class IDs may differ from local IDs (0–5) | High | Verify on export before training; do not assume mapping |
| Adding classes 6–12 may shift existing IDs | High | Explicitly specify IDs when adding new classes |
| Preprocessing mismatch (512×512 stretch vs 640×640 letterbox) | Medium | Use local preprocessing for training; verify export compatibility |
| Version reversibility unconfirmed | Medium | Do not create version unless approved and necessary |
| Billing/quota unknown | Low | Check Roboflow pricing documentation before version creation |

---

**Recommendation: DO NOT CREATE VERSION.** The information gain from creating a version (class ID verification) does not justify the mutation risk, preprocessing incompatibility, and irreversibility concerns. Instead, verify class ID mapping when a dataset version is eventually created for training (with explicit approval), and explicitly specify class IDs when adding new classes.

**STOPPED** — Awaiting explicit approval before any dataset version creation or schema migration.
