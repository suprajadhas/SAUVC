#!/usr/bin/env python3
"""
SAUVC 2027 - Image Resize Module (Phase 5)

Resizes images with aspect-ratio preservation using letterbox padding.
Consistent with configs/preprocessing.yaml.

Output: [target_width, target_height] tensor-ready image with padding.
Pad color: [114, 114, 114] (BGR) as specified in preprocessing config.

No colour information is destroyed — resizing and padding only.
"""

from __future__ import annotations

from typing import Optional, Tuple

import cv2
import numpy as np


def letterbox_resize(
    image: np.ndarray,
    target_width: int,
    target_height: int,
    pad_color: Tuple[int, int, int] = (114, 114, 114),
    interpolation: int = cv2.INTER_LINEAR,
) -> Tuple[np.ndarray, float, Tuple[int, int]]:
    """
    Resize image with aspect-ratio preservation using letterbox padding.

    Args:
        image: Input image (H, W, C) in BGR format (OpenCV default).
        target_width: Target width.
        target_height: Target height.
        pad_color: Padding color in BGR.
        interpolation: OpenCV interpolation method.

    Returns:
        resized: Letterboxed image (target_height, target_width, C).
        scale: Scale factor applied (min of target/w, target/h).
        pad: (pad_w, pad_h) padding applied on each side.
    """
    img_h, img_w = image.shape[:2]

    # Compute scale to fit within target while preserving aspect ratio
    scale = min(target_width / img_w, target_height / img_h)

    # New size after scaling
    new_w = int(img_w * scale)
    new_h = int(img_h * scale)

    # Resize
    resized = cv2.resize(image, (new_w, new_h), interpolation=interpolation)

    # Compute padding
    pad_w = target_width - new_w
    pad_h = target_height - new_h
    pad_left = pad_w // 2
    pad_right = pad_w - pad_left
    pad_top = pad_h // 2
    pad_bottom = pad_h - pad_top

    # Add padding
    padded = cv2.copyMakeBorder(
        resized,
        pad_top,
        pad_bottom,
        pad_left,
        pad_right,
        cv2.BORDER_CONSTANT,
        value=pad_color,
    )

    return padded, scale, (pad_left, pad_top)


def resize_image(
    image: np.ndarray,
    target_width: int,
    target_height: int,
    preserve_aspect_ratio: bool = True,
    pad_color: Tuple[int, int, int] = (114, 114, 114),
) -> Tuple[np.ndarray, float, Tuple[int, int]]:
    """
    Resize image to target dimensions.

    Args:
        image: Input image (H, W, C).
        target_width: Target width.
        target_height: Target height.
        preserve_aspect_ratio: If True, use letterbox padding.
        pad_color: Padding color in BGR.

    Returns:
        resized: Output image.
        scale: Scale factor (1.0 if not preserving aspect ratio).
        pad: (pad_left, pad_top) padding offsets.
    """
    if preserve_aspect_ratio:
        return letterbox_resize(image, target_width, target_height, pad_color)
    else:
        resized = cv2.resize(image, (target_width, target_height), interpolation=cv2.INTER_LINEAR)
        return resized, 1.0, (0, 0)


def inverse_letterbox(
    x: float,
    y: float,
    scale: float,
    pad: Tuple[int, int],
    orig_w: int,
    orig_h: int,
    target_w: int,
    target_h: int,
) -> Tuple[float, float]:
    """
    Convert a point from letterboxed image coordinates back to original image coordinates.

    Args:
        x, y: Point in letterboxed image.
        scale: Scale factor from letterbox_resize.
        pad: (pad_left, pad_top) from letterbox_resize.
        orig_w, orig_h: Original image dimensions.
        target_w, target_h: Target dimensions.

    Returns:
        (x_orig, y_orig): Point in original image coordinates.
    """
    pad_left, pad_top = pad
    x_orig = (x - pad_left) / scale
    y_orig = (y - pad_top) / scale
    # Clamp to original bounds
    x_orig = max(0.0, min(float(orig_w), x_orig))
    y_orig = max(0.0, min(float(orig_h), y_orig))
    return x_orig, y_orig


def inverse_letterbox_bbox(
    bbox: Tuple[float, float, float, float],
    scale: float,
    pad: Tuple[int, int],
    orig_w: int,
    orig_h: int,
    target_w: int,
    target_h: int,
) -> Tuple[float, float, float, float]:
    """
    Convert a bounding box from letterboxed image coordinates back to original image coordinates.

    Args:
        bbox: (x_min, y_min, x_max, y_max) in letterboxed image.
        scale: Scale factor.
        pad: (pad_left, pad_top).
        orig_w, orig_h: Original dimensions.
        target_w, target_h: Target dimensions.

    Returns:
        (x_min, y_min, x_max, y_max) in original image coordinates.
    """
    x_min, y_min, x_max, y_max = bbox
    x_min_orig, y_min_orig = inverse_letterbox(x_min, y_min, scale, pad, orig_w, orig_h, target_w, target_h)
    x_max_orig, y_max_orig = inverse_letterbox(x_max, y_max, scale, pad, orig_w, orig_h, target_w, target_h)
    return (x_min_orig, y_min_orig, x_max_orig, y_max_orig)
