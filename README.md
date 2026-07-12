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
implemented for quantitative comparison.

## Project Status
- [x] Milestone 1 — Project Pitch / Proposal (see [`PROPOSAL.md`](PROPOSAL.md))
- [x] Milestone 2 — Midterm Progress Report (see [`MIDTERM.md`](MIDTERM.md))
- [ ] Milestone 3 — Final Presentation

## Midterm Results (summary)

Both systems run end-to-end on two verified surveillance clips (an easy bidirectional
highway and a hard residential street). Reference counts estimated from the annotated
output videos:

| Video | System | Count (vs. ref) | Per-class | FPS (CPU) |
|-------|--------|-----------------|-----------|----------:|
| highway | YOLOv8 + ByteTrack (full pipeline) | **10 / 10** | 8 car, 2 truck | 26.4 |
| highway | MOG2 classical baseline | 13 / 10 | n/a | 93.5 |
| street | YOLOv8 + ByteTrack (full pipeline) | **8 / ~9** | 6 car, 2 truck | 47.2 |
| street | MOG2 classical baseline | 24 / ~9 | n/a | 204.5 |

The classical baseline overcounts by 30–170%, cannot classify vehicle types, and
fragments tracks (209 IDs for ~20 real vehicles) — the failure modes predicted in the
proposal, now demonstrated with data. Full ablation grid, plots, and discussion in
[`MIDTERM.md`](MIDTERM.md) and `output/midterm/`.

## Repository Contents
| Path | Description |
|------|-------------|
| `PROPOSAL.md` | Milestone 1 — full project proposal |
| `MIDTERM.md` | Milestone 2 — progress report (lit review, pipeline, results, roadblocks) |
| `src/processing.py` | Toggleable image-processing pipeline (denoise, CLAHE, shadow, ROI, motion, IPM) |
| `src/count_vehicles.py` | YOLOv8 + ByteTrack + line-crossing counter (CLI with ablation flags) |
| `src/classical_baseline.py` | MOG2 + contour blobs + centroid tracker baseline |
| `src/run_experiments.py` | Runs both systems + all ablations; writes CSV/JSON/plots |
| `output/midterm/` | Results: metrics, comparison charts, pipeline figure, sample frames |
| `PITCH_DECK.pptx` / `build_deck.py` | Milestone 1 slide deck + generator |
| `MIDTERM_DECK.pptx` / `build_midterm_deck.py` | Milestone 2 slide deck + generator |
| `SLIDES.md` / `MIDTERM_SLIDES.md` | Slide outlines / speaking scripts |
| `AI_USAGE.md` | Log of AI tool usage |
| `hello_world.py` | Initial commit Hello World program |

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Execution

```bash
# place two clips at data/highway_720p.mp4 and data/street.mp4 (any roadside
# surveillance footage works), then run the full experiment suite:
python src/run_experiments.py

# or a single counting run with ablation flags:
python src/count_vehicles.py data/highway_720p.mp4 --out output/run1
python src/count_vehicles.py data/highway_720p.mp4 --no-clahe --no-roi --out output/ablate

# classical baseline:
python src/classical_baseline.py data/street.mp4 --out output/classical

# rebuild the midterm deck from results:
python build_midterm_deck.py
```

Outputs per run: `metrics.json` (counts, per-class, direction, FPS),
`annotated.mp4` (boxes, track IDs, counting line, HUD), `sample_frame.png`.

## Dataset
Primary benchmark: **UA-DETRAC** (fine-tuning + day/night/rain evaluation in the
final phase; official server currently offline — using mirrors). Development
footage: two public surveillance-style clips (see `MIDTERM.md` §2.1).

## Discussion
See `MIDTERM.md` for the condensed literature review, honest ablation findings
(processing stages target night/rain conditions absent from daytime dev clips), and
the roadblocks/pivots table.

## Author
Lohitha Movva — CS 898BA, Wichita State University
