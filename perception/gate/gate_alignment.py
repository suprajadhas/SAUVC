#!/usr/bin/env python3
"""
SAUVC 2027 - Gate Alignment Module (Phase 6)

Estimates image-space horizontal alignment error for gate centering.

Sign convention (documented):
  alignment_error_x = (gate_center_x - image_center_x) / image_width

  Positive value  = gate center is RIGHT of image center
  Negative value  = gate center is LEFT of image center
  Zero value      = gate center is aligned with image center

IMPORTANT: Image-space alignment is NOT physical distance or 3D position.
Physical distance and pose estimation require camera calibration and
additional sensor information (depth, IMU, stereo).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple

from perception.gate.gate_geometry import GateGeometryResult


@dataclass
class GateAlignmentResult:
    """Result of gate alignment estimation."""

    alignment_error_x: float  # Normalized [-1, 1], positive = gate right of center
    alignment_status: str  # "CENTERED", "NEEDS_LEFT_CORRECTION", "NEEDS_RIGHT_CORRECTION", "NO_GATE"
    gate_center_x: Optional[int] = None
    image_center_x: Optional[int] = None
    image_width: Optional[int] = None
    within_threshold: bool = False
    threshold: float = 0.05  # 5% of image width
    alignment_details: Dict[str, Any] = None

    def __post_init__(self):
        if self.alignment_details is None:
            self.alignment_details = {}


def compute_alignment_error(
    gate_center_x: int,
    image_width: int,
    threshold: float = 0.05,
) -> GateAlignmentResult:
    """
    Compute image-space horizontal alignment error.

    Args:
        gate_center_x: Gate center x-coordinate in image pixels.
        image_width: Image width in pixels.
        threshold: Alignment threshold as fraction of image width (default 0.05 = 5%).

    Returns:
        GateAlignmentResult.

    Sign convention:
        alignment_error_x = (gate_center_x - image_center_x) / image_width
        Positive  = gate center RIGHT of image center -> needs LEFT correction
        Negative  = gate center LEFT of image center -> needs RIGHT correction
        Zero      = aligned
    """
    image_center_x = image_width // 2

    # Normalized error: positive = right, negative = left
    alignment_error_x = (gate_center_x - image_center_x) / image_width

    # Determine status
    if abs(alignment_error_x) <= threshold:
        alignment_status = "CENTERED"
        within_threshold = True
    elif alignment_error_x > threshold:
        alignment_status = "NEEDS_LEFT_CORRECTION"  # Gate is right of center, move left
        within_threshold = False
    else:
        alignment_status = "NEEDS_RIGHT_CORRECTION"  # Gate is left of center, move right
        within_threshold = False

    details = {
        "sign_convention": "positive = gate center right of image center",
        "formula": "(gate_center_x - image_center_x) / image_width",
        "threshold": threshold,
        "image_width": image_width,
        "image_center_x": image_center_x,
    }

    return GateAlignmentResult(
        alignment_error_x=round(alignment_error_x, 4),
        alignment_status=alignment_status,
        gate_center_x=gate_center_x,
        image_center_x=image_center_x,
        image_width=image_width,
        within_threshold=within_threshold,
        threshold=threshold,
        alignment_details=details,
    )


def align_from_geometry(
    geometry: GateGeometryResult,
    image_width: int,
    image_height: int,
    threshold: float = 0.05,
) -> GateAlignmentResult:
    """
    Compute alignment from gate geometry result.

    Args:
        geometry: GateGeometryResult from gate_geometry.py.
        image_width: Image width in pixels.
        image_height: Image height in pixels.
        threshold: Alignment threshold as fraction of image width.

    Returns:
        GateAlignmentResult.
    """
    if geometry.gate_center is None:
        return GateAlignmentResult(
            alignment_error_x=0.0,
            alignment_status="NO_GATE",
            image_width=image_width,
            threshold=threshold,
            alignment_details={"reason": "No gate center available"},
        )

    return compute_alignment_error(
        geometry.gate_center[0],
        image_width,
        threshold,
    )


def draw_alignment(
    image: np.ndarray,
    alignment_result: GateAlignmentResult,
) -> np.ndarray:
    """
    Draw alignment information on an image.

    Args:
        image: BGR image (H, W, C).
        alignment_result: GateAlignmentResult.

    Returns:
        Annotated BGR image.
    """
    import cv2

    annotated = image.copy()

    h, w = annotated.shape[:2]
    image_center_x = w // 2

    # Draw image center line
    cv2.line(annotated, (image_center_x, 0), (image_center_x, h), (128, 128, 128), 1)
    cv2.putText(
        annotated, "IMG_CENTER", (image_center_x - 40, 30),
        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (128, 128, 128), 1
    )

    # Draw gate center if available
    if alignment_result.gate_center_x is not None:
        cv2.line(annotated, (alignment_result.gate_center_x, 0),
                 (alignment_result.gate_center_x, h), (0, 255, 255), 2)
        cv2.putText(
            annotated, "GATE_CENTER", (alignment_result.gate_center_x - 50, 60),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2
        )

    # Draw alignment status
    color_map = {
        "CENTERED": (0, 255, 0),           # Green
        "NEEDS_LEFT_CORRECTION": (0, 165, 255),  # Orange
        "NEEDS_RIGHT_CORRECTION": (0, 165, 255), # Orange
        "NO_GATE": (0, 0, 255),            # Red
    }
    status_color = color_map.get(alignment_result.alignment_status, (128, 128, 128))

    cv2.putText(
        annotated, f"ALIGN: {alignment_result.alignment_status}", (10, 90),
        cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2
    )
    cv2.putText(
        annotated, f"Error: {alignment_result.alignment_error_x:+.3f}", (10, 120),
        cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2
    )
    cv2.putText(
        annotated, f"Threshold: +/-{alignment_result.threshold}", (10, 150),
        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (128, 128, 128), 1
    )

    return annotated
