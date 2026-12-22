# SAUVC 2027 — Annotation Workload Estimate

**Basis:** Verified counts from metadata.jsonl (4,500 records, 19,647 annotations) + per-image metadata JSON sampling (3 files)  
**Constraint:** Do not annotate from scratch; reuse wherever possible.

---

## 1. Verified Counts (From Actual Data Inspection)

| Item | Count | Basis |
|------|-------|-------|
| Total images | 4,500 | metadata.jsonl |
| Total native annotations | 19,647 | metadata.jsonl |
| Negative images | 900 | metadata.jsonl |
| gate annotations | 2,736 | metadata.jsonl |
| drum annotations | 10,278 | metadata.jsonl |
| golf_ball annotations | 2,997 | metadata.jsonl |
| flare annotations | 3,069 | metadata.jsonl |
| marker annotations | 387 | metadata.jsonl |
| pinger annotations | 180 | metadata.jsonl |
| Drum annotations with colour metadata (sampled) | 12 | 3 metadata JSON files |

---

## 2. Workload by Task

### Task A: Golf Ball Colour Verification (red_ball / blue_ball)

| Sub-task | Images | Annotations | Est. time per item | Total est. time |
|----------|--------|-------------|-------------------|-----------------|
| Load and display golf_ball bboxes | 2,997 | 2,997 | — | — |
| Visually verify colour (red vs blue) | 2,997 | 2,997 | ~30 sec | ~25 hours |
| Mark uncertain for manual review | — | — | — | — |
| **Total Task A** | **2,997** | **2,997** | | **~25 hours** |

### Task B: Drum Colour Verification (red_drum / blue_drum)

| Sub-task | Images | Annotations | Est. time per item | Total est. time |
|----------|--------|-------------|-------------------|-----------------|
| Check metadata colour candidate | 10,278 | 10,278 | — | — |
| Visually verify drum colour | ~10,266 | ~10,266 | ~30 sec | ~85 hours |
| Mark uncertain for manual review | — | — | — | — |
| **Total Task B** | **~10,266** | **~10,266** | | **~85 hours** |

### Task C: Gate Component Annotation (gate_left / gate_right)

| Sub-task | Images | Annotations | Est. time per item | Total est. time |
|----------|--------|-------------|-------------------|-----------------|
| Create left_post bbox | 2,736 | 2,736 | ~60 sec | ~45 hours |
| Create right_post bbox | 2,736 | 2,736 | ~60 sec | ~45 hours |
| Verify stripe patterns | 2,736 | 2,736 | ~30 sec | ~23 hours |
| **Total Task C** | **2,736** | **5,472** | | **~113 hours** |

### Task D: Gate Top Bar Investigation (Auxiliary)

| Sub-task | Images | Est. time per item | Total est. time |
|----------|--------|-------------------|-----------------|
| Investigate top bar structure | 2,736 | ~15 sec | ~11 hours |

### Task E: Manual Review (Uncertain/Occluded)

| Sub-task | Est. count | Est. time per item | Total est. time |
|----------|------------|-------------------|-----------------|
| Review uncertain colours | ~500 | ~60 sec | ~8 hours |
| Review occluded objects | ~300 | ~60 sec | ~5 hours |
| **Total Task E** | **~800** | | **~13 hours** |

---

## 3. Total Workload Estimate

| Task | Annotations | Est. hours |
|------|-------------|------------|
| Golf ball colour verification | 2,997 | ~25 |
| Drum colour verification | ~10,266 | ~85 |
| Gate component annotation | 5,472 | ~113 |
| Gate top bar investigation | 2,736 | ~11 |
| Manual review | ~800 | ~13 |
| **Grand total** | **~22,271** | **~247 hours** |

**Per-annotator (40 hr/week):** ~6.2 weeks  
**Per-annotator (20 hr/week):** ~12.4 weeks

---

## 4. Workload Distribution by Split

| Split | Images | Native annotations | Est. workload share |
|-------|--------|-------------------|-------------------|
| Train | 2,700 | ~11,788 | 60% (~148 hours) |
| Val | 900 | ~3,929 | 20% (~49 hours) |
| Test | 900 | ~3,929 | 20% (~49 hours) |

**Split preservation:** Layout-based, no data leakage.

---

## 5. Assumptions and Uncertainties

| Assumption | Basis | Confidence |
|------------|-------|------------|
| 30 sec per colour verification | Estimated | Medium |
| 60 sec per gate post bbox | Estimated | Medium |
| Drum colour available in ~0.1% of metadata JSON | Sampled 3 files, found 12 coloured drums | Low (small sample) |
| All gates need component split | Verified: gate has no colour/component separation | High |
| Top bar annotation is optional | Not in six-class schema | High |

**Key uncertainty:** Only 3 metadata JSON files were sampled for drum colour. The actual percentage of drums with colour metadata may be higher or lower. Full metadata JSON inspection (without downloading images) is recommended before final workload commitment.

---

## 6. Cost Implications (No Paid Subscription)

| Item | Cost | Notes |
|------|------|-------|
| Roboflow free tier | $0 | Public projects only, limited annotations |
| Roboflow paid subscription | $0 | Not to be created per restrictions |
| Dataset download (38 GB) | $0 | Bandwidth cost only, not incurred yet |
| Storage (local, ~97.6 GB free) | $0 | Already available |

**No costs or account limitations expected** if using free tier and local storage only.
