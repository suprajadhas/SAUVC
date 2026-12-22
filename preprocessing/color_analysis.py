#!/usr/bin/env python3
"""
SAUVC 2027 - Colour Analysis Module (Phase 5)

HSV colour analysis for underwater object colour identification.
Consistent with configs/preprocessing.yaml (colour-preserving).

Used for:
- Drum colour verification (red vs blue)
- Gate post colour verification (left: red+black, right: green+black)
- Flare colour identification (red, yellow, blue)
- Orange flare detection (navigation obstacle)

No colour-destroying transforms applied.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

# HSV colour ranges (OpenCV: H in [0,179], S in [0,255], V in [0,255])
COLOUR_RANGES: Dict[str, Tuple[np.ndarray, np.ndarray]] = {
    "red": (np.array([0, 100, 100]), np.array([10, 255, 255])),
    "red2": (np.array([160, 100, 100]), np.array([179, 255, 255])),  # Red wraps around HSV
    "green": (np.array([40, 100, 100]), np.array([80, 255, 255])),
    "blue": (np.array([100, 100, 100]), np.array([130, 255, 255])),
    "yellow": (np.array([20, 100, 100]), np.array([35, 255, 255])),
    "orange": (np.array([10, 100, 100]), np.array([20, 255, 255])),
    "black": (np.array([0, 0, 0]), np.array([179, 255, 60])),
    "white": (np.array([0, 0, 200]), np.array([179, 60, 255])),
}


def bgr_to_hsv(image: np.ndarray) -> np.ndarray:
    """Convert BGR image to HSV."""
    return cv2.cvtColor(image, cv2.COLOR_BGR2HSV)


def rgb_to_hsv(image: np.ndarray) -> np.ndarray:
    """Convert RGB image to HSV."""
    return cv2.cvtColor(image, cv2.COLOR_RGB2HSV)


def colour_mask(
    hsv_image: np.ndarray,
    colour_name: str,
) -> np.ndarray:
    """
    Create binary mask for a specific colour in HSV image.

    Args:
        hsv_image: HSV image (H, W, 3).
        colour_name: Colour name from COLOUR_RANGES.

    Returns:
        Binary mask (H, W) where 255 = colour present, 0 = absent.
    """
    if colour_name == "red":
        # Red wraps around HSV: combine both ranges
        mask1 = cv2.inRange(hsv_image, *COLOUR_RANGES["red"])
        mask2 = cv2.inRange(hsv_image, *COLOUR_RANGES["red2"])
        mask = cv2.bitwise_or(mask1, mask2)
    else:
        lower, upper = COLOUR_RANGES[colour_name]
        mask = cv2.inRange(hsv_image, lower, upper)
    return mask


def dominant_colour(
    image: np.ndarray,
    bbox: Optional[Tuple[int, int, int, int]] = None,
) -> str:
    """
    Determine dominant colour within a region of the image.

    Args:
        image: BGR image (H, W, C).
        bbox: (x_min, y_min, x_max, y_max) region to analyze. If None, uses full image.

    Returns:
        Colour name string.
    """
    if bbox is not None:
        x_min, y_min, x_max, y_max = bbox
        roi = image[y_min:y_max, x_min:x_max]
    else:
        roi = image

    if roi.size == 0:
        return "unknown"

    hsv = bgr_to_hsv(roi)

    best_colour = "unknown"
    best_count = 0

    for colour_name in COLOUR_RANGES:
        mask = colour_mask(hsv, colour_name)
        count = int(cv2.countNonZero(mask))
        if count > best_count:
            best_count = count
            best_colour = colour_name

    return best_colour


def colour_confidence(
    image: np.ndarray,
    target_colour: str,
    bbox: Optional[Tuple[int, int, int, int]] = None,
) -> float:
    """
    Calculate confidence that a region contains the target colour.

    Args:
        image: BGR image (H, W, C).
        target_colour: Target colour name.
        bbox: Region to analyze.

    Returns:
        Confidence score [0, 1] = fraction of pixels matching target colour.
    """
    if bbox is not None:
        x_min, y_min, x_max, y_max = bbox
        roi = image[y_min:y_max, x_min:x_max]
    else:
        roi = image

    if roi.size == 0:
        return 0.0

    hsv = bgr_to_hsv(roi)
    mask = colour_mask(hsv, target_colour)
    total_pixels = roi.shape[0] * roi.shape[1]
    if total_pixels == 0:
        return 0.0

    matching = int(cv2.countNonZero(mask))
    return matching / total_pixels


def analyze_stripes(
    image: np.ndarray,
    bbox: Tuple[int, int, int, int],
    stripe_orientation: str = "vertical",
) -> Dict[str, any]:
    """
    Analyze alternating stripe pattern (for gate post verification).

    Args:
        image: BGR image (H, W, C).
        bbox: (x_min, y_min, x_max, y_max) region containing the post.
        stripe_orientation: "vertical" or "horizontal".

    Returns:
        Dict with stripe count, colours, and pattern regularity score.
    """
    x_min, y_min, x_max, y_max = bbox
    roi = image[y_min:y_max, x_min:x_max]

    if roi.size == 0:
        return {"stripe_count": 0, "colours": [], "regularity": 0.0}

    hsv = bgr_to_hsv(roi)

    if stripe_orientation == "vertical":
        # Sample down the center column
        center_x = roi.shape[1] // 2
        column = hsv[:, center_x, :]
    else:
        # Sample across the center row
        center_y = roi.shape[0] // 2
        column = hsv[center_y, :, :]

    # Classify each pixel's colour
    colours = []
    for pixel in column:
        h, s, v = int(pixel[0]), int(pixel[1]), int(pixel[2])
        if v < 60:
            colours.append("black")
        elif s < 60 and v > 200:
            colours.append("white")
        elif h < 10 or h > 160:
            colours.append("red")
        elif 40 <= h <= 80:
            colours.append("green")
        elif 100 <= h <= 130:
            colours.append("blue")
        elif 20 <= h <= 35:
            colours.append("yellow")
        elif 10 <= h <= 20:
            colours.append("orange")
        else:
            colours.append("other")

    # Count colour transitions (stripes)
    transitions = 0
    prev = colours[0] if colours else "other"
    for c in colours[1:]:
        if c != prev:
            transitions += 1
            prev = c

    stripe_count = max(1, transitions + 1) // 1 if transitions > 0 else 1
    unique_colours = list(set(colours))

    # Regularity: how well alternating pattern holds
    regularity = 1.0 - (transitions / max(len(colours), 1)) if len(colours) > 0 else 0.0

    return {
        "stripe_count": stripe_count,
        "colours": unique_colours,
        "regularity": round(regularity, 3),
        "total_samples": len(colours),
    }
