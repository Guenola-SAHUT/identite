"""Colour conversions and contrast checks.

CIELAB (D65) is used to measure and change colours, because its lightness L*
follows the eye. The contrast ratio is the one of WCAG 2.2: text needs 4.5:1
(level AA) and large text (24 px, or 18.66 px bold) needs 3:1.
"""
from __future__ import annotations

import math

import numpy as np

WHITE_POINT = np.array([0.95047, 1.0, 1.08883])
SRGB_TO_XYZ = np.array([
    [0.4124564, 0.3575761, 0.1804375],
    [0.2126729, 0.7151522, 0.0721750],
    [0.0193339, 0.1191920, 0.9503041],
])
XYZ_TO_SRGB = np.linalg.inv(SRGB_TO_XYZ)


def _linear(channel: np.ndarray) -> np.ndarray:
    return np.where(channel <= 0.04045, channel / 12.92, ((channel + 0.055) / 1.055) ** 2.4)


def _gamma(channel: np.ndarray) -> np.ndarray:
    channel = np.clip(channel, 0, 1)
    return np.where(channel <= 0.0031308, channel * 12.92, 1.055 * channel ** (1 / 2.4) - 0.055)


def rgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    """Convert an array of sRGB values (0 to 255, last axis RGB) to CIELAB."""
    xyz = _linear(np.asarray(rgb, dtype=float) / 255) @ SRGB_TO_XYZ.T / WHITE_POINT
    epsilon, kappa = 216 / 24389, 24389 / 27
    f = np.where(xyz > epsilon, np.cbrt(xyz), (kappa * xyz + 16) / 116)
    return np.stack([
        116 * f[..., 1] - 16,
        500 * (f[..., 0] - f[..., 1]),
        200 * (f[..., 1] - f[..., 2]),
    ], axis=-1)


def lab_to_rgb(lab: np.ndarray) -> np.ndarray:
    lab = np.asarray(lab, dtype=float)
    fy = (lab[..., 0] + 16) / 116
    fx = fy + lab[..., 1] / 500
    fz = fy - lab[..., 2] / 200
    epsilon, kappa = 216 / 24389, 24389 / 27
    f = np.stack([fx, fy, fz], axis=-1)
    xyz = np.where(f ** 3 > epsilon, f ** 3, (116 * f - 16) / kappa)
    xyz[..., 1] = np.where(lab[..., 0] > kappa * epsilon, fy ** 3, lab[..., 0] / kappa)
    return _gamma((xyz * WHITE_POINT) @ XYZ_TO_SRGB.T) * 255


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb) -> str:
    return "#" + "".join(f"{int(round(min(255, max(0, c)))):02x}" for c in rgb)


def lab_of(value: str) -> np.ndarray:
    return rgb_to_lab(np.array(hex_to_rgb(value)))


def lch_of(value: str) -> tuple[float, float, float]:
    lightness, a, b = lab_of(value)
    return float(lightness), float(math.hypot(a, b)), float(math.degrees(math.atan2(b, a)) % 360)


def with_lightness(value: str, lightness: float, chroma_factor: float = 1.0) -> str:
    """Keep the hue of a colour, set its L*, and scale its chroma."""
    _, a, b = lab_of(value)
    return rgb_to_hex(lab_to_rgb(np.array([lightness, a * chroma_factor, b * chroma_factor])))


def relative_luminance(value: str) -> float:
    r, g, b = _linear(np.array(hex_to_rgb(value)) / 255)
    return float(0.2126 * r + 0.7152 * g + 0.0722 * b)


def contrast(first: str, second: str) -> float:
    high, low = sorted((relative_luminance(first), relative_luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)
