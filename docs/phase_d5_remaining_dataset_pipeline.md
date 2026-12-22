# SAUVC Phase D.5 — Remaining Dataset Batch Pipeline

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Report date:** 2026-12-16  
**Status:** DOCUMENTATION ONLY — no downloads, no Roboflow modifications

---

## 1. Remaining Dataset Overview

| Metric | Value |
|--------|-------|
| Total dataset images | ~4,500 |
| Dataset size | 38 GB |
| Already downloaded (pilot) | 70 images (~132.59 MB) |
| Remaining to download | ~4,430 images |
| Download status | **Not started** (requires explicit approval) |

---

## 2. Eight-Batch Plan

| Batch | Name | Target Class(es) | Est. Images | Priority | Method | Human Review |
|-------|------|-----------------|-------------|----------|--------|--------------|
| 1 | drum_colour_verification | red_drum/blue_drum | ~500 | High | Metadata-assisted proposals | Visual colour confirmation |
| 2 | gate_component_verification | gate_left/gate_right | ~500 | High | Gate split + stripe pattern | Verify left=red+black, right=green+black |
| 3 | ball_colour_verification | red_ball/blue_ball | ~300 | High | Visual colour confirmation | Verify red vs blue |
| 4 | flare_detection | orange_flare/red_flare/yellow_flare/blue_flare | ~1,000 | High | New class annotation | Verify colour and shape |
| 5 | golf_ball_detection | golf_ball | ~300 | High | New class annotation | Verify white ball on flare top |
| 6 | surfacing_square_detection | surfacing_square | ~500 | High | New class annotation | Verify frame and blue markers |
| 7 | qualification_gate_detection | qualification_gate | ~500 | High | New class annotation | Verify orange markings |
| 8 | negative_images | None (empty background) | ~830 | Medium | Negative image verification | Confirm no target objects |
| **Total** | | | **~4,430** | | | |

---

## 3. Metadata-Assisted Candidate Annotations

### Reliable Metadata Sources

| Metadata Field | Reliable For | Verification Status |
|----------------|--------------|---------------------|
| `world_instances[].color` (drums) | red_drum/blue_drum class | Verified on 3,601 cached files (8,643 red, 2,881 blue) |
| `metadata.jsonl` category_id | Object category (gate, drum, etc.) | Verified on 3,601 samples (100% match) |
| `metadata.jsonl` object_id → per-image JSON | Object instance matching | Verified on 3,601 samples (100% match) |

### Not Reliable Without Visual Verification

| Metadata Field | Not Reliable For | Reason |
|----------------|------------------|--------|
| Gate colour | gate_left/gate_right | Always None in metadata |
| Golf ball colour | red_ball/blue_ball | Always None in metadata |
| Drum colour (without visual check) | red_drum/blue_drum | Candidate only; must be visually confirmed |

**Strategy:** Use metadata colour for drum class proposals only. All drum colour assignments require human visual confirmation before approval.

---

## 4. Deterministic vs Human-Dependent Processing

### Deterministic (Automated)

| Task | Method | Human Review Required |
|------|--------|----------------------|
| Image download from Hugging Face | `huggingface_hub.hf_hub_download` | No |
| Image format validation | Check file signature, dimensions | No |
| Bbox format validation | Check 5 fields, class ID 0–12, coords in [0,1] | No |
| Duplicate detection | Compare filenames against existing uploads | No |
| Negative image identification | Empty label file | No (but confirm visually) |
| Metadata colour lookup (drums) | `world_instances[].color` join | Yes (visual confirm) |

### Human-Dependent (Cannot Automate)

| Task | Reason |
|------|--------|
| Ball colour (red vs blue) | No colour metadata; HSV unreliable |
| Gate left/right identity | Stripe pattern verification required |
| Drum colour confirmation | Metadata is candidate only |
| New class annotation (flares, golf ball, etc.) | No existing proposals |
| Uncertain object classification | Ambiguous cases |
| Negative image confirmation | Verify no objects present |

---

## 5. Batch Pipeline Design

### Batch Structure

```
batch_NNN/
├── images/
│   └── {split}/
│       └── {filename}.png
├── labels/
│   └── {split}/
│       └── {filename}.txt
├── metadata/
│   └── {filename}.json
├── batch_report.json
└── batch_manifest.json
```

### Batch Processing Steps

| Step | Action | Tool | Output |
|------|--------|------|--------|
| 1 | Select batch images from manifest | Python script | Image list |
| 2 | Download images from Hugging Face | `hf_hub_download` | Image files |
| 3 | Download metadata from Hugging Face | `hf_hub_download` | Metadata JSON |
| 4 | Generate candidate annotations | Metadata join + rules | YOLO label files |
| 5 | Technical validation | Bbox validity, class ID range | Validation report |
| 6 | Duplicate detection | Filename comparison | Duplicate report |
| 7 | Split assignment | Predefined split mapping | Split verification |
| 8 | Generate batch report | Aggregation | Batch report JSON |
| 9 | Upload to Roboflow (pending approval) | `project.upload()` | Upload results |

### Resumability

| Scenario | Recovery Action |
|----------|-----------------|
| Download interrupted | Re-download missing files; skip existing |
| Annotation generation interrupted | Regenerate for missing images; skip completed |
| Upload interrupted | Check `project.search()` for uploaded images; skip duplicates |
| Batch partially reviewed | Review only unreviewed images in Roboflow Annotate |

### Duplicate Prevention

| Check | Method |
|-------|--------|
| Against pilot images | Compare filenames against 70 pilot image names |
| Against Roboflow project | `project.search()` returns existing image names |
| Within batch | Compare filenames within batch set |
| Across batches | Maintain cumulative manifest of uploaded images |

### Split Preservation

| Split | Source | Assignment Method |
|-------|--------|-------------------|
| train | Manifest `split` field | Preserve original assignment |
| val | Manifest `split` field | Preserve original assignment |
| test | Manifest `split` field | Preserve original assignment |

**No resplitting.** Original manifest split assignments are preserved.

---

## 6. Audit Logging

### Per-Batch Report Fields

| Field | Description |
|-------|-------------|
| batch_id | Unique batch identifier |
| timestamp | Batch processing start time |
| images_downloaded | Count |
| images_failed | Count + filenames |
| annotations_generated | Count |
| annotations_validated | Count |
| duplicates_skipped | Count + filenames |
| negative_images | Count |
| uncertain_cases | Count + filenames |
| quality_check_results | Pass/fail per check |
| next_batch_recommended | Yes/No |

### Audit Trail

| Event | Logged | Location |
|-------|--------|----------|
| Image download | Yes | Batch report |
| Annotation generation | Yes | Batch report |
| Validation result | Yes | Batch report |
| Upload to Roboflow | Yes | Batch report |
| Human review decision | Pending (Roboflow Annotate) | Future integration |

---

## 7. Output File

- `docs/phase_d5_remaining_dataset_pipeline.md` (this file)

**No downloads performed. No Roboflow modifications. No labels generated as ground truth.**
