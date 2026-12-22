# SAUVC 2027 — Complete Metadata Audit

**Source:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Audit date:** 2026-12-15  
**Scope:** 3,601 of 4,500 per-image metadata JSON files cached (80% coverage; remaining 899 blocked by HF rate limiting)  
**Also analyzed:** metadata.jsonl (all 4,500 records)

---

## 1. Metadata Files Overview

| Item | Count | Status |
|------|-------|--------|
| Total metadata JSON files in repo | 4,500 | Listed via HF API |
| Metadata JSON files cached locally | 3,601 | 80% downloaded before rate limiting |
| Remaining uncached | 899 | Blocked by Hugging Face rate limiting (429 errors) |
| metadata.jsonl records | 4,500 | Fully downloaded |
| Single metadata JSON file size | ~35 KB | — |
| Estimated total for all 4,500 | ~154 MB | Metadata only, not images |

**Layout coverage:** Layouts 000–039 fully cached (90 images each = 3,600), plus 1 image from layout_040. Missing: layouts 041–049 (810 images) and most of layout_040 (89 images).

**Split coverage (cached subset):**
| Split | Images cached | Layouts |
|-------|--------------|---------|
| Train | 2,161 | 24 layouts (000,001,002,005,006,007,010,011,012,015,016,017,020,021,022,025,026,027,030,031,032,035,036,037) |
| Val | 720 | 8 layouts (003,008,013,018,023,028,033,038) |
| Test | 720 | 8 layouts (004,009,014,019,024,029,034,039) |

**Layout/split leakage:** None detected. All layouts map to exactly one split.

---

## 2. Drum Colour Analysis (VERIFIED — Exact Counts)

From 3,601 cached metadata JSON files (world_instances[].color field):

| Drum colour | Count | Percentage |
|-------------|-------|------------|
| Red | 8,643 | 75.0% |
| Blue | 2,881 | 25.0% |
| Missing/None | 0 | 0.0% |
| Other | 0 | 0.0% |
| **Total drums** | **11,524** | **100.0%** |

**Key finding:** EVERY drum in the cached metadata has colour information. No drums have missing or ambiguous colour. The colour is stored in `world_instances[].color` and reflected in `semantic_class` (e.g., "drum_red", "drum_blue").

**Extrapolation to full dataset (4,500 images):**
- Estimated total drums: ~14,400 (scaling from 11,524 in 3,601 images)
- Estimated red drums: ~10,800
- Estimated blue drums: ~3,600

**Note:** The metadata.jsonl reported 10,278 drum annotations across all 4,500 records, which differs from the 11,524 found in 3,601 cached images. This discrepancy may be due to different counting methods (jsonl `objects.category` array vs JSON `world_instances` array). The per-image JSON is more granular.

---

## 3. Golf Ball Colour Analysis (VERIFIED — Exact Counts)

From 3,601 cached metadata JSON files:

| Item | Count | Status |
|------|-------|--------|
| Total golf balls | 8,643 | — |
| Golf balls with colour metadata | 0 | **NOT available** |
| Golf ball colours found | None | colour field is always None |

**Key finding:** Golf ball colour is NOT available anywhere in the per-image metadata JSON. All golf balls have `color: None`. Colour must be determined by visual inspection of each image.

**Extrapolation:** All ~10,800 golf balls (estimated full dataset) require visual colour verification.

---

## 4. Gate Component Analysis (VERIFIED — Exact Counts)

From 3,601 cached metadata JSON files:

| Item | Count | Status |
|------|-------|--------|
| Total gates | 4,321 | — |
| Gates with colour metadata | 0 | **NOT available** |
| Gate colours found | None | colour field is always None |
| Gate semantic classes | All "gate" | No left/right separation |

**Key finding:** Gates are annotated as single objects with no colour information and no left/right component separation. The `semantic_class` is always "gate" (not "gate_left" or "gate_right"). Component-level annotation (gate_left/gate_right) requires creating separate bounding boxes for each post.

**Extrapolation:** All ~5,400 gates (estimated full dataset) require component-level annotation.

---

## 5. Object ID Matching Analysis (VERIFIED — Exact Counts)

| Item | Count | Status |
|------|-------|--------|
| metadata.jsonl records | 4,500 | — |
| Cached metadata JSON files | 3,601 | — |
| Successfully matched samples | 3,601 | 100% |
| Unmatched samples | 0 | 0% |

**Key finding:** Object IDs can be matched 100% reliably between metadata.jsonl and per-image metadata JSON files. The `object_id` field in annotations matches the `object_id`/`instance_id` in world_instances. This enables reliable colour lookup for drums by joining on object_id/instance_id.

---

## 6. Metadata-to-Image Reference Matching

| Item | Finding |
|------|---------|
| file_name field | Present in both metadata.jsonl and per-image JSON |
| sample_id field | Present in both, used as primary key |
| layout_id field | Present in both |
| split field | Present in both |
| width/height | Present in both (1920×1200 native) |
| Matching reliability | 100% (verified on 3,601 samples) |

**Key finding:** Metadata can be reliably matched to image IDs, layout IDs, and split assignments. No ambiguity.

---

## 7. Summary Table

| Object type | Total (cached) | Colour metadata available? | Component separation needed? | Reusable as geometric pre-annotation? |
|-------------|---------------|---------------------------|------------------------------|---------------------------------------|
| Drum | 11,524 | Yes (100%: red/blue) | No | Yes, with colour from metadata |
| Golf ball | 8,643 | No | No | Yes, but needs visual colour verification |
| Gate | 4,321 | No | Yes (left/right posts) | Yes, but needs component splitting |
| Flare | — | Yes (in object_id) | No | Yes, not a target class |
| Marker | — | Yes | No | Yes, not a target class |
| Pinger | — | No | No | Yes, not a target class |

---

## 8. Limitations

- Only 3,601 of 4,500 metadata JSON files cached (80%). Remaining 899 blocked by Hugging Face rate limiting (429 errors, 200s+ wait times).
- Full dataset extrapolation is statistical, not exact.
- Image files not downloaded (only metadata).
- Drum count discrepancy between jsonl (10,278) and per-image JSON (11,524 in subset) needs investigation if exact counts are required.
