#!/usr/bin/env python3
"""
SAUVC 2027 - Gate Verification Module (Phase 6)

Verifies gate components using colour analysis and pattern checking.
Implements a SEPARATE verification stage - does NOT assume that detecting
two posts automatically proves a complete gate.

Gate design per SAUVC 2027 rulebook figure 11:
- Left post: alternating red and black sections
- Right post: alternating green and black sections
- Top bar: black
- Clear opening between posts
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

from preprocessing.color_analysis import bgr_to_hsv, colour_confidence, analyze_stripes


@dataclass
class GateVerificationResult:
    """Result of gate verification."""

    gate_detected: bool
    gate_complete: bool
    left_post_verified: bool
    right_post_verified: bool
    top_bar_verified: bool
    pattern_verified: bool
    left_post_colour: Optional[str] = None
    right_post_colour: Optional[str] = None
    top_bar_colour: Optional[str] = None
    left_post_confidence: float = 0.0
    right_post_confidence: float = 0.0
    top_bar_confidence: float = 0.0
    overall_confidence: float = 0.0
    verification_details: Dict[str, Any] = None

    def __post_init__(self):
        if self.verification_details is None:
            self.verification_details = {}


def verify_gate_components(
    image: np.ndarray,
    detection_result,
    colour_tolerance: float = 0.3,
    min_stripe_count: int = 2,
) -> GateVerificationResult:
    """
    Verify gate components using colour analysis and pattern checking.

    Args:
        image: BGR image (H, W, C).
        detection_result: GateDetectionResult from gate_detection.py.
        colour_tolerance: Minimum colour confidence fraction.
        min_stripe_count: Minimum number of alternating stripes required.

    Returns:
        GateVerificationResult.

    Notes:
        - Left post expected: red + black alternating stripes.
        - Right post expected: green + black alternating stripes.
        - Top bar expected: black.
        - Two posts without colour/pattern verification = INCOMPLETE gate.
    """
    left_post = detection_result.left_post
    right_post = detection_result.right_post
    top_bar = detection_result.top_bar

    left_verified = False
    right_verified = False
    bar_verified = False
    pattern_verified = False

    left_colour = None
    right_colour = None
    bar_colour = None
    left_conf = 0.0
    right_conf = 0.0
    bar_conf = 0.0

    details: Dict[str, Any] = {}

    # --- Verify left post: red + black alternating ---
    if left_post is not None:
        x_min, y_min, x_max, y_max = left_post.bbox
        roi = image[y_min:y_max, x_min:x_max]

        if roi.size > 0:
            hsv = bgr_to_hsv(roi)

            # Check for red colour presence
            red_conf = colour_confidence(hsv, "red")
            # Check for black colour presence
            black_conf = colour_confidence(hsv, "black")

            # Analyze stripe pattern
            stripe_info = analyze_stripes(image, left_post.bbox, stripe_orientation="vertical")

            # Left post verified if: has red AND has black AND stripe pattern
            left_verified = (
                red_conf >= colour_tolerance
                and black_conf >= colour_tolerance
                and stripe_info["stripe_count"] >= min_stripe_count
            )
            left_colour = "red" if red_conf > black_conf else "black"
            left_conf = min(red_conf, black_conf)

            details["left_post"] = {
                "red_confidence": round(red_conf, 3),
                "black_confidence": round(black_conf, 3),
                "stripe_count": stripe_info["stripe_count"],
                "stripe_colours": stripe_info["colours"],
                "regularity": stripe_info["regularity"],
                "verified": left_verified,
            }

    # --- Verify right post: green + black alternating ---
    if right_post is not None:
        x_min, y_min, x_max, y_max = right_post.bbox
        roi = image[y_min:y_max, x_min:x_max]

        if roi.size > 0:
            hsv = bgr_to_hsv(roi)

            # Check for green colour presence
            green_conf = colour_confidence(hsv, "green")
            # Check for black colour presence
            black_conf = colour_confidence(hsv, "black")

            # Analyze stripe pattern
            stripe_info = analyze_stripes(image, right_post.bbox, stripe_orientation="vertical")

            # Right post verified if: has green AND has black AND stripe pattern
            right_verified = (
                green_conf >= colour_tolerance
                and black_conf >= colour_tolerance
                and stripe_info["stripe_count"] >= min_stripe_count
            )
            right_colour = "green" if green_conf > black_conf else "black"
            right_conf = min(green_conf, black_conf)

            details["right_post"] = {
                "green_confidence": round(green_conf, 3),
                "black_confidence": round(black_conf, 3),
                "stripe_count": stripe_info["stripe_count"],
                "stripe_colours": stripe_info["colours"],
                "regularity": stripe_info["regularity"],
                "verified": right_verified,
            }

    # --- Verify top bar: black ---
    if top_bar is not None:
        x_min, y_min, x_max, y_max = top_bar.bbox
        roi = image[y_min:y_max, x_min:x_max]

        if roi.size > 0:
            hsv = bgr_to_hsv(roi)
            black_conf = colour_confidence(hsv, "black")
            bar_verified = black_conf >= colour_tolerance
            bar_colour = "black"
            bar_conf = black_conf

            details["top_bar"] = {
                "black_confidence": round(black_conf, 3),
                "verified": bar_verified,
            }

    # --- Pattern verification ---
    # Both left and right posts must be verified for pattern to be verified
    pattern_verified = left_verified and right_verified

    # --- Gate completeness ---
    # Complete gate requires: left post verified AND right post verified AND top bar verified
    # NOTE: A gate with two posts but no top bar is INCOMPLETE
    gate_complete = left_verified and right_verified and bar_verified

    # --- Overall detection ---
    gate_detected = (
        detection_result.gate_detected
        and (left_post is not None or right_post is not None)
    )

    # --- Overall confidence ---
    confs = []
    if left_verified:
        confs.append(left_conf)
    if right_verified:
        confs.append(right_conf)
    if bar_verified:
        confs.append(bar_conf)
    overall_confidence = max(confs) if confs else 0.0

    details["summary"] = {
        "left_post_verified": left_verified,
        "right_post_verified": right_verified,
        "top_bar_verified": bar_verified,
        "pattern_verified": pattern_verified,
        "gate_complete": gate_complete,
        "two_posts_only": (left_post is not None and right_post is not None) and not gate_complete,
    }

    return GateVerificationResult(
        gate_detected=gate_detected,
        gate_complete=gate_complete,
        left_post_verified=left_verified,
        right_post_verified=right_verified,
        top_bar_verified=bar_verified,
        pattern_verified=pattern_verified,
        left_post_colour=left_colour,
        right_post_colour=right_colour,
        top_bar_colour=bar_colour,
        left_post_confidence=left_conf,
        right_post_confidence=right_conf,
        top_bar_confidence=bar_conf,
        overall_confidence=overall_confidence,
        verification_details=details,
    )


def classify_gate_completeness(
    verification_result: GateVerificationResult,
) -> str:
    """
    Classify gate as COMPLETE, INCOMPLETE, or NOT_DETECTED.

    Args:
        verification_result: GateVerificationResult.

    Returns:
        Classification string: "COMPLETE", "INCOMPLETE", or "NOT_DETECTED".
    """
    if not verification_result.gate_detected:
        return "NOT_DETECTED"

    if verification_result.gate_complete:
        return "COMPLETE"

    # Has some detection but not all components verified
    if verification_result.left_post_verified or verification_result.right_post_verified:
        return "INCOMPLETE"

    return "NOT_DETECTED"


def draw_gate_verification(
    image: np.ndarray,
    verification_result: GateVerificationResult,
) -> np.ndarray:
    """
    Draw gate verification results on an image.

    Args:
        image: BGR image (H, W, C).
        verification_result: GateVerificationResult.

    Returns:
        Annotated BGR image.
    """
    annotated = image.copy()

    status = classify_gate_completeness(verification_result)
    color_map = {
        "COMPLETE": (0, 255, 0),      # Green
        "INCOMPLETE": (0, 255, 255),  # Yellow
        "NOT_DETECTED": (0, 0, 255),  # Red
    }
    status_color = color_map.get(status, (128, 128, 128))

    # Draw status text
    cv2.putText(
        annotated, f"GATE: {status}", (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2
    )
    cv2.putText(
        annotated, f"Confidence: {verification_result.overall_confidence:.2f}", (10, 60),
        cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2
    )

    # Draw component details
    y_offset = 90
    if verification_result.left_post_verified:
        cv2.putText(
            annotated, f"LEFT: {verification_result.left_post_colour} ({verification_result.left_post_confidence:.2f})",
            (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2
        )
        y_offset += 25
    if verification_result.right_post_verified:
        cv2.putText(
            annotated, f"RIGHT: {verification_result.right_post_colour} ({verification_result.right_post_confidence:.2f})",
            (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2
        )
        y_offset += 25
    if verification_result.top_bar_verified:
        cv2.putText(
            annotated, f"TOP_BAR: {verification_result.top_bar_colour} ({verification_result.top_bar_confidence:.2f})",
            (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2
        )

    # Draw gate center if both posts verified
    if verification_result.left_post_verified and verification_result.right_post_verified:
        pass  # Center drawn by alignment module

    return annotated
