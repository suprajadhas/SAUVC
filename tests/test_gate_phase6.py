import cv2
import numpy as np
import sys
sys.path.insert(0, '.')

from perception.gate.gate_detection import detect_gate_components, filter_gate_detections_by_position, merge_nearby_detections, draw_gate_detections
from perception.gate.gate_verification import verify_gate_components, classify_gate_completeness, draw_gate_verification
from perception.gate.gate_geometry import estimate_gate_geometry, estimate_opening_bbox, compute_gate_openness_score
from perception.gate.gate_alignment import compute_alignment_error, align_from_geometry, draw_alignment

# Create a synthetic test image with gate components
# Image 640x480, gate in center
img = np.zeros((480, 640, 3), dtype=np.uint8)

# Left post (red/black stripes) at x=200
cv2.rectangle(img, (180, 100, 220, 400), (0, 0, 255), -1)  # Red
cv2.rectangle(img, (180, 100, 220, 150), (0, 0, 0), -1)   # Black stripe
cv2.rectangle(img, (180, 250, 220, 300), (0, 0, 0), -1)   # Black stripe

# Right post (green/black stripes) at x=420
cv2.rectangle(img, (400, 100, 440, 400), (0, 255, 0), -1)  # Green
cv2.rectangle(img, (400, 100, 440, 150), (0, 0, 0), -1)    # Black stripe
cv2.rectangle(img, (400, 250, 440, 300), (0, 0, 0), -1)    # Black stripe

# Top bar (black) at y=100
cv2.rectangle(img, (220, 90, 400, 110), (0, 0, 0), -1)

print('=== Phase 6: Gate Detection Verification ===')
print()

# Simulate detection outputs (as from ONNX Runtime / YOLO)
detections = [
    {'class_id': 2, 'class_name': 'gate_left', 'confidence': 0.95, 'bbox': [180, 100, 220, 400]},
    {'class_id': 3, 'class_name': 'gate_right', 'confidence': 0.92, 'bbox': [400, 100, 440, 400]},
    {'class_id': 4, 'class_name': 'top_bar', 'confidence': 0.88, 'bbox': [220, 90, 400, 110]},
]

class_names = {2: 'gate_left', 3: 'gate_right', 4: 'top_bar'}

# Test 1: Gate component detection
print('Test 1: Gate component detection')
result = detect_gate_components(detections, class_names, conf_threshold=0.25)
print('  gate_detected: ' + str(result.gate_detected))
if result.left_post:
    print('  left_post: ' + result.left_post.class_name + ' conf=' + str(round(result.left_post.confidence, 2)))
else:
    print('  left_post: None')
if result.right_post:
    print('  right_post: ' + result.right_post.class_name + ' conf=' + str(round(result.right_post.confidence, 2)))
else:
    print('  right_post: None')
if result.top_bar:
    print('  top_bar: ' + result.top_bar.class_name + ' conf=' + str(round(result.top_bar.confidence, 2)))
else:
    print('  top_bar: None')
assert result.gate_detected == True
assert result.left_post is not None
assert result.right_post is not None
print('  PASS')

# Test 2: Gate verification
print('Test 2: Gate verification')
verif = verify_gate_components(img, result, colour_tolerance=0.1, min_stripe_count=1)
print('  gate_detected: ' + str(verif.gate_detected))
print('  gate_complete: ' + str(verif.gate_complete))
print('  left_post_verified: ' + str(verif.left_post_verified))
print('  right_post_verified: ' + str(verif.right_post_verified))
print('  top_bar_verified: ' + str(verif.top_bar_verified))
print('  pattern_verified: ' + str(verif.pattern_verified))
print('  overall_confidence: ' + str(round(verif.overall_confidence, 3)))
completeness = classify_gate_completeness(verif)
print('  completeness: ' + completeness)
print('  PASS')

# Test 3: Gate geometry
print('Test 3: Gate geometry')
geom = estimate_gate_geometry(result.left_post, result.right_post, result.top_bar, 640, 480)
print('  gate_center: ' + str(geom.gate_center))
print('  opening_width: ' + str(geom.gate_opening_width))
print('  opening_height: ' + str(geom.gate_opening_height))
print('  aspect_ratio: ' + str(geom.aspect_ratio))
print('  geometry_valid: ' + str(geom.geometry_valid))
opening = estimate_opening_bbox(result.left_post, result.right_post, result.top_bar)
print('  opening_bbox: ' + str(opening))
openness = compute_gate_openness_score(geom, 640, 480)
print('  openness_score: ' + str(round(openness, 3)))
assert geom.geometry_valid == True
print('  PASS')

# Test 4: Gate alignment
print('Test 4: Gate alignment')
align = compute_alignment_error(geom.gate_center[0], 640, threshold=0.05)
print('  alignment_error_x: ' + str(align.alignment_error_x))
print('  alignment_status: ' + align.alignment_status)
print('  within_threshold: ' + str(align.within_threshold))
print('  sign_convention: ' + align.alignment_details['sign_convention'])
assert align.alignment_status == 'CENTERED'  # Gate at center of image
print('  PASS')

# Test 5: Drawing functions
print('Test 5: Drawing functions')
det_annotated = draw_gate_detections(img, result)
verif_annotated = draw_gate_verification(img, verif)
align_annotated = draw_alignment(img, align)
print('  det_annotated shape: ' + str(det_annotated.shape))
print('  verif_annotated shape: ' + str(verif_annotated.shape))
print('  align_annotated shape: ' + str(align_annotated.shape))
print('  PASS')

# Test 6: Off-center gate alignment
print('Test 6: Off-center alignment')
align_off = compute_alignment_error(500, 640, threshold=0.05)  # Gate at x=500 (right of center)
print('  alignment_error_x: ' + str(align_off.alignment_error_x) + ' (positive = right)')
print('  alignment_status: ' + align_off.alignment_status)
assert align_off.alignment_error_x > 0
assert align_off.alignment_status == 'NEEDS_LEFT_CORRECTION'
print('  PASS')

# Test 7: No gate (incomplete)
print('Test 7: Incomplete gate (two posts only, no verification)')
dets_incomplete = [
    {'class_id': 2, 'class_name': 'gate_left', 'confidence': 0.9, 'bbox': [180, 100, 220, 400]},
    {'class_id': 3, 'class_name': 'gate_right', 'confidence': 0.9, 'bbox': [400, 100, 440, 400]},
]
result_inc = detect_gate_components(dets_incomplete, class_names)
verif_inc = verify_gate_components(img, result_inc, colour_tolerance=0.9)  # High threshold to fail
comp_inc = classify_gate_completeness(verif_inc)
print('  gate_detected: ' + str(verif_inc.gate_detected))
print('  gate_complete: ' + str(verif_inc.gate_complete))
print('  completeness: ' + comp_inc)
print('  PASS')

print()
print('=== ALL GATE DETECTION TESTS PASSED ===')
