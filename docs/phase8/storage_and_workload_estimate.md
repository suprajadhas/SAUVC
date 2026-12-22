# SAUVC 2027 — Storage and Workload Estimate (Phase 8)

**Date:** 2026-12-15  
**Dataset:** jack-www/sauvc-v1 (4,500 total images)  
**Pilot Size:** 70 images  
**Status:** Estimates based on pilot measurements

---

## 1. Storage Requirements

### 1.1 Dataset Images

| Item | Value | Basis |
|------|-------|-------|
| Total dataset size (reported) | 38 GB | README.md |
| Images per GB (reported) | ~118 images/GB | 4,500 / 38 |
| Pilot download size | 132.59 MB | Actual measurement |
| Pilot images | 70 | Actual |
| Pilot average image size | 1.94 MB | 132.59 MB / 70 |
| Estimated full dataset (pilot rate) | ~8.73 GB | 4,500 × 1.94 MB |
| Estimated full dataset (reported) | 38 GB | README.md |

**Note:** The reported 38 GB may include all variants and metadata. The pilot download rate (~2 MB/image) suggests actual image storage is closer to 8-9 GB for 4,500 images.

### 1.2 Annotation Storage

| Item | Value | Basis |
|------|-------|-------|
| Pilot annotations | 353 | Actual |
| Annotations per image | ~5.04 | 353 / 70 |
| Estimated total annotations (4,500) | ~22,692 | 4,500 × 5.04 |
| Bytes per YOLO annotation | ~30 bytes | Estimated |
| Total YOLO label storage | ~675 KB | 22,692 × 30 bytes |
| Review data JSON | ~1-2 MB | Estimated |

### 1.3 Total Storage Requirements

| Component | Estimated Size |
|-----------|----------------|
| Dataset images (selective download) | ~8-9 GB |
| YOLO label files | <1 MB |
| Review data JSON | ~1-2 MB |
| Annotated images (with boxes) | ~8-9 GB (same as source) |
| Contact sheets | ~5-10 MB |
| **Total estimated storage** | **~17-20 GB** |

---

## 2. Workload Estimates

### 2.1 Per-Image Processing Times

| Task | Time per Image | Basis |
|------|---------------|-------|
| Dataset download | ~30 seconds | Pilot measurement |
| Automatic annotation | ~5 seconds | Automated |
| Technical validation | ~2 seconds | Automated |
| Drum colour verification | 15 seconds | Human review |
| Golf ball colour verification | 30 seconds | Human review |
| Gate component annotation | 45 seconds | Human review |
| Negative image confirmation | 10 seconds | Human review |
| **Total per image (estimated)** | **~2.1 minutes** | Pilot-derived |

### 2.2 Total Workload for 4,500 Images

| Task | Total Time |
|------|------------|
| Dataset download | ~37 hours |
| Automatic annotation | ~6 hours |
| Technical validation | ~2 hours |
| Drum colour verification (10,800 drums) | ~45 hours |
| Golf ball colour verification (10,800 balls) | ~90 hours |
| Gate component annotation (5,400 gates) | ~135 hours |
| Negative image confirmation (900 images) | ~2.5 hours |
| **Total estimated workload** | **~378 hours** |

### 2.3 Workload by Task Type

| Task | Hours | Percentage |
|------|-------|------------|
| Gate component annotation | ~135 | 36% |
| Drum colour verification | ~45 | 12% |
| Golf ball colour verification | ~90 | 24% |
| Dataset download | ~37 | 10% |
| Automatic annotation | ~6 | 2% |
| Technical validation | ~2 | 1% |
| Negative image review | ~2.5 | 1% |
| **Total** | **~378** | **100%** |

### 2.4 Workload by Split

| Split | Images | Estimated Hours |
|-------|--------|-----------------|
| Train (~2,700) | 2,700 | ~227 hours |
| Val (~900) | 900 | ~76 hours |
| Test (~900) | 900 | ~76 hours |
| **Total** | **4,500** | **~379 hours** |

---

## 3. Human Review Time Breakdown

### 3.1 Per-Object Review Times

| Object Type | Count (pilot) | Time per Object | Total Time (pilot) |
|-------------|---------------|-----------------|--------------------|
| red_drum | 154 | 15 seconds | ~6.4 hours |
| blue_drum | 52 | 15 seconds | ~2.2 hours |
| gate_left | 45 | 45 seconds | ~3.4 hours |
| gate_right | 45 | 45 seconds | ~3.4 hours |
| red_ball | 44 | 30 seconds | ~2.2 hours |
| blue_ball | 13 | 30 seconds | ~1.1 hours |
| **Total** | **353** | | **~18.7 hours** |

### 3.2 Extrapolation to Full Dataset

| Object Type | Pilot Count | Per Image | Full Dataset Estimate | Total Time |
|-------------|-------------|-----------|----------------------|------------|
| red_drum | 154 | 2.2/image | ~9,900 | ~41 hours |
| blue_drum | 52 | 0.7/image | ~3,342 | ~14 hours |
| gate_left | 45 | 0.6/image | ~2,892 | ~36 hours |
| gate_right | 45 | 0.6/image | ~2,892 | ~36 hours |
| red_ball | 44 | 0.6/image | ~2,828 | ~24 hours |
| blue_ball | 13 | 0.2/image | ~835 | ~7 hours |
| **Total** | **353** | **5.0/image** | **~22,692** | **~158 hours** |

---

## 4. Schedule Estimates

| Schedule | Hours/Week | Weeks | Months |
|----------|------------|-------|--------|
| Single annotator (20 hr/week) | 20 | ~19 | ~4.4 |
| Single annotator (40 hr/week) | 40 | ~9.5 | ~2.2 |
| Two annotators (40 hr/week each) | 80 | ~4.7 | ~1.1 |

---

## 5. Storage vs. Download Trade-off

| Option | Download Size | Time (10 Mbps) | Time (100 Mbps) | Notes |
|--------|--------------|----------------|-----------------|-------|
| Full dataset | 38 GB | ~8.4 hours | ~51 minutes | Download everything |
| Selective (images only) | ~8.7 GB | ~1.9 hours | ~12 minutes | Download only images |
| Selective (metadata only) | ~0.15 GB | ~2 minutes | ~12 seconds | Download metadata only |

**Recommendation:** Download images selectively per batch (~8.7 GB total) rather than full dataset (38 GB).

---

## 6. Cost Estimates

| Item | Cost | Notes |
|------|------|-------|
| Annotation labour (378 hours) | Volunteer/in-kind | No paid hours assumed |
| Storage (local, ~20 GB) | $0 | Existing storage |
| Dataset download bandwidth | $0 | Not yet incurred |
| Roboflow subscription | $0 | Free tier, no paid tier |
| **Total direct cost** | **$0** | All volunteer/local |

---

## 7. Bottleneck Analysis

| Bottleneck | Time | Mitigation |
|------------|------|------------|
| Gate component annotation | ~135 hours | Use semi-automatic post detection |
| Golf ball colour verification | ~90 hours | Improve HSV classification |
| Dataset download | ~37 hours | Download selectively per batch |
| Drum colour verification | ~45 hours | Improve metadata colour accuracy |

**Primary bottleneck:** Gate component annotation (~36% of total time)

---

## 8. Recommendations

1. **Download selectively:** Only download images for current batch (~2 MB/image)
2. **Prioritize drums:** Drum colour is already in metadata, fastest to verify
3. **Batch by layout:** Process all variants of a layout together for efficiency
4. **Limit daily annotation:** Cap at 20 hours/week to prevent annotator fatigue
5. **Use two annotators:** Reduces total calendar time to ~1.1 months
6. **Validate pilot first:** Ensure pilot review quality before scaling
