"""Condition-stress transforms for Final-phase day/night/rain evaluation.

UA-DETRAC's official server remained offline through the final phase, so we
synthesize night / rain / fog degradations on the verified daytime clips.
This keeps the midterm's planned *per-condition* evaluation protocol while
remaining reproducible from the committed footage.
"""
from __future__ import annotations

from typing import Callable

import cv2
import numpy as np


Transform = Callable[[np.ndarray], np.ndarray]


def identity(frame: np.ndarray) -> np.ndarray:
    return frame


def night(frame: np.ndarray) -> np.ndarray:
    """Simulate dusk/night: darken + cool cast + mild sensor noise."""
    out = (frame.astype(np.float32) * 0.35).clip(0, 255).astype(np.uint8)
    # cool blueish cast
    b, g, r = cv2.split(out)
    b = np.clip(b.astype(np.int16) + 18, 0, 255).astype(np.uint8)
    r = np.clip(r.astype(np.int16) - 12, 0, 255).astype(np.uint8)
    out = cv2.merge([b, g, r])
    noise = np.random.default_rng(42).normal(0, 8, out.shape).astype(np.float32)
    return np.clip(out.astype(np.float32) + noise, 0, 255).astype(np.uint8)


def rain(frame: np.ndarray) -> np.ndarray:
    """Simulate rain: slight blur + salt/pepper + vertical streak noise."""
    out = cv2.GaussianBlur(frame, (3, 3), 0)
    rng = np.random.default_rng(7)
    h, w = out.shape[:2]
    # rain streaks
    streak = np.zeros((h, w), np.float32)
    for _ in range(max(80, w // 8)):
        x = int(rng.integers(0, w))
        length = int(rng.integers(12, 40))
        y0 = int(rng.integers(0, max(1, h - length)))
        intensity = float(rng.uniform(40, 120))
        for dy in range(length):
            xx = min(w - 1, x + dy // 6)
            streak[y0 + dy, xx] = intensity
    streak = cv2.GaussianBlur(streak, (1, 7), 0)
    out = np.clip(out.astype(np.float32) + streak[:, :, None], 0, 255).astype(np.uint8)
    # speckle
    mask = rng.random((h, w)) < 0.004
    out[mask] = 255
    return out


def fog(frame: np.ndarray) -> np.ndarray:
    """Simulate haze/fog: blend toward a bright gray veil + mild blur."""
    haze = np.full_like(frame, 180, dtype=np.uint8)
    out = cv2.addWeighted(frame, 0.55, haze, 0.45, 0)
    return cv2.GaussianBlur(out, (5, 5), 0)


def harsh_shadow(frame: np.ndarray) -> np.ndarray:
    """Simulate hard cast shadows: darken a large lower-road band."""
    out = frame.copy().astype(np.float32)
    h, w = out.shape[:2]
    half = h // 2
    band = np.linspace(1.0, 0.35, h - half, dtype=np.float32).reshape(-1, 1, 1)
    out[half:, :, :] *= band
    return out.clip(0, 255).astype(np.uint8)


CONDITIONS: dict[str, Transform] = {
    "day": identity,
    "night": night,
    "rain": rain,
    "fog": fog,
    "harsh_shadow": harsh_shadow,
}
