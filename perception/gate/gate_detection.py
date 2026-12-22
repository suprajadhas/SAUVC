#!/usr/bin/env python3
"""
SAUVC 2027 - Gate Detection Module (Phase 6)

Detects gate components (left post, right post, top bar) from object detection
outputs. Works with ONNX Runtime inference results or YOLO model outputs.

Gate design per SAUVC 2027 rulebook figure 11:
- Left vertical post: alternating red and black sections
- Right vertical post: alternating green and black sections
- Top horizontal bar: black
- Clear opening between the two vertical posts

No automatic assumption: detecting two posts does NOT prove a complete gate.
A separate verification stage (gate_verification.py) is required.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

# Gate class IDs (from configs/classes.yaml)
GATE_LEFT_ID = 2   # gate_left
GATE_RIGHT_ID = 3  # gate_right

# Fallback: single gate class ID if component-level detection not available
GATE_CLASS_ID = None  # Will be set from class config


@dataclass
class GateComponent:
    """A detected gate component."""

    class_id: int
    class_name: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # (x_min, y_min, x_max, y_max)
    center: Tuple[int, int]  # (cx, cy)
    colour: Optional[str] = None
    colour_confidence: float = 0.0
    verified: bool = False


@dataclass
class GateDetectionResult:
    """Result of gate component detection."""

    gate_detected: bool
    left_post: Optional[GateComponent] = None
    right_post: Optional[GateComponent] = None
    top_bar: Optional[GateComponent] = None
    detection_confidence: float = 0.0
    raw_detections: List[Dict[str, Any]] = field(default_factory=list)


def detect_gate_components(
    detections: List[Dict[str, Any]],
    class_names: Dict[int, str],
    conf_threshold: float = 0.25,
    gate_left_id: int = GATE_LEFT_ID,
    gate_right_id: int = GATE_RIGHT_ID,
    gate_class_id: Optional[int] = None,
) -> GateDetectionResult:
    """
    Detect gate components from object detection outputs.

    Args:
        detections: List of detection dicts with keys:
            'class_id', 'class_name', 'confidence', 'bbox' [x1, y1, x2, y2]
        class_names: Mapping of class_id to class_name.
        conf_threshold: Minimum confidence for a detection.
        gate_left_id: Class ID for gate_left.
        gate_right_id: Class ID for gate_right.
        gate_class_id: Fallback class ID for generic 'gate' (NOT auto-mapped).

    Returns:
        GateDetectionResult with detected components.

    Notes:
        - Generic 'gate' detections are NOT automatically mapped to gate_left/right.
        - Only detections explicitly classified as gate_left or gate_right are used.
    """
    left_post: Optional[GateComponent] = None
    right_post: Optional[GateComponent] = None
    top_bar: Optional[GateComponent] = None

    best_left_conf = 0.0
    best_right_conf = 0.0
    best_bar_conf = 0.0

    raw: List[Dict[str, Any]] = []

    for det in detections:
        conf = det.get("confidence", 0.0)
        if conf < conf_threshold:
            continue

        class_id = det.get("class_id")
        class_name = det.get("class_name", class_names.get(class_id, "unknown"))
        bbox = det.get("bbox", [0, 0, 0, 0])
        if len(bbox) == 4:
            bbox = (int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3]))
        else:
            continue

        x_min, y_min, x_max, y_max = bbox
        cx = (x_min + x_max) // 2
        cy = (y_min + y_max) // 2

        raw.append({
            "class_id": class_id,
            "class_name": class_name,
            "confidence": conf,
            "bbox": bbox,
            "center": (cx, cy),
        })

        # Gate left post - only explicit gate_left class, NOT auto-mapped from generic gate
        if class_id == gate_left_id and conf > best_left_conf:
            left_post = GateComponent(
                class_id=class_id,
                class_name=class_name,
                confidence=conf,
                bbox=bbox,
                center=(cx, cy),
            )
            best_left_conf = conf

        # Gate right post - only explicit gate_right class, NOT auto-mapped from generic gate
        elif class_id == gate_right_id and conf > best_right_conf:
            right_post = GateComponent(
                class_id=class_id,
                class_name=class_name,
                confidence=conf,
                bbox=bbox,
                center=(cx, cy),
            )
            best_right_conf = conf

        # Top bar detection (could be a separate class or derived from gate geometry)
        # For now, look for a class that might represent the top bar
        elif class_name and "bar" in class_name.lower() and conf > best_bar_conf:
            top_bar = GateComponent(
                class_id=class_id,
                class_name=class_name,
                confidence=conf,
                bbox=bbox,
                center=(cx, cy),
            )
            best_bar_conf = conf

    gate_detected = left_post is not None or right_post is not None or top_bar is not None
    detection_confidence = max(best_left_conf, best_right_conf, best_bar_conf)

    return GateDetectionResult(
        gate_detected=gate_detected,
        left_post=left_post,
        right_post=right_post,
        top_bar=top_bar,
        detection_confidence=detection_confidence,
        raw_detections=raw,
    )


def filter_gate_detections_by_position(
    result: GateDetectionResult,
    image_width: int,
    image_height: int,
    min_size_ratio: float = 0.02,
) -> GateDetectionResult:
    """
    Filter gate detections by position and size to remove spurious detections.

    Args:
        result: GateDetectionResult to filter.
        image_width: Image width in pixels.
        image_height: Image height in pixels.
        min_size_ratio: Minimum size relative to image dimensions.

    Returns:
        Filtered GateDetectionResult.
    """
    min_w = image_width * min_size_ratio
    min_h = image_height * min_size_ratio

    def _valid(component: Optional[GateComponent]) -> Optional[GateComponent]:
        if component is None:
            return None
        w = component.bbox[2] - component.bbox[0]
        h = component.bbox[3] - component.bbox[1]
        if w < min_w or h < min_h:
            return None
        return component

    return GateDetectionResult(
        gate_detected=result.gate_detected,
        left_post=_valid(result.left_post),
        right_post=_valid(result.right_post),
        top_bar=_valid(result.top_bar),
        detection_confidence=result.detection_confidence,
        raw_detections=result.raw_detections,
    )


def merge_nearby_detections(
    result: GateDetectionResult,
    iou_threshold: float = 0.3,
) -> GateDetectionResult:
    """
    Merge overlapping detections of the same component type.

    Args:
        result: GateDetectionResult.
        iou_threshold: IoU threshold for merging.

    Returns:
        GateDetectionResult with merged detections.
    """
    # For now, keep the highest confidence detection per component type
    # (already done in detect_gate_components by selecting best conf)
    return result


def draw_gate_detections(
    image: np.ndarray,
    result: GateDetectionResult,
) -> np.ndarray:
    """
    Draw gate detection bounding boxes on an image.

    Args:
        image: BGR image (H, W, C).
        result: GateDetectionResult.

    Returns:
        Annotated BGR image.
    """
    annotated = image.copy()

    components = []
    if result.left_post is not None:
        components.append(("LEFT_POST", result.left_post, (0, 0, 255)))  # Red
    if result.right_post is not None:
        components.append(("RIGHT_POST", result.right_post, (0, 255, 0)))  # Green
    if result.top_bar is not None:
        components.append(("TOP_BAR", result.top_bar, (255, 0, 0)))  # Blue

    for label, comp, color in components:
        x_min, y_min, x_max, y_max = comp.bbox
        cv2.rectangle(annotated, (x_min, y_min), (x_max, y_max), color, 2)
        cx, cy = comp.center
        cv2.circle(annotated, (cx, cy), 5, color, -1)
        text = f"{label} {comp.confidence:.2f}"
        cv2.putText(
            annotated, text, (x_min, y_min - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2
        )

    # Draw gate center if both posts detected
    if result.left_post is not None and result.right_post is not None:
        lx, ly = result.left_post.center
        rx, ry = result.right_post.center
        gx = (lx + rx) // 2
        gy = (ly + ry) // 2
        cv2.circle(annotated, (gx, gy), 8, (255, 255, 0), -1)  # Cyan
        cv2.putText(
            annotated, "GATE_CENTER", (gx - 40, gy - 15),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2
        )

    status = "GATE_DETECTED" if result.gate_detected else "NO_GATE"
    cv2.putText(
        annotated, status, (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2
    )

    return annotated
