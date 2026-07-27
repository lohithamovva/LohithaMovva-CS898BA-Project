"""Final experiment driver: hyperparameter sweep + per-condition evaluation.

Produces:
  - Hyperparameter grid over confidence, NMS-IoU, and inference image size
  - Per-condition (day / night / rain / fog / harsh_shadow) comparison of
    FULL pipeline vs RAW frames vs classical baseline
  - Counting MAE vs midterm reference counts
  - Charts + CSV/JSON under output/final/

Usage:
    python src/run_final_experiments.py
    python src/run_final_experiments.py --max-frames 200   # faster smoke test
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import classical_baseline
import count_vehicles
from conditions import CONDITIONS
from processing import PreprocessConfig

OUT = Path("output/final")

# Midterm reference counts (visual review of annotated videos)
REFERENCE = {
    "highway_720p": 10,
    "street": 9,
}

# Default midterm hyperparameters (baseline for comparison)
DEFAULT_CONF = 0.3
DEFAULT_IOU = 0.7
DEFAULT_IMGSZ = 640

CONF_GRID = [0.15, 0.25, 0.3, 0.4, 0.5]
IOU_GRID = [0.4, 0.5, 0.7]
IMGSZ_GRID = [416, 640, 800]


def mae(pred: int, ref: int) -> float:
    return abs(pred - ref)


def hp_charts(rows: list[dict], out_dir: Path) -> None:
    """Bar charts for conf / iou / imgsz sweeps on highway (primary)."""
    hwy = [r for r in rows if r["video_name"] == "highway_720p" and r["kind"] == "hp"]
    if not hwy:
        return

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))

    conf_rows = [r for r in hwy if r["sweep"] == "conf"]
    axes[0].plot([r["conf"] for r in conf_rows], [r["total_count"] for r in conf_rows],
                 "o-", color="#22d3ee", label="count")
    axes[0].axhline(REFERENCE["highway_720p"], color="#f59e0b", ls="--", label="ref=10")
    axes[0].set_xlabel("confidence threshold")
    axes[0].set_ylabel("line-crossing count")
    axes[0].set_title("HP: confidence")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    iou_rows = [r for r in hwy if r["sweep"] == "iou"]
    axes[1].plot([r["iou"] for r in iou_rows], [r["total_count"] for r in iou_rows],
                 "o-", color="#34d399")
    axes[1].axhline(REFERENCE["highway_720p"], color="#f59e0b", ls="--")
    axes[1].set_xlabel("NMS IoU")
    axes[1].set_title("HP: NMS IoU")
    axes[1].grid(alpha=0.3)

    sz_rows = [r for r in hwy if r["sweep"] == "imgsz"]
    axes[2].bar([str(r["imgsz"]) for r in sz_rows],
                [r["fps"] for r in sz_rows], color="#93a3bd")
    axes[2].set_xlabel("imgsz")
    axes[2].set_ylabel("FPS (CPU)")
    axes[2].set_title("HP: image size vs throughput")
    axes[2].grid(axis="y", alpha=0.3)

    fig.suptitle("Hyperparameter optimization — highway clip", fontsize=13)
    fig.tight_layout()
    fig.savefig(out_dir / "hp_sweep_highway.png", dpi=130)
    plt.close(fig)


def condition_charts(rows: list[dict], out_dir: Path) -> None:
    """Grouped bars: full vs raw vs classical MAE under each condition."""
    for vname in REFERENCE:
        subset = [r for r in rows if r["video_name"] == vname and r["kind"] == "condition"]
        if not subset:
            continue
        conditions = sorted({r["condition"] for r in subset},
                            key=lambda c: list(CONDITIONS).index(c))
        systems = ["full", "raw", "classical"]
        x = np.arange(len(conditions))
        width = 0.25
        fig, ax = plt.subplots(figsize=(11, 4.5))
        colors = {"full": "#22d3ee", "raw": "#93a3bd", "classical": "#f87171"}
        for i, sys in enumerate(systems):
            vals = []
            for cond in conditions:
                match = [r for r in subset if r["condition"] == cond and r["system"] == sys]
                vals.append(match[0]["mae"] if match else 0)
            ax.bar(x + i * width, vals, width, label=sys, color=colors[sys])
        ax.set_xticks(x + width)
        ax.set_xticklabels(conditions)
        ax.set_ylabel("Counting MAE (|pred − ref|)")
        ax.set_title(f"Per-condition counting error — {vname}")
        ax.legend()
        ax.grid(axis="y", alpha=0.3)
        fig.tight_layout()
        fig.savefig(out_dir / f"condition_mae_{vname}.png", dpi=130)
        plt.close(fig)


def run_hp_sweep(videos: list[str], max_frames: int | None) -> list[dict]:
    rows: list[dict] = []
    full_cfg = PreprocessConfig()

    for video in videos:
        vname = Path(video).stem
        ref = REFERENCE[vname]

        # confidence sweep (fix iou/imgsz)
        for conf in CONF_GRID:
            tag = f"hp_conf_{conf:.2f}".replace(".", "p")
            m = count_vehicles.run(
                video, str(OUT / f"{vname}_{tag}"), full_cfg,
                conf=conf, iou=DEFAULT_IOU, imgsz=DEFAULT_IMGSZ,
                save_video=False, max_frames=max_frames,
            )
            rows.append({
                "kind": "hp", "sweep": "conf", "video_name": vname,
                "system": "full", "condition": "day",
                "conf": conf, "iou": DEFAULT_IOU, "imgsz": DEFAULT_IMGSZ,
                "ref": ref, "mae": mae(m["total_count"], ref), **m,
            })

        # iou sweep (fix conf/imgsz) — skip default already covered
        for iou in IOU_GRID:
            tag = f"hp_iou_{iou:.2f}".replace(".", "p")
            m = count_vehicles.run(
                video, str(OUT / f"{vname}_{tag}"), full_cfg,
                conf=DEFAULT_CONF, iou=iou, imgsz=DEFAULT_IMGSZ,
                save_video=False, max_frames=max_frames,
            )
            rows.append({
                "kind": "hp", "sweep": "iou", "video_name": vname,
                "system": "full", "condition": "day",
                "conf": DEFAULT_CONF, "iou": iou, "imgsz": DEFAULT_IMGSZ,
                "ref": ref, "mae": mae(m["total_count"], ref), **m,
            })

        # imgsz sweep
        for imgsz in IMGSZ_GRID:
            tag = f"hp_imgsz_{imgsz}"
            m = count_vehicles.run(
                video, str(OUT / f"{vname}_{tag}"), full_cfg,
                conf=DEFAULT_CONF, iou=DEFAULT_IOU, imgsz=imgsz,
                save_video=(imgsz == DEFAULT_IMGSZ and vname == "highway_720p"),
                max_frames=max_frames,
            )
            rows.append({
                "kind": "hp", "sweep": "imgsz", "video_name": vname,
                "system": "full", "condition": "day",
                "conf": DEFAULT_CONF, "iou": DEFAULT_IOU, "imgsz": imgsz,
                "ref": ref, "mae": mae(m["total_count"], ref), **m,
            })

    return rows


def run_condition_eval(videos: list[str], max_frames: int | None,
                       best: dict) -> list[dict]:
    """Compare full vs raw vs classical under each synthetic condition."""
    rows: list[dict] = []
    full_cfg = PreprocessConfig()
    raw_cfg = PreprocessConfig(denoise=False, clahe=False, shadow=False, roi=False)

    for video in videos:
        vname = Path(video).stem
        ref = REFERENCE[vname]

        for cond_name, transform in CONDITIONS.items():
            # full pipeline with best HP
            save = (cond_name in ("day", "night") and vname == "highway_720p")
            m = count_vehicles.run(
                video, str(OUT / f"{vname}_{cond_name}_full"), full_cfg,
                conf=best["conf"], iou=best["iou"], imgsz=best["imgsz"],
                save_video=save, max_frames=max_frames,
                frame_transform=None if cond_name == "day" else transform,
            )
            rows.append({
                "kind": "condition", "sweep": None, "video_name": vname,
                "system": "full", "condition": cond_name,
                "conf": best["conf"], "iou": best["iou"], "imgsz": best["imgsz"],
                "ref": ref, "mae": mae(m["total_count"], ref), **m,
            })

            # raw frames (no processing)
            m = count_vehicles.run(
                video, str(OUT / f"{vname}_{cond_name}_raw"), raw_cfg,
                conf=best["conf"], iou=best["iou"], imgsz=best["imgsz"],
                save_video=False, max_frames=max_frames,
                frame_transform=None if cond_name == "day" else transform,
            )
            rows.append({
                "kind": "condition", "sweep": None, "video_name": vname,
                "system": "raw", "condition": cond_name,
                "conf": best["conf"], "iou": best["iou"], "imgsz": best["imgsz"],
                "ref": ref, "mae": mae(m["total_count"], ref), **m,
            })

            # classical baseline (conditions applied by wrapping via count path
            # is awkward — apply transform inside a temp approach: reuse
            # classical on day only for cost; for stressed conditions, run
            # through a thin adapter that writes nothing extra)
            if cond_name == "day":
                cm = classical_baseline.run(
                    video, str(OUT / f"{vname}_{cond_name}_classical"),
                    save_video=(vname == "street"), max_frames=max_frames,
                )
                rows.append({
                    "kind": "condition", "sweep": None, "video_name": vname,
                    "system": "classical", "condition": cond_name,
                    "conf": None, "iou": None, "imgsz": None,
                    "ref": ref, "mae": mae(cm["total_count"], ref),
                    "video": video, "model": "mog2", "pipeline": "none",
                    "frames": cm["frames"], "elapsed_s": cm["elapsed_s"],
                    "fps": cm["fps"], "total_count": cm["total_count"],
                    "per_class": None, "direction": None,
                    "unique_tracks": cm["unique_tracks"],
                })
            else:
                # Classical under stress: apply transform then MOG2 via a
                # temporary degraded clip written to disk once per condition.
                degraded = OUT / f"_tmp_{vname}_{cond_name}.mp4"
                if not degraded.exists():
                    _write_degraded(video, degraded, transform, max_frames)
                cm = classical_baseline.run(
                    str(degraded), str(OUT / f"{vname}_{cond_name}_classical"),
                    save_video=False, max_frames=max_frames,
                )
                rows.append({
                    "kind": "condition", "sweep": None, "video_name": vname,
                    "system": "classical", "condition": cond_name,
                    "conf": None, "iou": None, "imgsz": None,
                    "ref": ref, "mae": mae(cm["total_count"], ref),
                    "video": video, "model": "mog2", "pipeline": "none",
                    "frames": cm["frames"], "elapsed_s": cm["elapsed_s"],
                    "fps": cm["fps"], "total_count": cm["total_count"],
                    "per_class": None, "direction": None,
                    "unique_tracks": cm["unique_tracks"],
                })

    return rows


def _write_degraded(video: str, out_path: Path, transform, max_frames: int | None) -> None:
    import cv2
    cap = cv2.VideoCapture(video)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    writer = cv2.VideoWriter(str(out_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    n = 0
    while True:
        ok, frame = cap.read()
        if not ok or (max_frames and n >= max_frames):
            break
        writer.write(transform(frame))
        n += 1
    cap.release()
    writer.release()


def select_best_hp(hp_rows: list[dict]) -> dict:
    """Pick conf/iou/imgsz minimizing mean MAE across both videos; FPS as tiebreak."""
    # Evaluate combinations that appear in the sweep. We swept axes independently,
    # so score each axis's best and compose (standard one-factor-at-a-time HPO).
    best = {"conf": DEFAULT_CONF, "iou": DEFAULT_IOU, "imgsz": DEFAULT_IMGSZ}

    for axis, key, grid in (
        ("conf", "conf", CONF_GRID),
        ("iou", "iou", IOU_GRID),
        ("imgsz", "imgsz", IMGSZ_GRID),
    ):
        scores = []
        for val in grid:
            subset = [r for r in hp_rows if r["sweep"] == axis and r[key] == val]
            if not subset:
                continue
            mean_mae = float(np.mean([r["mae"] for r in subset]))
            mean_fps = float(np.mean([r["fps"] for r in subset]))
            scores.append((mean_mae, -mean_fps, val))  # prefer lower MAE, then higher FPS
        if scores:
            scores.sort()
            best[key] = scores[0][2]

    return best


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--video", action="append", default=None)
    p.add_argument("--max-frames", type=int, default=None)
    p.add_argument("--skip-hp", action="store_true")
    p.add_argument("--skip-conditions", action="store_true")
    a = p.parse_args()
    videos = a.video or ["data/highway_720p.mp4", "data/street.mp4"]

    OUT.mkdir(parents=True, exist_ok=True)
    all_rows: list[dict] = []

    if not a.skip_hp:
        print("=== Hyperparameter sweep ===")
        hp_rows = run_hp_sweep(videos, a.max_frames)
        all_rows.extend(hp_rows)
        best = select_best_hp(hp_rows)
        print(f"Selected hyperparameters: {best}")
        hp_charts(hp_rows, OUT)
        (OUT / "best_hyperparameters.json").write_text(json.dumps(best, indent=2))
    else:
        best_path = OUT / "best_hyperparameters.json"
        if best_path.exists():
            best = json.loads(best_path.read_text())
            print(f"Loaded hyperparameters: {best}")
        else:
            best = {"conf": DEFAULT_CONF, "iou": DEFAULT_IOU, "imgsz": DEFAULT_IMGSZ}
            print(f"Using default hyperparameters: {best}")
        # reload prior HP rows if present so charts/CSV stay complete
        prior = OUT / "results.json"
        if prior.exists():
            try:
                prev = json.loads(prior.read_text())
                all_rows.extend([r for r in prev if r.get("kind") == "hp"])
            except json.JSONDecodeError:
                pass

    if not a.skip_hp:
        pass  # already written above
    else:
        (OUT / "best_hyperparameters.json").write_text(json.dumps(best, indent=2))

    if not a.skip_conditions:
        print("=== Per-condition evaluation ===")
        cond_rows = run_condition_eval(videos, a.max_frames, best)
        all_rows.extend(cond_rows)
        condition_charts(cond_rows, OUT)

    # summary tables
    with (OUT / "results.csv").open("w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow([
            "kind", "sweep", "video", "system", "condition",
            "conf", "iou", "imgsz", "frames", "fps",
            "total_count", "ref", "mae", "unique_tracks", "per_class",
        ])
        for r in all_rows:
            wr.writerow([
                r.get("kind"), r.get("sweep"), r["video_name"], r.get("system"),
                r.get("condition"), r.get("conf"), r.get("iou"), r.get("imgsz"),
                r.get("frames"), r.get("fps"), r.get("total_count"),
                r.get("ref"), r.get("mae"), r.get("unique_tracks"),
                json.dumps(r.get("per_class")),
            ])

    (OUT / "results.json").write_text(json.dumps(all_rows, indent=2, default=str))

    # printable summary
    summary = {
        "best_hyperparameters": best,
        "reference_counts": REFERENCE,
        "day_full_vs_classical": {},
        "condition_mae_full_vs_raw": {},
    }
    for r in all_rows:
        if r.get("kind") == "condition" and r.get("condition") == "day":
            summary["day_full_vs_classical"].setdefault(r["video_name"], {})[r["system"]] = {
                "count": r["total_count"], "mae": r["mae"], "fps": r["fps"],
                "tracks": r.get("unique_tracks"),
            }
        if r.get("kind") == "condition" and r.get("system") in ("full", "raw"):
            summary["condition_mae_full_vs_raw"].setdefault(
                r["video_name"], {}
            ).setdefault(r["condition"], {})[r["system"]] = r["mae"]

    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    print(f"\nAll final results written to {OUT}/")


if __name__ == "__main__":
    main()
