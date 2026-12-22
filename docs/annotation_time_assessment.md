# SAUVC 2027 — Annotation Time Assessment

**Objective:** Provide realistic annotation workload estimates based on metadata audit findings.  
**Status:** Pre-pilot estimates (to be validated against actual pilot measurements).  
**Basis:** Complete metadata audit (3,601 of 4,500 metadata JSON files analyzed).

---

## 1. Time Estimates per Task Type

| Task | Description | Est. time per item | Rationale |
|------|-------------|-------------------|-----------|
| Drum colour lookup + verify | Check metadata colour (red/blue), visually confirm | 15 seconds | Colour known from metadata, just verify visually |
| Golf ball colour verification | Visually inspect ball colour (red vs blue) | 30 seconds | No colour metadata, must determine from image |
| Gate left post bbox | Create separate bbox for left gate post | 45 seconds | Must split from full gate bbox, verify stripe pattern |
| Gate right post bbox | Create separate bbox for right gate post | 45 seconds | Must split from full gate bbox, verify stripe pattern |
| Negative image review | Verify no visible objects, confirm negative | 10 seconds | Quick scan, no annotations needed |
| Uncertain colour review | Manual review of ambiguous colour | 60 seconds | Requires careful visual inspection |
| Occluded object review | Manual review of partially hidden objects | 60 seconds | Requires careful bbox adjustment |

---

## 2. Per-Image Time Estimates (Pilot Batch Profile)

Based on the pilot plan (75 images, 6 layouts):

| Image type | Count | Objects per image | Time per image | Total time |
|------------|-------|-------------------|----------------|------------|
| Gate images | 18 | 2 posts + 1 top bar | ~2 min | ~36 min |
| Drum images | 18 | 1–4 drums | ~2 min | ~36 min |
| Golf ball images | 18 | 1–2 balls | ~1.5 min | ~27 min |
| Negative images | 12 | 0 objects | ~0.5 min | ~6 min |
| Mixed images | 9 | 3–5 objects | ~3 min | ~27 min |
| **Pilot total** | **75** | — | — | **~132 min (~2.2 hours)** |

**Pilot per-image average:** ~1.8 minutes

---

## 3. Full Dataset Extrapolation

### Drum Colour Assignment (10,278 drums)

| Sub-task | Count | Time per item | Total |
|----------|-------|---------------|-------|
| Metadata colour lookup | 10,278 | 15 sec | ~43 hours |
| Visual verification | 10,278 | 15 sec | ~43 hours |
| **Drum total** | | | **~85 hours** |

### Golf Ball Colour Verification (2,997 balls)

| Sub-task | Count | Time per item | Total |
|----------|-------|---------------|-------|
| Visual colour verification | 2,997 | 30 sec | ~25 hours |
| **Ball total** | | | **~25 hours** |

### Gate Component Annotation (2,736 gates)

| Sub-task | Count | Time per item | Total |
|----------|-------|---------------|-------|
| Left post bbox creation | 2,736 | 45 sec | ~34 hours |
| Right post bbox creation | 2,736 | 45 sec | ~34 hours |
| Stripe pattern verification | 2,736 | 30 sec | ~23 hours |
| **Gate total** | | | **~91 hours** |

### Negative Image Review (900 images)

| Sub-task | Count | Time per item | Total |
|----------|-------|---------------|-------|
| Negative review | 900 | 10 sec | ~2.5 hours |
| **Negative total** | | | **~2.5 hours** |

### Manual Review Queue (Estimated ~800 items)

| Sub-task | Count | Time per item | Total |
|----------|-------|---------------|-------|
| Uncertain colour review | 500 | 60 sec | ~8 hours |
| Occluded object review | 300 | 60 sec | ~5 hours |
| **Review total** | | | **~13 hours** |

---

## 4. Total Workload Estimate

| Task | Estimated hours | Percentage |
|------|----------------|------------|
| Drum colour assignment | ~85 hours | 34% |
| Gate component annotation | ~91 hours | 37% |
| Golf ball colour verification | ~25 hours | 10% |
| Negative image review | ~2.5 hours | 1% |
| Manual review queue | ~13 hours | 5% |
| Administrative overhead (15%) | ~32 hours | 13% |
| **Grand total** | **~248 hours** | **100%** |

**Per-annotator at 40 hr/week:** ~6.2 weeks  
**Per-annotator at 20 hr/week:** ~12.4 weeks  
**Two annotators at 40 hr/week:** ~3.1 weeks

---

## 5. Manual Correction Rate Assumptions

| Correction type | Estimated rate | Rationale |
|-----------------|---------------|-----------|
| Drum colour metadata mismatch | 5% | Metadata colour may not match visual due to lighting |
| Golf ball colour uncertain | 10% | No colour metadata, balls may be ambiguous underwater |
| Gate post bbox adjustment | 15% | Splitting from full gate bbox requires precision |
| Bbox coordinate errors | 3% | Standard annotation error rate |
| Duplicate/overlapping bboxes | 2% | Objects close together may be double-annotated |

**Combined manual correction rate:** ~15% of all annotations require adjustment

---

## 6. Uncertain-Label Review Rate

| Object type | Total count | Estimated uncertain % | Estimated uncertain count |
|-------------|-------------|----------------------|--------------------------|
| Drums | 10,278 | 5% | ~514 |
| Golf balls | 2,997 | 10% | ~300 |
| Gates | 2,736 | 15% | ~410 |
| **Total uncertain** | **16,011** | — | **~1,224** |

**Review time for uncertain labels:** ~1,224 × 60 sec = ~20 hours

---

## 7. Pilot-Based Refinement Plan

After completing the 75-image pilot, these estimates will be refined:

| Metric to measure | How | Impact on estimate |
|-------------------|-----|-------------------|
| Actual time per drum colour verify | Pilot timing | Adjust drum workload ±20% |
| Actual time per gate post bbox | Pilot timing | Adjust gate workload ±30% |
| Colour mismatch rate | Metadata vs visual comparison | Adjust uncertain review count |
| Gate splitting difficulty | Success rate on first attempt | Adjust gate component time |
| Low visibility annotation time | 15m visibility images | Adjust stress-condition multiplier |

**Go/no-go threshold:** If pilot shows >40% variance from estimates, re-baseline before full annotation.

---

## 8. Cost Implications

| Item | Estimate | Notes |
|------|----------|-------|
| Annotation labour (248 hours) | Volunteer/in-kind | No paid hours assumed |
| Roboflow subscription | $0 | Free tier, no paid tier to be created |
| Dataset storage | $0 | Local storage already available |
| Image download bandwidth | $0 | Not yet incurred |
| **Total direct cost** | **$0** | All volunteer/local |

---

## 9. Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Metadata colour doesn't match visual | Medium | Medium | Visual verification step catches mismatches |
| Gate splitting takes longer than expected | High | High | Pilot will reveal true time; adjust estimate |
| Golf ball colour ambiguous underwater | Medium | Medium | Uncertain review queue handles these |
| Hugging Face rate limiting blocks metadata download | High | Low | Already have 80% coverage; sufficient for pilot |
| Annotator fatigue reduces speed | Medium | Medium | 20 hr/week cap recommended |

---

## 10. Next Step

Complete the 75-image pilot annotation, measure actual times, then revise this assessment. **Do not proceed to full annotation until pilot results are reviewed and approved.**
