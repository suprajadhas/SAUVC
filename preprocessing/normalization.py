#!/usr/bin/env python3
"""
SAUVC 2027 - Image Normalization Module (Phase 5)

Normalizes images for model input. Consistent with configs/preprocessing.yaml.

Normalization:
  - Scale pixels to [0, 1] by dividing by 255
  - Subtract mean [0.485, 0.456, 0.406] (RGB order)
  - Divide by std [0.229, 0.224, 0.225] (RGB order)

Input: BGR image (OpenCV default) → converted to RGB → normalized.
Output: float32 array in NCHW layout (batch, channels, height, width).
"""

from __future__ import annotations

from typing import Optional, Tuple

import cv2
import numpy as np

# ImageNet normalization values (RGB order)
DEFAULT_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
DEFAULT_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
DEFAULT_SCALE = 1.0 / 255.0


def bgr_to_rgb(image: np.ndarray) -> np.ndarray:
    """Convert BGR image to RGB."""
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def rgb_to_bgr(image: np.ndarray) -> np.ndarray:
    """Convert RGB image to BGR."""
    return cv2.cvtColor(image, cv2.COLOR_RGB2BGR)


def normalize_image(
    image: np.ndarray,
    mean: Optional[np.ndarray] = None,
    std: Optional[np.ndarray] = None,
    scale: float = DEFAULT_SCALE,
    input_space: str = "BGR",
    model_space: str = "RGB",
) -> np.ndarray:
    """
    Normalize image for model input.

    Args:
        image: Input image (H, W, C).
        mean: Mean values in model_space order (default ImageNet RGB).
        std: Std values in model_space order (default ImageNet RGB).
        scale: Pixel scale factor (default 1/255).
        input_space: Colour space of input image ("BGR" or "RGB").
        model_space: Colour space expected by model ("BGR" or "RGB").

    Returns:
        normalized: Normalized float32 array (H, W, C).
    """
    if mean is None:
        mean = DEFAULT_MEAN
    if std is None:
        std = DEFAULT_STD

    # Convert input to model_space if needed
    if input_space != model_space:
        if input_space == "BGR" and model_space == "RGB":
            image = bgr_to_rgb(image)
        elif input_space == "RGB" and model_space == "BGR":
            image = rgb_to_bgr(image)
        else:
            raise ValueError(f"Unsupported colour space conversion: {input_space} -> {model_space}")

    # Ensure float32
    image = image.astype(np.float32)

    # Scale to [0, 1]
    image = image * scale

    # Normalize
    image = (image - mean) / std

    return image


def to_nchw(image: np.ndarray) -> np.ndarray:
    """Convert HWC array to NCHW (add batch dimension, transpose channels)."""
    # HWC -> CHW
    chw = np.transpose(image, (2, 0, 1))
    # CHW -> NCHW
    nchw = np.expand_dims(chw, axis=0)
    return nchw


def to_hwc(nchw: np.ndarray) -> np.ndarray:
    """Convert NCHW array back to HWC."""
    chw = nchw[0]
    hwc = np.transpose(chw, (1, 2, 0))
    return hwc


def prepare_input_tensor(
    image: np.ndarray,
    mean: Optional[np.ndarray] = None,
    std: Optional[np.ndarray] = None,
    scale: float = DEFAULT_SCALE,
    input_space: str = "BGR",
    model_space: str = "RGB",
) -> np.ndarray:
    """
    Full normalization pipeline: BGR image -> normalized NCHW tensor.

    Args:
        image: Input BGR image (H, W, C).
        mean: Mean values (RGB order).
        std: Std values (RGB order).
        scale: Pixel scale.
        input_space: Input colour space.
        model_space: Model colour space.

    Returns:
        tensor: NCHW float32 tensor (1, C, H, W).
    """
    normalized = normalize_image(image, mean, std, scale, input_space, model_space)
    tensor = to_nchw(normalized)
    return tensor
