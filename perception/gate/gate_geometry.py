#!/usr/bin/env python3
"""
SAUVC 2027 - Gate Geometry Module (Phase 6)

Estimates gate geometry: centre, opening, spatial arrangement.
Works with verified gate components from gate_verification.py.

All calculations are in IMAGE SPACE only. No 3D position or physical
distance estimation without camera calibration and additional sensors.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from perception.gate.gate_detection import GateComponent


@dataclass
class GateGeometryResult:
    """Result of gate geometry estimation."""

    gate_center: Optional[Tuple[int, int]] = None  # (cx, cy) in image pixels
    gate_opening_width: Optional[int] = None  # pixels
    gate_opening_height: Optional[int] = None  # pixels
    left_post_center: Optional[Tuple[int, int]] = None
    right_post_center: Optional[Tuple[int, int]] = None
    top_bar_center: Optional[Tuple[int, int]] = None
    geometry_valid: bool = False
    aspect_ratio: Optional[float] = None  # width / height of gate opening
    opening_center: Optional[Tuple[int, int]] = None  # center of the clear opening
    geometry_details: Dict[str, Any] = None

    def __post_init__(self):
        if self.geometry_details is None:
            self.geometry_details = {}


def estimate_gate_geometry(
    left_post: Optional[GateComponent],
    right_post: Optional[GateComponent],
    top_bar: Optional[GateComponent],
    image_width: int,
    image_height: int,
) -> GateGeometryResult:
    """
    Estimate gate geometry from verified components.

    Args:
        left_post: Verified left post component.
        right_post: Verified right post component.
        top_bar: Verified top bar component.
        image_width: Image width in pixels.
        image_height: Image height in pixels.

    Returns:
        GateGeometryResult.

    Notes:
        - All values in image pixels only.
        - Gate opening = clear space between left and right posts.
        - Gate centre = midpoint between post centres.
    """
    result = GateGeometryResult()

    if left_post is None or right_post is None:
        result.geometry_valid = False
        result.geometry_details["reason"] = "Missing left or right post"
        return result

    lx, ly = left_post.center
    rx, ry = right_post.center

    # Gate centre = midpoint between post centres
    gate_cx = (lx + rx) // 2
    gate_cy = (ly + ry) // 2
    result.gate_center = (gate_cx, gate_cy)
    result.left_post_center = (lx, ly)
    result.right_post_center = (rx, ry)

    # Opening width = horizontal distance between posts
    result.gate_opening_width = abs(rx - lx)

    # Opening height: use top bar if available, else estimate from post heights
    if top_bar is not None:
        bx, by = top_bar.center
        result.top_bar_center = (bx, by)
        # Opening height = vertical distance from top bar to bottom of posts
        post_bottom = max(left_post.bbox[3], right_post.bbox[3])
        result.gate_opening_height = post_bottom - by
    else:
        # Estimate from post heights (assume gate is roughly square)
        left_h = left_post.bbox[3] - left_post.bbox[1]
        right_h = right_post.bbox[3] - right_post.bbox[1]
        result.gate_opening_height = int((left_h + right_h) / 2)

    # Opening centre = centre of clear opening (same as gate centre for symmetric gate)
    result.opening_center = (gate_cx, gate_cy)

    # Aspect ratio
    if result.gate_opening_height and result.gate_opening_height > 0:
        result.aspect_ratio = result.gate_opening_width / result.gate_opening_height
    else:
        result.aspect_ratio = None

    # Geometry validation
    result.geometry_valid = _validate_gate_geometry(
        left_post, right_post, top_bar, image_width, image_height
    )

    result.geometry_details = {
        "left_post_center": (lx, ly),
        "right_post_center": (rx, ry),
        "opening_width_px": result.gate_opening_width,
        "opening_height_px": result.gate_opening_height,
        "aspect_ratio": round(result.aspect_ratio, 3) if result.aspect_ratio else None,
        "image_width": image_width,
        "image_height": image_height,
    }

    return result


def _validate_gate_geometry(
    left_post: GateComponent,
    right_post: GateComponent,
    top_bar: Optional[GateComponent],
    image_width: int,
    image_height: int,
) -> bool:
    """
    Validate gate geometry against expected proportions.

    Args:
        left_post: Left post component.
        right_post: Right post component.
        top_bar: Top bar component (optional).
        image_width: Image width.
        image_height: Image height.

    Returns:
        True if geometry is valid.
    """
    # Posts should be roughly vertically aligned (similar y-centre)
    ly = left_post.center[1]
    ry = right_post.center[1]
    y_diff = abs(ly - ry)
    max_y_diff = image_height * 0.2  # Allow 20% vertical misalignment
    if y_diff > max_y_diff:
        return False

    # Posts should be horizontally separated
    lx = left_post.center[0]
    rx = right_post.center[0]
    x_diff = abs(rx - lx)
    if x_diff < image_width * 0.05:  # At least 5% of image width apart
        return False

    # Posts should not be too far apart (max 80% of image width)
    if x_diff > image_width * 0.8:
        return False

    # Gate opening should be reasonably sized
    opening_w = x_diff
    opening_h = max(left_post.bbox[3] - left_post.bbox[1], right_post.bbox[3] - right_post.bbox[1])
    if opening_w > 0 and opening_h > 0:
        aspect = opening_w / opening_h
        # Gate should be roughly 1:1 to 2:1 aspect ratio (wider than tall or square)
        if aspect < 0.3 or aspect > 5.0:
            return False

    return True


def estimate_opening_bbox(
    left_post: Optional[GateComponent],
    right_post: Optional[GateComponent],
    top_bar: Optional[GateComponent],
) -> Optional[Tuple[int, int, int, int]]:
    """
    Estimate the bounding box of the clear gate opening.

    Args:
        left_post: Left post component.
        right_post: Right post component.
        top_bar: Top bar component.

    Returns:
        (x_min, y_min, x_max, y_max) of the opening, or None.
    """
    if left_post is None or right_post is None:
        return None

    lx_min, ly_min, lx_max, ly_max = left_post.bbox
    rx_min, ry_min, rx_max, ry_max = right_post.bbox

    # Opening is between the two posts
    x_min = lx_max
    x_max = rx_min

    # Top of opening: below top bar if available, else below top of posts
    if top_bar is not None:
        y_min = top_bar.bbox[3]  # Below top bar
    else:
        y_min = min(ly_min, ry_min)

    # Bottom of opening: bottom of posts
    y_max = max(ly_max, ry_max)

    if x_min >= x_max or y_min >= y_max:
        return None

    return (x_min, y_min, x_max, y_max)


def compute_gate_openness_score(
    geometry: GateGeometryResult,
    image_width: int,
    image_height: int,
) -> float:
    """
    Compute how "open" the gate appears (0.0 = closed, 1.0 = fully open).

    Args:
        geometry: GateGeometryResult.
        image_width: Image width.
        image_height: Image height.

    Returns:
        Openness score [0, 1].
    """
    if not geometry.geometry_valid or geometry.gate_opening_width is None:
        return 0.0

    # Normalize opening dimensions by image size
    w_ratio = geometry.gate_opening_width / image_width if image_width > 0 else 0
    h_ratio = geometry.gate_opening_height / image_height if image_height > 0 else 0

    # Openness = geometric mean of width and height ratios, clamped
    openness = (w_ratio * h_ratio) ** 0.5 if w_ratio > 0 and h_ratio > 0 else 0.0
    return min(1.0, openness * 2.0)  # Scale up for visibility
