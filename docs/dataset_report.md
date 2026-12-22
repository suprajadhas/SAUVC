# SAUVC 2027 — Dataset Inspection Report

**Dataset:** `jack-www/sauvc-v1` (Hugging Face)  
**License:** MIT  
**Inspection type:** Metadata-only (no full dataset download)  
**Inspection date:** 2026-12-14  
**Inspector:** Kilo (autonomous coding agent)  
**Full dataset size:** 38 GB (4,500 RGB images)  
**Download performed:** No — only README.md, .gitattributes, metadata.jsonl fetched

---

## 1. Dataset Configuration

| Item | Value |
|------|-------|
| Dataset ID | jack-www/sauvc-v1 |
| Available configs | `rgb` (default) |
| RGB config exists | Yes |
| Config details | `drop_labels: true`, `drop_metadata: true`, selects only `images/` PNGs |
| Split names preserved | train, val, test |
| Source | https://huggingface.co/datasets/jack-www/sauvc-v1 |

**RGB configuration confirmed.** The dataset provides an `rgb` configuration that loads only image PNGs (instance-ID and diagnostic PNGs excluded). Colours and annotations are NOT attached to the RGB view — they must be joined separately via `annotations.json` or `metadata.jsonl`.

---

## 2. Dataset Overview

| Item | Value |
|------|-------|
| Total RGB images | 4,500 |
| Total layouts | 50 |
| Total annotations (visible instances) | 19,647 |
| Explicit negative images | 900 |
| Generation date | 2026-10-10 |
| Generator | rovnext, Isaac Sim 5.1, OceanSim |
| Synthetic | Yes |
| Lighting settings | 3 (crossed with visibility) |
| Visibility settings | 80 m, 50 m, 15 m (15 m = stress condition) |
| Variants per layout/view | 9 (3 lighting × 3 haze) |

---

## 3. Train / Validation / Test Splits

Splits are **layout-based** (not random). Every view, state, and variant of a layout stays in one split. This prevents data leakage between layouts.

| Split | Images | Layouts | Layout IDs | Purpose |
|-------|--------|---------|------------|---------|
| train | 2,700 | 30 | 000,001,002,005,006,007,010,011,012,015,016,017,020,021,022,025,026,027,030,031,032,035,036,037,040,041,042,045,046,047 | Training |
| val | 900 | 10 | 003,008,013,018,023,028,033,038,043,048 | Validation / threshold selection |
| test | 900 | 10 | 004,009,014,019,024,029,034,039,044,049 | Held-out test |

**Layout-aware split preservation:** Confirmed — no layout appears in more than one split. No random splitting of individual images.

---

## 4. Image Properties

| Item | Value |
|------|-------|
| Native dimensions | 1920 × 1200 (RGB) |
| Downsampled dimensions | 1280 × 800 (RGB) |
| Format | PNG |
| Colour space | RGB |
| Variants per geometry | 9 (light_0-2 × haze_0-2) |

**RGB/BGR convention:** Native images are RGB. OpenCV reads as BGR by default — preprocessing pipeline must convert BGR→RGB for model input (see `configs/preprocessing.yaml`).

---

## 5. Annotation Format

| Item | Value |
|------|-------|
| Format | COCO-compatible |
| Bounding box format | `[x, y, width, height]` in native pixels |
| Mask format | Uncompressed column-major mask RLE |
| Annotation file | `annotations.json` (v2), `annotations/v3/annotations.json` (v3) |
| Metadata file | `metadata.jsonl` (compact per-image lookup) |
| Instance IDs | `instances/*.png` (unsigned per-pixel physical IDs, 0 = background) |

### Example metadata.jsonl record

```json
{
  "file_name": "images/layout_000__layout_000_view_00__light_0_haze_0.png",
  "image_id": 44607147669713,
  "sample_id": "layout_000__layout_000_view_00__light_0_haze_0",
  "split": "train",
  "layout_id": "layout_000",
  "geometry_id": "layout_000/layout_000_view_00",
  "variant_id": "light_0_haze_0",
  "width": 1920,
  "height": 1200,
  "negative": false,
  "objects": {
    "annotation_id": [69392361868370, ...],
    "object_id": ["drum_1", "drum_2", "drum_4", "drum_3", "gate"],
    "instance_id": [1, 2, 4, 3, 11],
    "category_id": [2, 2, 2, 2, 1],
    "category": ["drum", "drum", "drum", "drum", "gate"],
    "bbox_xywh": [[1033, 595, 42, 22], ...],
    "visible_area_px": [795, 789, 846, 811, 5328],
    "distance_m": [13.21, 13.17, 14.21, 13.51, 5.00]
  }
}
```

**Bounding boxes:** Valid COCO format `[x, y, width, height]`. All bboxes in sampled records are within image bounds (1920×1200).

---

## 6. Native Categories and Class Distribution

| Category ID | Category | Annotation Count |
|-------------|----------|------------------|
| 1 | gate | 2,736 |
| 2 | drum | 10,278 |
| 3 | marker | 387 |
| 4 | flare | 3,069 (v3: 2,997) |
| 5 | golf_ball | 2,997 |
| 6 | pinger | 180 |

**Colours and physical object states** are stored in per-image/world-object metadata, NOT as separate category IDs.

### Object ID naming (colour embedded in some names)

| Object ID pattern | Examples | Colour info? |
|-------------------|----------|--------------|
| drum_N | drum_1, drum_2, drum_3, drum_4 | No colour |
| gate | gate | No colour |
| flare_red/Body, flare_red/GolfBall | flare_red/Body | Yes (red) |
| flare_blue/Body, flare_blue/GolfBall | flare_blue/Body | Yes (blue) |
| flare_yellow/Body, flare_yellow/GolfBall | flare_yellow/Body | Yes (yellow) |
| orange_flare | orange_flare | Yes (orange) |
| qualification_gate_1, qualification_gate_2 | qualification_gate_1 | No colour |
| pinger | pinger | N/A |

**Key finding:** Colour is embedded in flare object IDs but NOT in drum or gate object IDs. Drum colour and gate stripe colour are NOT available in metadata.jsonl.

---

## 7. Negative Images

- 900 explicit negative images (zero annotations)
- `negative: true` flag in metadata.jsonl
- These are genuine empty frames (no visible objects)
- Useful for false-positive training and testing

---

## 8. Image Quality and Object Visibility

From sampled metadata.jsonl records:

- **Object visibility:** All annotated objects have `visible_area_px` > 0 (genuinely visible, not invented)
- **Occluded/offscreen instances:** Recorded separately, do NOT receive invented visible positives
- **Reflection appearances:** Remain background (no positive annotations for reflected targets)
- **Above-water refracted parts:** Excluded (cannot be identified through surface)
- **Distance:** `distance_m` provided per object (physical Euclidean distance from camera to object centre)
- **Lighting/haze variants:** 9 variants per geometry (light_0-2 × haze_0-2), including 15 m visibility stress condition

---

## 9. Duplicate Images

No duplicate detection performed yet (requires full image hash comparison). The dataset uses layout-based unique file names (`layout_XXX__layout_XXX_view_XX__light_X_haze_X.png`), suggesting each image is unique by layout+view+variant combination.

---

## 10. Class Gap Analysis: Six Target Classes vs Native Dataset

### Six target classes (required for final model)

| ID | Class | Native dataset support | Mapping verdict |
|----|-------|----------------------|-----------------|
| 0 | red_ball | No (only golf_ball, single ball type) | Forbidden to auto-map |
| 1 | blue_ball | No | Forbidden to auto-map |
| 2 | gate_left | No (single `gate` category) | Forbidden to auto-map |
| 3 | gate_right | No (single `gate` category) | Forbidden to auto-map |
| 4 | red_drum | No (single `drum`, no colour in metadata) | Forbidden to auto-map |
| 5 | blue_drum | No (single `drum`, no colour in metadata) | Forbidden to auto-map |

### Why automatic mapping is impossible

1. **No separate colour categories:** Dataset has single `gate` and single `drum` categories. Colours for drums and gates are NOT in metadata.jsonl object IDs.
2. **No gate component separation:** `gate` is annotated as a single object, not as left_post/right_post/top_bar.
3. **No ball colour distinction:** Only `golf_ball` exists (single type, no red/blue variants).
4. **Rulebook prohibition:** Master prompt explicitly forbids automatic mapping (gate→gate_left/gate_right, drum→red_drum/blue_drum, golf_ball→red_ball/blue_ball).

### Required action before training

A **colour-disambiguation workflow** or **additional annotation** is required:

- **Option A (metadata join):** If colour information exists in per-image JSON (`metadata/*.json`) but not in metadata.jsonl, join by `file_name`/`sample_id` to extract drum/gate colours.
- **Option B (additional annotation):** Manually annotate drum colour (red/blue), gate left/right posts, and ball colour (red/blue) on selected images.
- **Option C (subset selection):** Use flare colour data (available) as a proxy for colour-model development, but this does not solve drums/gates.

**No training will begin until this gap is resolved.**

---

## 11. Storage and Download Requirements

| Item | Value |
|------|-------|
| Total dataset size | 38 GB |
| Free disk space (C:) | ~97.6 GB |
| Safe for selective download | Yes |
| Safe for full download | Requires explicit user permission |
| Metadata-only download | Completed (README, .gitattributes, metadata.jsonl) |
| Image download | Not performed |

---

## 12. Limitations and Uncertainties

1. **Synthetic data:** Generated with Isaac Sim 5.1 + OceanSim. Not calibrated to a real competition venue. Real-water performance is not guaranteed.
2. **Visibility settings:** 80 m / 50 m / 15 m are simulation settings, not real-world calibrated distances.
3. **Colour gap:** Drum and gate colours not available in metadata.jsonl. Additional annotation or metadata join required.
4. **No model/runtime bundled:** Dataset does not include model checkpoints or inference runtime.
5. **No duplicates check performed:** Requires full image hash comparison (not done, no images downloaded).
6. **License:** MIT (confirmed from README YAML frontmatter).

---

## 13. Files Created / Modified

| File | Path |
|------|------|
| Dataset inspection script | `dataset_tools/inspect_dataset.py` |
| Inspection report (JSON) | `outputs/reports/dataset_inspection.json` |
| Dataset config | `configs/dataset.yaml` (documents class gap) |
| Classes config | `configs/classes.yaml` (defines six target classes) |

---

## 14. Next Steps (Phase 4 — Dataset Preparation)

1. Investigate whether per-image `metadata/*.json` contains drum/gate colour info (requires downloading small metadata files, not images).
2. Design colour-disambiguation workflow or define additional annotation requirements.
3. Implement annotation validation tools (bbox validity, class validity, duplicate detection).
4. Implement class mapping (manual, not automatic) from native categories + colour to six target classes.
5. Generate train/val/test split files preserving layout separation.
6. Produce class distribution and invalid annotation reports.
