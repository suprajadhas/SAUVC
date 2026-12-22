# SAUVC Phase D.5 — Preprocessing Comparison

**Project:** SAUVC Autonomous Underwater Vehicle AI System  
**Competition:** SAUVC 2027, rulebook v2027.4.1  
**Report date:** 2026-12-16  
**Status:** DOCUMENTATION AND TEST RESULTS — no configuration changes

---

## 1. Preprocessing Configuration Comparison

### Local Pipeline (`configs/preprocessing.yaml`)

| Setting | Value |
|---------|-------|
| Target width | 640 |
| Target height | 640 |
| Preserve aspect ratio | Yes (letterbox) |
| Pad color | [114, 114, 114] BGR |
| Interpolation | Linear |
| Input space | BGR |
| Model space | RGB |
| Normalize | Yes (ImageNet mean/std) |
| Scale | 1/255 |
| Output layout | NCHW |
| Output dtype | float32 |

### Roboflow Project Preprocessing

| Setting | Value |
|---------|-------|
| Target width | 512 |
| Target height | 512 |
| Resize format | Stretch to (distorts aspect ratio) |
| Auto-orient | Enabled |
| Pad color | None |
| Interpolation | Unknown |

---

## 2. Comparison Test Results

### Test Method

Tested on 3 pilot images (1920×1200, aspect ratio 1.6). Compared local letterbox resize vs Roboflow stretch resize, including bounding box coordinate transformation.

### Results Summary

| Metric | Local (640×640 letterbox) | Roboflow (512×512 stretch) |
|--------|---------------------------|---------------------------|
| Output dimensions | 640×640 | 512×512 |
| Output aspect ratio | 1.0 (square canvas) | 1.0 (square canvas) |
| Content aspect ratio preserved | **Yes** (with padding) | **No** (content stretched) |
| Padding applied | Yes [114,114,114] BGR | No |
| Content distortion | None | Yes (non-uniform scaling) |
| Bbox transform | Scale + pad offset | Direct scale (non-uniform) |
| Bbox distortion | Minimal (only scale) | Significant (x and y scaled differently) |

### Sample BBox Transformation (test bbox: center 0.5,0.5, size 0.1,0.1)

| | Local (640×640 letterbox) | Roboflow (512×512 stretch) |
|---|---|---|
| x_center | 0.500000 | 1.875000 |
| y_center | 0.500000 | 1.171875 |
| width | 0.100000 | 0.375000 |
| height | 0.062500 | 0.234375 |

**Finding:** Roboflow stretch produces bbox coordinates outside [0,1] range when images are not square, indicating severe coordinate distortion. Local letterbox preserves normalized coordinates within valid range.

---

## 3. Impact Analysis

### Aspect Ratio Distortion

| Scenario | Local (Letterbox) | Roboflow (Stretch) |
|----------|-------------------|-------------------|
| 1920×1200 image (AR 1.6) | Content scaled to 640×400, padded to 640×640 | Content stretched to 512×512 (24% horizontal compression, 57% vertical compression) |
| Gate posts | Circular objects remain circular | Circles become ellipses |
| Drums | Cylindrical shape preserved | Cylinders distorted |
| Bounding boxes | Uniform scale, valid normalized coords | Non-uniform scale, coords may exceed [0,1] |

### Bounding Box Coordinate Transformation

**Local letterbox:**
- Scale = min(target_w/orig_w, target_h/orig_h)
- Pad added equally on both sides
- Bbox: scale × original_coords + pad_offset, then normalize by target size
- Result: valid normalized coordinates [0,1]

**Roboflow stretch:**
- Scale x = target_w / orig_w, Scale y = target_h / orig_h (independent)
- No padding
- Bbox: orig_coords × scale_x, orig_coords × scale_y, then normalize
- Result: coordinates can exceed [0,1] for non-square images

### Image Orientation (Auto-Orient)

| | Local | Roboflow |
|---|---|---|
| Auto-orient | Not specified (disabled) | Enabled |
| EXIF orientation handling | None | Applied before resize |

**Impact:** Roboflow auto-orient may rotate/flip images based on EXIF metadata. Local pipeline does not handle EXIF orientation. This could cause object misalignment between training and inference if images contain EXIF orientation tags.

---

## 4. Recommended Final Preprocessing Configuration

| Setting | Recommended Value | Rationale |
|---------|-------------------|-----------|
| Target width | 640 | Matches local pipeline, YOLO standard |
| Target height | 640 | Matches local pipeline, YOLO standard |
| Preserve aspect ratio | Yes (letterbox) | Prevents object distortion |
| Pad color | [114, 114, 114] BGR | YOLO standard, already configured |
| Interpolation | Linear | Already configured, good quality/speed tradeoff |
| Auto-orient | **Enable** | Matches Roboflow, handles EXIF |
| Input space | BGR | OpenCV default |
| Model space | RGB | YOLO expects RGB |
| Normalize | Yes (ImageNet) | Standard for pretrained models |
| Enhancement | Disabled | Colour preservation (rulebook §4) |

**Consistency Plan:**
1. Use local 640×640 letterbox preprocessing for both training and inference
2. Enable auto-orient to match Roboflow behavior
3. If Roboflow-exported data is used, regenerate `data.yaml` locally with 640×640 letterbox settings
4. Verify config hash consistency at pipeline boundaries (existing `get_config_hash()` method)

---

## 5. Output File

- `docs/phase_d5_preprocessing_comparison.md` (this file)

**No configuration changes made. No Roboflow settings modified.**
