"""Classical (non-deep-learning) baseline: MOG2 background subtraction +
contour blobs + greedy centroid tracking + line-crossing counting.

This is 'Alternative A' from the proposal. It is implemented so the midterm
report can compare the chosen YOLOv8+ByteTrack system against it with data:
it cannot classify vehicle types and merges overlapping vehicles into one blob.

Usage:
    python src/classical_baseline.py data/traffic.mp4 --out output/classical
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np


class CentroidTracker:
    """Greedy nearest-centroid association with a max-distance gate."""

    def __init__(self, max_dist: float = 60.0, max_missed: int = 8):
        self.next_id = 1
        self.tracks: dict[int, dict] = {}  # id -> {c: (x,y), missed: int}
        self.max_dist = max_dist
        self.max_missed = max_missed

    def update(self, centroids: list[tuple[float, float]]) -> dict[int, tuple[float, float]]:
        assigned: dict[int, tuple[float, float]] = {}
        unmatched = list(centroids)
        # match existing tracks to the nearest new centroid
        for tid, tr in sorted(self.tracks.items()):
            if not unmatched:
                break
            dists = [np.hypot(c[0] - tr["c"][0], c[1] - tr["c"][1]) for c in unmatched]
            j = int(np.argmin(dists))
            if dists[j] < self.max_dist:
                c = unmatched.pop(j)
                tr["c"], tr["missed"] = c, 0
                assigned[tid] = c
        # unmatched centroids become new tracks
        for c in unmatched:
            self.tracks[self.next_id] = {"c": c, "missed": 0}
            assigned[self.next_id] = c
            self.next_id += 1
        # age out unmatched tracks
        for tid in list(self.tracks):
            if tid not in assigned:
                self.tracks[tid]["missed"] += 1
                if self.tracks[tid]["missed"] > self.max_missed:
                    del self.tracks[tid]
        return assigned


def run(video: str, out_dir: str, line_rel: float = 0.55, min_area: int = 400,
        save_video: bool = True, max_frames: int | None = None) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        raise SystemExit(f"cannot open {video}")
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 25
    line_y = int(h * line_rel)

    bg = cv2.createBackgroundSubtractorMOG2(history=300, varThreshold=32,
                                            detectShadows=True)
    tracker = CentroidTracker()
    last_y: dict[int, float] = {}
    counted: set[int] = set()
    total = 0

    writer = None
    if save_video:
        writer = cv2.VideoWriter(str(out / "annotated.mp4"),
                                 cv2.VideoWriter_fourcc(*"mp4v"), src_fps, (w, h))

    n, t0 = 0, time.time()
    sample_saved = False
    while True:
        ok, frame = cap.read()
        if not ok or (max_frames and n >= max_frames):
            break
        n += 1
        fg = bg.apply(frame)
        # MOG2 marks shadows as 127 -> drop them, keep confident foreground
        _, fg = cv2.threshold(fg, 200, 255, cv2.THRESH_BINARY)
        fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        fg = cv2.dilate(fg, np.ones((7, 7), np.uint8), iterations=2)

        contours, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)
        blobs, centroids = [], []
        for c in contours:
            if cv2.contourArea(c) < min_area:
                continue
            x, y, bw_, bh_ = cv2.boundingRect(c)
            blobs.append((x, y, bw_, bh_))
            centroids.append((x + bw_ / 2, y + bh_ / 2))

        assigned = tracker.update(centroids)
        for tid, (cx, cy) in assigned.items():
            prev = last_y.get(tid)
            last_y[tid] = cy
            if prev is None or tid in counted:
                continue
            if (prev < line_y <= cy) or (prev > line_y >= cy):
                counted.add(tid)
                total += 1

        vis = frame.copy()
        cv2.line(vis, (0, line_y), (w, line_y), (0, 220, 255), 2)
        for (x, y, bw_, bh_) in blobs:
            cv2.rectangle(vis, (x, y), (x + bw_, y + bh_), (90, 90, 255), 2)
        cv2.putText(vis, f"classical (MOG2+blobs)  total: {total}",
                    (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255),
                    1, cv2.LINE_AA)
        if writer:
            writer.write(vis)
        if not sample_saved and total >= 1:
            cv2.imwrite(str(out / "sample_frame.png"), vis)
            sample_saved = True

    cap.release()
    if writer:
        writer.release()

    elapsed = time.time() - t0
    metrics = {
        "video": video,
        "method": "MOG2 + contour blobs + centroid tracker",
        "frames": n,
        "elapsed_s": round(elapsed, 2),
        "fps": round(n / elapsed, 2),
        "total_count": total,
        "per_class": None,  # classical method cannot classify
        "unique_tracks": tracker.next_id - 1,
    }
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video")
    p.add_argument("--out", default="output/classical")
    p.add_argument("--line", type=float, default=0.55)
    p.add_argument("--max-frames", type=int, default=None)
    p.add_argument("--no-video", action="store_true")
    a = p.parse_args()
    run(a.video, a.out, line_rel=a.line, save_video=not a.no_video,
        max_frames=a.max_frames)
