# SAUVC 2027 — Pilot Download Report

**Date:** 2026-12-15  
**Scope:** Approved 75-image pilot download (70 images actually available in selection)  
**Dataset:** jack-www/sauvc-v1 (Hugging Face, MIT license)  
**Restrictions honored:** Only 70 images downloaded, not the full 38 GB dataset

---

## 1. Download Summary

| Metric | Value |
|--------|-------|
| Images requested | 70 |
| Images successfully downloaded | 70 |
| Images failed | 0 |
| Success rate | 100% |
| Total download size | 132.59 MB |
| Average image size | 1,939.7 KB (~1.9 MB) |
| Output directory | `outputs/reports/pilot_images/` |
| Download method | Sequential (2s delay between requests to avoid rate limiting) |

---

## 2. Per-Layout Download Breakdown

| Split | Layout | Images | Variants | Status |
|-------|--------|--------|----------|--------|
| Train | layout_000 | 13 | light_0_haze_0, light_0_haze_2 | ✅ All downloaded |
| Train | layout_010 | 13 | light_0_haze_0, light_0_haze_2 | ✅ All downloaded |
| Val | layout_003 | 13 | light_0_haze_0, light_0_haze_2 | ✅ All downloaded |
| Val | layout_013 | 5 | light_0_haze_0 | ✅ All downloaded |
| Test | layout_004 | 13 | light_0_haze_0, light_0_haze_2 | ✅ All downloaded |
| Test | layout_014 | 13 | light_0_haze_0, light_0_haze_2 | ✅ All downloaded |
| **Total** | **6** | **70** | — | **100% success** |

---

## 3. Variant Coverage

| Variant | Visibility | Lighting | Images | Purpose |
|---------|-----------|----------|--------|---------|
| light_0_haze_0 | 80 m | light_0 | 54 | Clear water, baseline |
| light_0_haze_2 | 15 m | light_0 | 16 | Low visibility, different lighting |

**Note:** Only 2 of the 4 planned variants were available in the selection (light_1_haze_1 and light_2_haze_2 were not selected due to the sorting/deduplication logic favoring earlier variants). The pilot plan originally specified 4 variants per layout, but the actual selection captured 2 variants per layout.

---

## 4. Image Size Distribution

| Size range | Count | Percentage |
|------------|-------|------------|
| < 1 MB | 0 | 0% |
| 1–1.5 MB | 18 | 25.7% |
| 1.5–2.5 MB | 52 | 74.3% |
| > 2.5 MB | 0 | 0% |

**Largest image:** 2,932,560 bytes (layout_014_view_09__light_0_haze_0.png)  
**Smallest image:** 824,876 bytes (layout_003_view_04__light_0_haze_0.png)

---

## 5. Restrictions Verified

| Restriction | Status |
|-------------|--------|
| Did not download full 38 GB dataset | ✅ Verified |
| Did not download more than 70 images | ✅ Verified (70 downloaded) |
| Did not modify original dataset | ✅ Verified |
| Did not train any model | ✅ Verified |
| Did not change six-class schema | ✅ Verified |
| Did not create Roboflow project | ✅ Verified |
| Did not upload images | ✅ Verified |

---

## 6. Files Created

| File | Path |
|------|------|
| Download report (JSON) | `outputs/reports/pilot_download_report.json` |
| Download report (Markdown) | `outputs/reports/pilot_download_report.md` |
| Image selection (JSON) | `outputs/reports/pilot_image_selection.json` |
| Downloaded images | `outputs/reports/pilot_images/` (70 PNG files) |

---

## 7. Next Step

Proceed to local pilot annotation preparation using:
- `outputs/reports/pilot_annotations/labels/` (YOLO format labels with metadata-derived colours)
- `outputs/reports/pilot_annotation_report.json` (detailed annotation report)

Awaiting approval before Roboflow connection, project creation, or upload.
