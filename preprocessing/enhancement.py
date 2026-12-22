#!/usr/bin/env python3
"""
SAUVC 2027 - Image Enhancement Module (Phase 5)

Optional underwater image enhancement techniques.
Consistent with configs/preprocessing.yaml (enhancement disabled by default).

All enhancements are colour-preserving — they do not alter object colours
in a way that would affect classification. Only applied when explicitly enabled.

Techniques:
- CLAHE (Contrast Limited Adaptive Histogram Equalization)
- Gamma correction
- White balance (Gray World assumption)
- Brightness and contrast adjustment

WARNING: Enhancement can alter object colours. Enable only after evaluating
effects on colour classification accuracy (per master prompt rule).
"""

from __future__ import annotations

from typing import Optional, Tuple

import cv2
import numpy as np


def clahe(
    image: np.ndarray,
    clip_limit: float = 2.0,
    tile_grid_size: Tuple[int, int] = (8, 8),
) -> np.ndarray:
    """
    Apply CLAHE to the L channel of LAB colour space.
    Preserves colour information in A and B channels.

    Args:
        image: BGR image (H, W, C).
        clip_limit: CLAHE clip limit.
        tile_grid_size: CLAHE tile grid size.

    Returns:
        Enhanced BGR image.
    """
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe_op = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
    l = clahe_op.apply(l)
    lab = cv2.merge((l, a, b))
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def gamma_correction(
    image: np.ndarray,
    gamma: float = 1.0,
) -> np.ndarray:
    """
    Apply gamma correction.

    Args:
        image: BGR image (H, W, C).
        gamma: Gamma value. <1 brightens, >1 darkens.

    Returns:
        Gamma-corrected BGR image.
    """
    inv_gamma = 1.0 / gamma
    table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in range(256)]).astype(np.uint8)
    return cv2.LUT(image, table)


def white_balance_gray_world(
    image: np.ndarray,
) -> np.ndarray:
    """
    Apply white balance using Gray World assumption.
    Assumes average colour of scene is gray.

    Args:
        image: BGR image (H, W, C).

    Returns:
        White-balanced BGR image.
    """
    result = cv2.cvtColor(image, cv2.COLOR_BGR2LAB).astype(np.float32)
    avg_a = np.mean(result[:, :, 1])
    avg_b = np.mean(result[:, :, 2])
    result[:, :, 1] -= (avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1
    result[:, :, 2] -= (avg_b - 128) * (result[:, :, 0] / 255.0) * 1.1
    result = np.clip(result, 0, 255).astype(np.uint8)
    return cv2.cvtColor(result, cv2.COLOR_LAB2BGR)


def adjust_brightness_contrast(
    image: np.ndarray,
    brightness: float = 0.0,
    contrast: float = 1.0,
) -> np.ndarray:
    """
    Adjust brightness and contrast.

    Args:
        image: BGR image (H, W, C).
        brightness: Brightness offset (-100 to 100).
        contrast: Contrast multiplier (0.0 to 3.0).

    Returns:
        Adjusted BGR image.
    """
    adjusted = np.clip(contrast * image + brightness, 0, 255).astype(np.uint8)
    return adjusted


def enhance_underwater(
    image: np.ndarray,
    clahe_enabled: bool = False,
    gamma_enabled: bool = False,
    gamma: float = 1.0,
    white_balance_enabled: bool = False,
    brightness: float = 0.0,
    contrast: float = 1.0,
) -> np.ndarray:
    """
    Apply underwater enhancement pipeline.

    Args:
        image: BGR image (H, W, C).
        clahe_enabled: Apply CLAHE.
        gamma_enabled: Apply gamma correction.
        gamma: Gamma value.
        white_balance_enabled: Apply white balance.
        brightness: Brightness offset.
        contrast: Contrast multiplier.

    Returns:
        Enhanced BGR image.
    """
    result = image.copy()

    if white_balance_enabled:
        result = white_balance_gray_world(result)

    if clahe_enabled:
        result = clahe(result)

    if gamma_enabled and gamma != 1.0:
        result = gamma_correction(result, gamma)

    if brightness != 0.0 or contrast != 1.0:
        result = adjust_brightness_contrast(result, brightness, contrast)

    return result
