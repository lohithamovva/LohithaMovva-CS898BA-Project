# CS 898BA — Midterm Progress Report

**Project Title:** Real-Time Vehicle Detection and Counting from Traffic Footage
**Student:** Lohitha Movva
**Course:** CS 898BA — Computer Vision
**Milestone:** 2 of 3 — Midterm Progress Report

---

## 1. Condensed Literature Review (updated)

The proposal surveyed detectors and trackers broadly; implementation work narrowed
the set of papers that actually shape this system to four:

| Paper | What it contributes to my implementation |
|-------|------------------------------------------|
| **YOLOv8** (Jocher et al., 2023) [4] | The detector. Anchor-free single-stage CNN; the `n` variant runs at 26–61 FPS *on CPU* in my experiments, confirming the real-time claim that justified choosing it over two-stage detectors. |
| **ByteTrack** (Zhang et al., ECCV 2022) [8] | The tracker. Its key idea — associating *low-confidence* boxes instead of discarding them — matters for traffic because distant/partially-occluded vehicles hover around the confidence threshold. Persistent IDs are what make count-once-per-vehicle possible. |
| **SORT** (Bewley et al., 2016) [6] | The conceptual basis of my classical baseline's tracker (motion-only association). Implementing a simplified version demonstrated exactly the ID-switch failure mode the ByteTrack paper describes: 209 track IDs for ~20 real vehicles on the street clip. |
| **UA-DETRAC** (Wen et al., CVIU 2020) [9] | The evaluation protocol I am adopting for the final phase: per-condition (day / night / rain) reporting rather than a single aggregate number. |

**Synthesis.** The traffic-counting literature converges on *detector + tracker +
virtual counting line* as the dominant paradigm (e.g., the AI City Challenge counting
track). My midterm results reproduce, in miniature, both findings that motivated this
design: (a) classical background subtraction cannot distinguish or reliably separate
vehicles, and (b) tracker quality — not detector quality — is what determines counting
accuracy, since counting errors come from ID switches rather than missed detections.

---

## 2. Data Pipeline & Image Processing (beyond augmentation)

### 2.1 Data

- **Working footage (this milestone):** two real surveillance-style clips committed to
  the pipeline via `data/` — a bidirectional highway (`highway_720p.mp4`, 538 frames,
  1280×720, 25 FPS, downscaled from 4K source) and a residential street camera
  (`street.mp4`, 905 frames, 640×352, 24 FPS) with parked cars, foliage occlusion, and
  a partially obstructed view. The street clip is deliberately *hard*.
- **UA-DETRAC status:** see Roadblocks (§4) — the official download server is offline;
  I am pivoting to mirrored copies for the training phase.

### 2.2 Image-processing pipeline (`src/processing.py`)

Every stage is individually toggleable so its contribution is measurable by ablation
— the design requirement from the pitch. Order of application:

1. **Bilateral denoise** — suppresses sensor noise and rain speckle while preserving
   vehicle edges (unlike Gaussian blur).
2. **CLAHE** on the L channel in LAB space — recovers detail in dark/shadowed frames
   without blowing out the sky, targeting night/dusk robustness.
3. **Shadow softening** — HSV-space detection of low-value, low-saturation regions
   (dark but not colorful = cast shadow), then a blurred brightness lift so shadows
   don't present as vehicle-like dark blobs.
4. **ROI masking** — a roadway polygon zeroes out sky/buildings/sidewalks, removing
   whole categories of false positives before the detector ever sees them.
5. **Motion mask** (frame differencing + dilation) — consumed by the classical
   baseline; available as an attention prior for the deep pipeline.
6. **IPM (Inverse Perspective Mapping)** — a homography warping the road plane to a
   bird's-eye view. Not fed to the detector; used so counting-line geometry lives in
   road-plane coordinates where "distance travelled" is consistent with real distance.

![Pipeline stages](output/midterm/pipeline_stages_highway_720p.png)

### 2.3 Counting logic (`src/count_vehicles.py`)

A vehicle is counted exactly once: when the centroid of its persistent ByteTrack ID
crosses a virtual line, with direction (up/down) recorded. This is the standard
line-crossing protocol and is inherently robust to (a) parked vehicles — detected,
tracked, never counted — and (b) detector flicker, since a momentary dropout does not
create a second count as long as the track ID survives.

---

## 3. Baseline Implementation & Preliminary Results

Two complete systems were implemented and run end-to-end:

- **Primary:** YOLOv8-n (COCO-pretrained, no fine-tuning yet) + ByteTrack + line
  counting, behind the processing pipeline (`src/count_vehicles.py`).
- **Classical baseline (Alternative A from the proposal):** MOG2 background
  subtraction → morphology → contour blobs → greedy centroid tracker → the same line
  counting (`src/classical_baseline.py`).

### 3.1 Results (`src/run_experiments.py`, full runs on both clips, CPU-only M-series Mac)

Reference counts, estimated by visually reviewing the annotated output videos:
**10** vehicles cross the line in the highway clip; **~9** in the street clip.
(Formal ground-truth annotation arrives with UA-DETRAC in the final phase.)

| Video | System | Pipeline | Count | Per-class | Track IDs | FPS (CPU) |
|-------|--------|----------|------:|-----------|----------:|----------:|
| highway | **YOLOv8+ByteTrack** | full | **10** | 8 car, 2 truck | 23 | 26.4 |
| highway | YOLOv8+ByteTrack | raw (no processing) | 10 | 8 car, 2 truck | 26 | 56.6 |
| highway | MOG2 classical | — | 13 | n/a | 41 | 93.5 |
| street | **YOLOv8+ByteTrack** | full | **8** | 6 car, 2 truck | 56 | 47.2 |
| street | YOLOv8+ByteTrack | raw | 9 | 7 car, 2 truck | 52 | 61.3 |
| street | MOG2 classical | — | **24** | n/a | **209** | 204.5 |

Full ablation grid (each stage disabled one at a time) in
`output/midterm/results.csv`; annotated videos and sample frames under
`output/midterm/*/`.

![Highway comparison](output/midterm/comparison_highway_720p.png)
![Street comparison](output/midterm/comparison_street.png)

### 3.2 What the numbers say

1. **The chosen design is validated with data.** The deep pipeline counts 10/10 on
   the highway and 8–9/~9 on the hard street clip, with per-class labels and
   direction. The classical baseline overcounts by 30% (highway) and ~170% (street),
   cannot classify, and its 209 track IDs for ~20 real street vehicles is exactly the
   fragmentation failure the proposal predicted. This is the quantitative
   justification the pitch promised.
2. **Real-time is confirmed on CPU alone** (26–61 FPS); GPU inference for the
   fine-tuning phase has ample headroom.
3. **Ablations are honest: on clean daytime clips the processing stages change counts
   by at most ±1.** This is expected — CLAHE, shadow softening, and denoising target
   night, rain, and harsh-shadow conditions that these two clips don't contain. The
   pipeline's value must be demonstrated on UA-DETRAC's night/rain subsets, which is
   the priority for the final phase. The stages cost ~2× throughput (56→26 FPS),
   still real-time.

---

## 4. Roadblocks & Pivots

| Roadblock | Impact | Pivot / resolution |
|-----------|--------|--------------------|
| **UA-DETRAC official server is offline** (detrac-db.rit.albany.edu has been unreachable; a known, community-documented outage) | Cannot train/evaluate on the primary benchmark yet | Located mirrored copies (Kaggle / academic torrents); final phase will use the mirror. Meanwhile, all pipeline code was validated end-to-end on committed sample footage so no time was lost. |
| **First two candidate sample videos contained no vehicles** (an "empty parking lot" clip) and one URL served an HTML error page instead of MP4 | Initial smoke test counted 0 vehicles — looked like a code bug | Added a verification step (decode check + detection spot-check on sampled frames) before adopting any footage; swapped to two verified clips, one easy and one hard. |
| **Zero counts despite working detector** on early runs | Counting logic appeared broken | Root cause: counting line at 55% of frame height sat in a region vehicles never crossed in the first clip. Made the line position a CLI parameter (`--line`) and validated placement against the annotated video. |
| **Ablations show little effect on daytime clips** | Can't yet prove the processing pipeline's value quantitatively | Not a design failure but a data limitation: the stages target night/rain. Final phase will report per-condition metrics on UA-DETRAC (day/night/rain), matching the evaluation protocol from the benchmark paper. |
| **Classical baseline detects shadows as vehicles** | Inflated its counts further | Enabled MOG2's shadow labeling (value 127) and thresholded it out — an image-analysis fix, and a nice demonstration of *why* the HSV shadow stage exists in the deep pipeline. |

**Design changes vs. proposal:** none to the core architecture (YOLOv8 + ByteTrack +
line counting stands). One addition: the IPM bird's-eye warp is used for counting-line
geometry only, not as detector input — warping the full frame degraded detections of
distant vehicles at the warp boundary.

---

## 5. Plan to Final (unchanged trajectory)

1. Acquire UA-DETRAC via mirror; convert annotations to YOLO format.
2. Fine-tune YOLOv8 (s/m variants) on UA-DETRAC train split.
3. Hyperparameter optimization: LR & schedule, image size, optimizer (SGD vs AdamW),
   batch size, confidence & NMS-IoU thresholds — objective = validation mAP + counting MAE.
4. Per-condition evaluation (day/night/rain) + full ablation of every processing stage.
5. Final metrics (mAP, counting MAE, MOTA/IDF1, FPS), demo video, final deck.

---

## 6. Repository Guide (this milestone's code)

| Path | Description |
|------|-------------|
| `src/processing.py` | Toggleable image-processing pipeline (denoise, CLAHE, shadow, ROI, motion, IPM) |
| `src/count_vehicles.py` | YOLOv8 + ByteTrack + line-crossing counter (CLI, ablation flags) |
| `src/classical_baseline.py` | MOG2 + blobs + centroid tracker baseline |
| `src/run_experiments.py` | Runs baselines + all ablations, writes CSV/JSON/plots |
| `output/midterm/` | Results: metrics, comparison charts, pipeline figure, annotated videos |
| `MIDTERM_SLIDES.md` | Slide-by-slide outline / script for the midterm video |
| `build_midterm_deck.py` | Generates `MIDTERM_DECK.pptx` |

Reproduce everything:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/run_experiments.py
```

*(References [4], [6], [8], [9] as numbered in `PROPOSAL.md` §10.)*
