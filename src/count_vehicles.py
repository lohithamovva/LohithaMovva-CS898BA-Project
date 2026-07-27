"""Vehicle detection, tracking, and line-crossing counting.

Primary system : YOLOv8 detector + ByteTrack tracker (via ultralytics).
Counting logic : a virtual horizontal line; a track is counted once when its
                 centroid crosses the line, with direction (up/down).

Usage:
    python src/count_vehicles.py data/traffic.mp4 --out output/run1
    python src/count_vehicles.py data/traffic.mp4 --no-clahe --no-roi   # ablation
"""
from __future__ import annotations

import argparse
import json
import time
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

from processing import PreprocessConfig, Preprocessor

# COCO ids -> our vehicle classes (YOLOv8 pretrained on COCO)
VEHICLE_CLASSES = {2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}

COLORS = {
    "car": (80, 200, 255),
    "motorcycle": (255, 160, 80),
    "bus": (120, 255, 120),
    "truck": (200, 120, 255),
}


class LineCounter:
    """Counts each track once when its centroid crosses a horizontal line."""

    def __init__(self, line_y: int):
        self.line_y = line_y
        self.last_y: dict[int, float] = {}
        self.counted: set[int] = set()
        self.counts: dict[str, int] = defaultdict(int)
        self.direction: dict[str, int] = defaultdict(int)  # +1 down, -1 up

    def update(self, track_id: int, cy: float, cls_name: str) -> bool:
        prev = self.last_y.get(track_id)
        self.last_y[track_id] = cy
        if prev is None or track_id in self.counted:
            return False
        crossed_down = prev < self.line_y <= cy
        crossed_up = prev > self.line_y >= cy
        if crossed_down or crossed_up:
            self.counted.add(track_id)
            self.counts[cls_name] += 1
            self.direction["down" if crossed_down else "up"] += 1
            return True
        return False

    @property
    def total(self) -> int:
        return sum(self.counts.values())


def annotate(frame, boxes, counter, line_y, fps_now, label):
    h, w = frame.shape[:2]
    cv2.line(frame, (0, line_y), (w, line_y), (0, 220, 255), 2)
    for (x1, y1, x2, y2, tid, cls_name, conf) in boxes:
        color = COLORS.get(cls_name, (255, 255, 255))
        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
        cv2.putText(frame, f"#{tid} {cls_name} {conf:.2f}",
                    (int(x1), int(y1) - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                    color, 1, cv2.LINE_AA)
    hud = [f"pipeline: {label}",
           f"total: {counter.total}  " + "  ".join(
               f"{k}:{v}" for k, v in sorted(counter.counts.items())),
           f"up:{counter.direction['up']} down:{counter.direction['down']}  "
           f"{fps_now:.1f} FPS"]
    for i, line in enumerate(hud):
        cv2.putText(frame, line, (10, 24 + 22 * i), cv2.FONT_HERSHEY_SIMPLEX,
                    0.55, (255, 255, 255), 1, cv2.LINE_AA)
    return frame


def run(video: str, out_dir: str, cfg: PreprocessConfig, model_name: str = "yolov8n.pt",
        conf: float = 0.3, iou: float = 0.7, imgsz: int = 640,
        line_rel: float = 0.55, save_video: bool = True,
        max_frames: int | None = None,
        frame_transform=None) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    model = YOLO(model_name)
    pre = Preprocessor(cfg)

    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        raise SystemExit(f"cannot open {video}")
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 25
    line_y = int(h * line_rel)
    counter = LineCounter(line_y)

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
        if frame_transform is not None:
            frame = frame_transform(frame)
        processed = pre(frame)

        results = model.track(processed, persist=True, tracker="bytetrack.yaml",
                              conf=conf, iou=iou, imgsz=imgsz,
                              classes=list(VEHICLE_CLASSES),
                              verbose=False)
        boxes = []
        r = results[0]
        if r.boxes is not None and r.boxes.id is not None:
            for box, tid, cls_id, cf in zip(
                r.boxes.xyxy.cpu().numpy(), r.boxes.id.int().cpu().numpy(),
                r.boxes.cls.int().cpu().numpy(), r.boxes.conf.cpu().numpy(),
            ):
                cls_name = VEHICLE_CLASSES.get(int(cls_id))
                if cls_name is None:
                    continue
                x1, y1, x2, y2 = box
                counter.update(int(tid), (y1 + y2) / 2, cls_name)
                boxes.append((x1, y1, x2, y2, int(tid), cls_name, float(cf)))

        fps_now = n / max(1e-6, time.time() - t0)
        vis = annotate(frame.copy(), boxes, counter, line_y, fps_now, cfg.label())
        if writer:
            writer.write(vis)
        if not sample_saved and counter.total >= 1:
            cv2.imwrite(str(out / "sample_frame.png"), vis)
            sample_saved = True

    cap.release()
    if writer:
        writer.release()

    elapsed = time.time() - t0
    metrics = {
        "video": video,
        "model": model_name,
        "pipeline": cfg.label(),
        "conf": conf,
        "iou": iou,
        "imgsz": imgsz,
        "frames": n,
        "elapsed_s": round(elapsed, 2),
        "fps": round(n / elapsed, 2),
        "total_count": counter.total,
        "per_class": dict(counter.counts),
        "direction": dict(counter.direction),
        "unique_tracks": len(counter.last_y),
    }
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))
    return metrics


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video")
    p.add_argument("--out", default="output/run")
    p.add_argument("--model", default="yolov8n.pt")
    p.add_argument("--conf", type=float, default=0.3)
    p.add_argument("--iou", type=float, default=0.7,
                   help="NMS IoU threshold")
    p.add_argument("--imgsz", type=int, default=640,
                   help="inference image size")
    p.add_argument("--line", type=float, default=0.55,
                   help="counting line as fraction of frame height")
    p.add_argument("--max-frames", type=int, default=None)
    p.add_argument("--no-video", action="store_true")
    for stage in ("denoise", "clahe", "shadow", "roi"):
        p.add_argument(f"--no-{stage}", action="store_true")
    return p.parse_args()


if __name__ == "__main__":
    a = parse_args()
    cfg = PreprocessConfig(
        denoise=not a.no_denoise, clahe=not a.no_clahe,
        shadow=not a.no_shadow, roi=not a.no_roi,
    )
    run(a.video, a.out, cfg, model_name=a.model, conf=a.conf, iou=a.iou,
        imgsz=a.imgsz, line_rel=a.line, save_video=not a.no_video,
        max_frames=a.max_frames)
