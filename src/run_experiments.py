"""Midterm experiment driver: baselines + ablations on the sample videos.

Runs:
  1. YOLOv8+ByteTrack with the FULL image-processing pipeline
  2. Ablations - each processing stage disabled one at a time, plus RAW frames
  3. The classical MOG2 baseline (Alternative A from the proposal)

Then writes a comparison table (CSV), bar charts (counts + FPS), and a
pipeline-stage visualization figure into output/midterm/.

Usage:
    python src/run_experiments.py            # both videos
    python src/run_experiments.py --video data/traffic.mp4
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import classical_baseline
import count_vehicles
from processing import PreprocessConfig, Preprocessor, ipm_homography, warp_ipm

OUT = Path("output/midterm")

ABLATIONS = [
    ("full", {}),
    ("no_clahe", {"clahe": False}),
    ("no_roi", {"roi": False}),
    ("no_shadow", {"shadow": False}),
    ("no_denoise", {"denoise": False}),
    ("raw", {"denoise": False, "clahe": False, "shadow": False, "roi": False}),
]


def pipeline_stage_figure(video: str, out_path: Path, frame_idx: int = 60) -> None:
    """Grid figure showing every processing stage on one frame (for the report)."""
    cap = cv2.VideoCapture(video)
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
    ok, frame = cap.read()
    # feed one earlier frame so the motion mask has a reference
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx - 2)
    _, prev = cap.read()
    cap.release()
    if not ok:
        raise SystemExit(f"cannot read frame {frame_idx} of {video}")

    pre = Preprocessor(PreprocessConfig())
    pre.motion_mask(prev)
    stages = [
        ("1. Raw frame", frame),
        ("2. Bilateral denoise", pre.apply_denoise(frame)),
        ("3. CLAHE (illumination)", pre.apply_clahe(frame)),
        ("4. Shadow softening (HSV)", pre.apply_shadow_soften(frame)),
        ("5. ROI mask (roadway)", pre.apply_roi(frame)),
        ("6. Motion mask", cv2.cvtColor(pre.motion_mask(frame), cv2.COLOR_GRAY2BGR)),
        ("7. Full pipeline", Preprocessor(PreprocessConfig())(frame)),
        ("8. IPM bird's-eye warp", warp_ipm(frame, ipm_homography(frame.shape))),
    ]
    fig, axes = plt.subplots(2, 4, figsize=(18, 7.5))
    for ax, (name, img) in zip(axes.flat, stages):
        ax.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        ax.set_title(name, fontsize=11)
        ax.axis("off")
    fig.suptitle("Image-processing pipeline stages (domain engineering)", fontsize=14)
    fig.tight_layout()
    fig.savefig(out_path, dpi=130)
    plt.close(fig)


def comparison_charts(rows: list[dict], video_name: str, out_dir: Path) -> None:
    rows = [r for r in rows if r["video_name"] == video_name]
    labels = [r["run"] for r in rows]
    counts = [r["total_count"] for r in rows]
    fps = [r["fps"] for r in rows]

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.5))
    colors = ["#22d3ee" if l == "full" else ("#f87171" if l == "classical"
              else "#93a3bd") for l in labels]
    a1.bar(labels, counts, color=colors)
    a1.set_title(f"Vehicles counted — {video_name}")
    a1.set_ylabel("line-crossing count")
    a2.bar(labels, fps, color=colors)
    a2.set_title(f"Throughput — {video_name}")
    a2.set_ylabel("FPS (CPU)")
    for ax in (a1, a2):
        ax.tick_params(axis="x", rotation=30)
        ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_dir / f"comparison_{video_name}.png", dpi=130)
    plt.close(fig)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--video", action="append",
                   default=None, help="video path (repeatable)")
    p.add_argument("--max-frames", type=int, default=None)
    a = p.parse_args()
    videos = a.video or ["data/highway_720p.mp4", "data/street.mp4"]

    OUT.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []

    for video in videos:
        vname = Path(video).stem
        pipeline_stage_figure(video, OUT / f"pipeline_stages_{vname}.png")

        for run_name, overrides in ABLATIONS:
            cfg = PreprocessConfig(**overrides)
            m = count_vehicles.run(
                video, str(OUT / f"{vname}_{run_name}"), cfg,
                save_video=(run_name == "full"), max_frames=a.max_frames,
            )
            rows.append({"video_name": vname, "run": run_name, **m})

        m = classical_baseline.run(video, str(OUT / f"{vname}_classical"),
                                   save_video=True, max_frames=a.max_frames)
        rows.append({"video_name": vname, "run": "classical",
                     "pipeline": "none", "per_class": None,
                     "direction": None, **{k: m[k] for k in
                     ("video", "frames", "elapsed_s", "fps", "total_count",
                      "unique_tracks")}})

        comparison_charts(rows, vname, OUT)

    with (OUT / "results.csv").open("w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["video", "run", "pipeline", "frames", "fps",
                     "total_count", "per_class", "unique_tracks"])
        for r in rows:
            wr.writerow([r["video_name"], r["run"], r.get("pipeline"),
                         r["frames"], r["fps"], r["total_count"],
                         json.dumps(r.get("per_class")), r["unique_tracks"]])
    (OUT / "results.json").write_text(json.dumps(rows, indent=2))
    print(f"\nAll results written to {OUT}/")


if __name__ == "__main__":
    main()
