#!/usr/bin/env python3
"""
SAUVC 2027 - Preprocessing Pipeline Module (Phase 5)

Complete preprocessing pipeline that ties together:
- Image resize (letterbox, aspect-ratio preserved)
- Normalization (BGR→RGB, ImageNet mean/std)
- Colour analysis (HSV, dominant colour, stripe analysis)
- Optional enhancement (CLAHE, gamma, white balance, brightness/contrast)

Consistent with configs/preprocessing.yaml — SAME config used for training and inference.

Output: NCHW float32 tensor ready for ONNX Runtime / PyTorch model input.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import cv2
import numpy as np
import yaml

from preprocessing.color_analysis import bgr_to_hsv, colour_confidence, dominant_colour
from preprocessing.enhancement import enhance_underwater
from preprocessing.image_resize import (
    inverse_letterbox_bbox,
    letterbox_resize,
    resize_image,
)
from preprocessing.normalization import prepare_input_tensor


@dataclass
class PreprocessingConfig:
    """Preprocessing configuration — must match configs/preprocessing.yaml."""

    target_width: int = 640
    target_height: int = 640
    preserve_aspect_ratio: bool = True
    pad_color: Tuple[int, int, int] = (114, 114, 114)
    interpolation: str = "linear"

    input_space: str = "BGR"
    model_space: str = "RGB"
    normalize: bool = True
    mean: Tuple[float, float, float] = (0.485, 0.456, 0.406)
    std: Tuple[float, float, float] = (0.229, 0.224, 0.225)
    scale: float = 1.0 / 255.0

    enhancement_enabled: bool = False
    clahe: bool = False
    gamma_correction: bool = False
    white_balance: bool = False
    brightness: float = 1.0
    contrast: float = 1.0
    hsv_analysis: bool = False
    underwater_enhancement: bool = False

    tensor_layout: str = "NCHW"
    tensor_dtype: str = "float32"
    batch_size: int = 1

    @classmethod
    def from_yaml(cls, yaml_path: Path) -> "PreprocessingConfig":
        """Load configuration from YAML file."""
        with open(yaml_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)

        inp = cfg.get("input", {})
        col = cfg.get("color", {})
        enh = cfg.get("enhancement", {})
        out = cfg.get("output", {})

        return cls(
            target_width=inp.get("width", 640),
            target_height=inp.get("height", 640),
            preserve_aspect_ratio=inp.get("preserve_aspect_ratio", True),
            pad_color=tuple(inp.get("pad_color", [114, 114, 114])),
            interpolation=inp.get("interpolation", "linear"),
            input_space=col.get("input_space", "BGR"),
            model_space=col.get("model_space", "RGB"),
            normalize=col.get("normalize", True),
            mean=tuple(col.get("mean", [0.485, 0.456, 0.406])),
            std=tuple(col.get("std", [0.229, 0.224, 0.225])),
            scale=col.get("scale", 1.0 / 255.0),
            enhancement_enabled=enh.get("enabled", False),
            clahe=enh.get("clahe", False),
            gamma_correction=enh.get("gamma_correction", False),
            white_balance=enh.get("white_balance", False),
            brightness=enh.get("brightness", 1.0),
            contrast=enh.get("contrast", 1.0),
            hsv_analysis=enh.get("hsv_analysis", False),
            underwater_enhancement=enh.get("underwater_enhancement", False),
            tensor_layout=out.get("tensor_layout", "NCHW"),
            tensor_dtype=out.get("tensor_dtype", "float32"),
            batch_size=out.get("batch_size", 1),
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "target_width": self.target_width,
            "target_height": self.target_height,
            "preserve_aspect_ratio": self.preserve_aspect_ratio,
            "pad_color": list(self.pad_color),
            "input_space": self.input_space,
            "model_space": self.model_space,
            "normalize": self.normalize,
            "mean": list(self.mean),
            "std": list(self.std),
            "scale": self.scale,
            "enhancement_enabled": self.enhancement_enabled,
            "tensor_layout": self.tensor_layout,
            "tensor_dtype": self.tensor_dtype,
        }


@dataclass
class PreprocessingResult:
    """Result of preprocessing pipeline."""

    tensor: np.ndarray  # NCHW float32 tensor
    original_shape: Tuple[int, int]  # (height, width)
    target_shape: Tuple[int, int]  # (height, width)
    scale: float  # letterbox scale factor
    pad: Tuple[int, int]  # (pad_left, pad_top)
    dominant_colour: Optional[str] = None
    colour_confidence: Optional[Dict[str, float]] = None


class PreprocessingPipeline:
    """
    Complete preprocessing pipeline for SAUVC AUV AI system.

    The same pipeline instance and configuration MUST be used for both
    training and inference to ensure consistency.
    """

    def __init__(self, config: Optional[PreprocessingConfig] = None, yaml_path: Optional[Path] = None):
        if yaml_path is not None:
            self.config = PreprocessingConfig.from_yaml(yaml_path)
        elif config is not None:
            self.config = config
        else:
            self.config = PreprocessingConfig()

        self._interpolation_map = {
            "linear": cv2.INTER_LINEAR,
            "cubic": cv2.INTER_CUBIC,
            "area": cv2.INTER_AREA,
            "nearest": cv2.INTER_NEAREST,
        }

    def preprocess(
        self,
        image: np.ndarray,
        analyse_colour: bool = False,
    ) -> PreprocessingResult:
        """
        Run full preprocessing pipeline on an image.

        Args:
            image: Input BGR image (H, W, C) (OpenCV default).
            analyse_colour: If True, perform HSV colour analysis.

        Returns:
            PreprocessingResult with NCHW tensor and metadata.
        """
        original_shape = (image.shape[0], image.shape[1])

        # Step 1: Optional enhancement (colour-preserving, disabled by default)
        if self.config.enhancement_enabled:
            image = enhance_underwater(
                image,
                clahe_enabled=self.config.clahe,
                gamma_enabled=self.config.gamma_correction,
                gamma=1.0,  # Use default gamma
                white_balance_enabled=self.config.white_balance,
                brightness=self.config.brightness,
                contrast=self.config.contrast,
            )

        # Step 2: Resize with aspect-ratio preservation
        interp = self._interpolation_map.get(self.config.interpolation, cv2.INTER_LINEAR)
        resized, scale, pad = letterbox_resize(
            image,
            self.config.target_width,
            self.config.target_height,
            pad_color=self.config.pad_color,
            interpolation=interp,
        )

        # Step 3: Normalize to NCHW tensor
        tensor = prepare_input_tensor(
            resized,
            mean=np.array(self.config.mean, dtype=np.float32),
            std=np.array(self.config.std, dtype=np.float32),
            scale=self.config.scale,
            input_space=self.config.input_space,
            model_space=self.config.model_space,
        )

        # Step 4: Optional colour analysis
        dominant_colour_name = None
        colour_conf = None
        if analyse_colour and self.config.hsv_analysis:
            hsv = bgr_to_hsv(image)
            dominant_colour_name = dominant_colour(image)
            colour_conf = {}
            for colour_name in ["red", "blue", "green", "yellow", "orange", "black", "white"]:
                colour_conf[colour_name] = colour_confidence(hsv, colour_name)

        return PreprocessingResult(
            tensor=tensor,
            original_shape=original_shape,
            target_shape=(self.config.target_height, self.config.target_width),
            scale=scale,
            pad=pad,
            dominant_colour=dominant_colour_name,
            colour_confidence=colour_conf,
        )

    def preprocess_batch(
        self,
        images: list,
        analyse_colour: bool = False,
    ) -> list:
        """
        Preprocess a batch of images.

        Args:
            images: List of BGR images.
            analyse_colour: If True, perform HSV colour analysis.

        Returns:
            List of PreprocessingResult.
        """
        return [self.preprocess(img, analyse_colour) for img in images]

    def get_config_hash(self) -> str:
        """Get hash of configuration for verifying train/inference consistency."""
        import hashlib
        import json

        cfg_str = json.dumps(self.to_dict(), sort_keys=True)
        return hashlib.sha256(cfg_str.encode()).hexdigest()[:16]


def preprocess_image(
    image_path: Path,
    config: Optional[PreprocessingConfig] = None,
    yaml_path: Optional[Path] = None,
) -> PreprocessingResult:
    """
    Convenience function: load image and run preprocessing.

    Args:
        image_path: Path to image file.
        config: Preprocessing configuration.
        yaml_path: Path to preprocessing YAML config.

    Returns:
        PreprocessingResult.
    """
    pipeline = PreprocessingPipeline(config=config, yaml_path=yaml_path)
    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError(f"Could not load image: {image_path}")
    return pipeline.preprocess(image)


def verify_train_inference_consistency(
    train_config_path: Path,
    inference_config_path: Path,
) -> bool:
    """
    Verify that training and inference preprocessing configs are identical.

    Args:
        train_config_path: Path to training preprocessing YAML.
        inference_config_path: Path to inference preprocessing YAML.

    Returns:
        True if configs match, False otherwise.
    """
    cfg_train = PreprocessingConfig.from_yaml(train_config_path)
    cfg_inf = PreprocessingConfig.from_yaml(inference_config_path)
    return cfg_train.to_dict() == cfg_inf.to_dict()
