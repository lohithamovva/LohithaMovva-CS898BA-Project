# LohithaMovva-CS898BA-Project

**Real-Time Vehicle Detection and Counting from Traffic Footage**

A computer vision system that detects, classifies, and counts vehicles in traffic
surveillance video. Built for CS 898BA (Computer Vision).

## Overview
The system pairs a deep-learning detector (**YOLOv8**) with a multi-object tracker
(**ByteTrack**) and a domain-engineering image-processing pipeline (bilateral
denoising, CLAHE, HSV shadow softening, roadway ROI masking, motion masking, IPM
bird's-eye warp) to produce per-class vehicle counts and directional traffic flow
from roadside camera footage. A classical MOG2 background-subtraction baseline is
implemented for quantitative comparison. Milestone 3 adds inference hyperparameter
optimization and per-condition (day / night / rain / fog / shadow) evaluation.

## Project Status
- [x] Milestone 1 — Project Pitch / Proposal (see [`PROPOSAL.md`](PROPOSAL.md))
- [x] Milestone 2 — Midterm Progress Report (see [`MIDTERM.md`](MIDTERM.md))
- [x] Milestone 3 — Final Presentation (see [`FINAL.md`](FINAL.md))

## Final Results (summary)

Selected hyperparameters: **conf=0.40**, **iou=0.70**, **imgsz=640**.

| Video | System | Count (ref) | MAE | FPS (CPU) |
|-------|--------|-------------|----:|----------:|
| highway | YOLOv8 + ByteTrack (full) | **10 / 10** | **0** | 25.5 |
| highway | MOG2 classical | 13 / 10 | 3 | 115 |
| street | YOLOv8 + ByteTrack (full) | **8 / 9** | **1** | 48.3 |
| street | MOG2 classical | 24 / 9 | 15 | 204 |

Under synthetic night/rain/fog/harsh-shadow stress, the deep pipeline keeps
**MAE ≤ 1** on both clips; rain on the highway is a clear win for preprocessing
(full MAE=0 vs raw MAE=1). Full discussion, HPO tables, and charts in
[`FINAL.md`](FINAL.md) and `output/final/`.

## Midterm Results (summary)

| Video | System | Count (vs. ref) | Per-class | FPS (CPU) |
|-------|--------|-----------------|-----------|----------:|
| highway | YOLOv8 + ByteTrack (full pipeline) | **10 / 10** | 8 car, 2 truck | 26.4 |
| highway | MOG2 classical baseline | 13 / 10 | n/a | 93.5 |
| street | YOLOv8 + ByteTrack (full pipeline) | **8 / ~9** | 6 car, 2 truck | 47.2 |
| street | MOG2 classical baseline | 24 / ~9 | n/a | 204.5 |

## Repository Contents
| Path | Description |
|------|-------------|
| `PROPOSAL.md` | Milestone 1 — full project proposal |
| `MIDTERM.md` | Milestone 2 — progress report |
| `FINAL.md` | Milestone 3 — final architecture, HPO, condition eval, metrics |
| `src/processing.py` | Toggleable image-processing pipeline |
| `src/count_vehicles.py` | YOLOv8 + ByteTrack + line counter (`--conf` / `--iou` / `--imgsz`) |
| `src/classical_baseline.py` | MOG2 + contour blobs + centroid tracker |
| `src/conditions.py` | Synthetic night / rain / fog / harsh-shadow transforms |
| `src/run_experiments.py` | Midterm baselines + ablations |
| `src/run_final_experiments.py` | Final HPO + per-condition evaluation |
| `output/midterm/` | Midterm metrics, charts, sample frames |
| `output/final/` | Final HPO/condition results, charts, demos |
| `PITCH_DECK.pptx` | Milestone 1 slide deck |
| `MIDTERM_DECK.pptx` / `build_midterm_deck.py` | Milestone 2 deck |
| `FINAL_DECK.pptx` / `build_final_deck.py` | Milestone 3 deck |
| `SLIDES.md` / `MIDTERM_SLIDES.md` / `FINAL_SLIDES.md` | Speaking scripts |
| `AI_USAGE.md` | Log of AI tool usage |
| `hello_world.py` | Initial commit Hello World program |

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Execution

```bash
# Midterm experiment suite (baselines + ablations):
python src/run_experiments.py

# Final suite (hyperparameter sweep + per-condition evaluation):
python src/run_final_experiments.py

# Single counting run with selected Final HP:
python src/count_vehicles.py data/highway_720p.mp4 --conf 0.4 --iou 0.7 --imgsz 640 --out output/run1

# Classical baseline:
python src/classical_baseline.py data/street.mp4 --out output/classical

# Rebuild decks:
python build_midterm_deck.py
python build_final_deck.py
```

Outputs per run: `metrics.json`, `annotated.mp4` (where enabled), `sample_frame.png`.

## Dataset
Primary benchmark target: **UA-DETRAC** (official server remained offline; Final
uses reproducible synthetic night/rain/fog/shadow degradations on the committed
development clips — see `FINAL.md` §3 and `src/conditions.py`). Development
footage: `data/highway_720p.mp4`, `data/street.mp4`.

## Discussion
- Midterm: [`MIDTERM.md`](MIDTERM.md) — lit review, pipeline, daytime ablations, roadblocks  
- Final: [`FINAL.md`](FINAL.md) — HPO, per-condition MAE, image-analysis evaluation, demo

## Author
Lohitha Movva — CS 898BA, Wichita State University
