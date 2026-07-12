"""Domain-engineering image-processing pipeline for traffic footage.

Every stage is individually toggleable so its contribution can be measured in
ablation experiments (with vs. without), as required by the course rubric.

Stages (in application order):
  1. denoise  - bilateral filter: suppresses sensor noise / rain speckle while
                keeping vehicle edges sharp.
  2. clahe    - Contrast-Limited Adaptive Histogram Equalization on the L
                channel (LAB space): recovers detail in dark / shadowed frames.
  3. shadow   - HSV-space shadow softening: lifts the V channel in low-value,
                low-saturation regions so cast shadows confuse the detector less.
  4. roi      - polygon mask restricted to the roadway: removes sky/buildings,
                cutting false positives and wasted computation.
  5. motion   - frame-differencing motion mask (used by the classical baseline
                and available as an attention prior).
  6. ipm      - Inverse Perspective Mapping (bird's-eye homography) used for
                the counting-line geometry, not fed to the detector.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import cv2
import numpy as np


@dataclass
class PreprocessConfig:
    denoise: bool = True
    clahe: bool = True
    shadow: bool = True
    roi: bool = True
    motion: bool = False          # motion mask is consumed by the classical baseline
    clahe_clip: float = 2.5
    clahe_grid: int = 8
    # ROI polygon in relative coords (x, y); default covers the road area of a
    # typical roadside surveillance viewpoint (full width, below the horizon).
    roi_poly: list[tuple[float, float]] = field(
        default_factory=lambda: [(0.0, 0.25), (1.0, 0.25), (1.0, 1.0), (0.0, 1.0)]
    )

    def label(self) -> str:
        on = [n for n in ("denoise", "clahe", "shadow", "roi") if getattr(self, n)]
        return "+".join(on) if on else "raw"


class Preprocessor:
    def __init__(self, cfg: PreprocessConfig):
        self.cfg = cfg
        self._clahe = cv2.createCLAHE(
            clipLimit=cfg.clahe_clip, tileGridSize=(cfg.clahe_grid, cfg.clahe_grid)
        )
        self._prev_gray: np.ndarray | None = None
        self._roi_mask: np.ndarray | None = None

    # ---------------- individual stages ----------------
    def apply_denoise(self, frame: np.ndarray) -> np.ndarray:
        return cv2.bilateralFilter(frame, d=5, sigmaColor=50, sigmaSpace=50)

    def apply_clahe(self, frame: np.ndarray) -> np.ndarray:
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        lab[:, :, 0] = self._clahe.apply(lab[:, :, 0])
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

    def apply_shadow_soften(self, frame: np.ndarray) -> np.ndarray:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype(np.float32)
        v, s = hsv[:, :, 2], hsv[:, :, 1]
        # cast shadows: dark but not colorful
        mask = ((v < 90) & (s < 90)).astype(np.float32)
        mask = cv2.GaussianBlur(mask, (15, 15), 0)
        hsv[:, :, 2] = np.clip(v * (1.0 + 0.45 * mask), 0, 255)
        return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    def roi_mask(self, shape: tuple[int, ...]) -> np.ndarray:
        if self._roi_mask is None or self._roi_mask.shape[:2] != shape[:2]:
            h, w = shape[:2]
            pts = np.array(
                [(int(x * w), int(y * h)) for x, y in self.cfg.roi_poly], np.int32
            )
            mask = np.zeros((h, w), np.uint8)
            cv2.fillPoly(mask, [pts], 255)
            self._roi_mask = mask
        return self._roi_mask

    def apply_roi(self, frame: np.ndarray) -> np.ndarray:
        return cv2.bitwise_and(frame, frame, mask=self.roi_mask(frame.shape))

    def motion_mask(self, frame: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
        if self._prev_gray is None:
            self._prev_gray = gray
            return np.full(gray.shape, 255, np.uint8)
        diff = cv2.absdiff(gray, self._prev_gray)
        self._prev_gray = gray
        _, mask = cv2.threshold(diff, 18, 255, cv2.THRESH_BINARY)
        return cv2.dilate(mask, np.ones((9, 9), np.uint8), iterations=2)

    # ---------------- full pipeline ----------------
    def __call__(self, frame: np.ndarray) -> np.ndarray:
        out = frame
        if self.cfg.denoise:
            out = self.apply_denoise(out)
        if self.cfg.clahe:
            out = self.apply_clahe(out)
        if self.cfg.shadow:
            out = self.apply_shadow_soften(out)
        if self.cfg.roi:
            out = self.apply_roi(out)
        return out


def ipm_homography(
    frame_shape: tuple[int, ...],
    src_rel: list[tuple[float, float]] | None = None,
) -> np.ndarray:
    """Homography mapping a road trapezoid to a bird's-eye rectangle.

    Used to place/measure the counting line in road-plane coordinates so that
    'distance travelled' is consistent regardless of image position.
    """
    h, w = frame_shape[:2]
    if src_rel is None:
        src_rel = [(0.15, 0.35), (0.85, 0.35), (1.0, 1.0), (0.0, 1.0)]
    src = np.float32([(x * w, y * h) for x, y in src_rel])
    dst = np.float32([(0, 0), (w, 0), (w, h), (0, h)])
    return cv2.getPerspectiveTransform(src, dst)


def warp_ipm(frame: np.ndarray, H: np.ndarray) -> np.ndarray:
    h, w = frame.shape[:2]
    return cv2.warpPerspective(frame, H, (w, h))
