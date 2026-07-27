# CS 898BA — Final Report

**Project Title:** Real-Time Vehicle Detection and Counting from Traffic Footage  
**Student:** Lohitha Movva  
**Course:** CS 898BA — Computer Vision  
**Milestone:** 3 of 3 — Final Presentation

---

## 1. Final Architecture & Design

The completed system is the architecture proposed at Milestone 1 and validated at
Milestone 2, now closed under hyperparameter optimization and per-condition stress
testing:

```
frame → bilateral denoise → CLAHE (LAB) → HSV shadow soften → roadway ROI
     → YOLOv8-n detector → ByteTrack IDs → virtual line-crossing counter
                                         ↘ per-class + direction + FPS HUD
```

| Component | Role |
|-----------|------|
| **Image-processing pipeline** (`src/processing.py`) | Domain engineering beyond augmentation; every stage toggleable for ablation |
| **YOLOv8-n + ByteTrack** (`src/count_vehicles.py`) | Detector + tracker; count-once via persistent IDs |
| **Line counter** | Counts a track when its centroid crosses a horizontal line; records up/down |
| **IPM bird's-eye warp** | Counting-line geometry in road-plane coords (not fed to the detector) |
| **Classical baseline** (`src/classical_baseline.py`) | MOG2 + blobs + centroid tracker (Alternative A) for quantitative comparison |

No core architecture change vs. the proposal. One midterm design note stands:
full-frame IPM as detector input hurt distant vehicles, so IPM remains geometry-only.

---

## 2. Hyperparameter Optimization

### 2.1 Search space & objective

One-factor-at-a-time sweeps on both verified clips (`highway_720p`, `street`):

| Axis | Values tested | Held fixed |
|------|---------------|------------|
| Confidence | 0.15, 0.25, 0.30, 0.40, **0.50** | iou=0.7, imgsz=640 |
| NMS IoU | 0.40, 0.50, **0.70** | conf=0.3, imgsz=640 |
| Inference imgsz | 416, **640**, 800 | conf=0.3, iou=0.7 |

**Objective:** minimize mean counting MAE vs. midterm reference counts
(highway = 10, street = 9); break ties with higher CPU FPS.

Driver: `src/run_final_experiments.py` → `output/final/`.

### 2.2 Results & selected configuration

| Setting | Mean MAE (both clips) | Mean FPS | Notes |
|---------|----------------------:|---------:|-------|
| conf = 0.15–0.40 | **0.50** | 37.7–38.3 | Highway perfect; street off by 1 |
| conf = 0.50 | 1.00 | 38.1 | Highway drops to 9 (misses a vehicle) |
| iou = 0.4 / 0.5 / 0.7 | 0.50 | ~38 | Insensitive on these clips |
| imgsz = 416 | 1.00 | **52.2** | Faster but highway undercounts (9) |
| imgsz = 640 | **0.50** | 37.0 | Best accuracy / speed trade-off |
| imgsz = 800 | 0.50 | 29.1 | No MAE gain; slower |

**Selected hyperparameters:** `conf=0.40`, `iou=0.70`, `imgsz=640`

Among MAE-tied confidence values, **0.40** was chosen for slightly higher
throughput and fewer low-confidence false tracks. Raising confidence to 0.50
hurts recall. Shrinking imgsz to 416 buys FPS but costs a missed highway count —
unacceptable for a counting system.

![HP sweep](output/final/hp_sweep_highway.png)

### 2.3 Impact summary

- **Confidence** is the sensitive knob: too high → undercount; mid-range is flat.
- **NMS IoU** has negligible effect on line-crossing counts here (vehicles are
  well separated in the roadside view).
- **Image size** trades accuracy for speed; 640 is the knee of the curve.

Training-time HPO (LR, optimizer, batch) was deferred because UA-DETRAC labels
were still unavailable (see §5). Inference HPO is what the counting pipeline
actually exposes at deployment time.

---

## 3. Image Analysis Evaluation

### 3.1 Why synthetic conditions

Midterm ablations showed processing stages change daytime counts by at most ±1 —
expected, because CLAHE / denoise / shadow softening target **night, rain, and
harsh shadow**. The official UA-DETRAC server remained offline through Final, so
the planned day/night/rain protocol was preserved by applying **reproducible
degradations** (`src/conditions.py`) to the same committed clips:

| Condition | Transform |
|-----------|-----------|
| day | identity |
| night | darken ×0.35 + cool cast + sensor noise |
| rain | mild blur + vertical streaks + speckle |
| fog | gray veil blend + blur |
| harsh_shadow | darken lower roadway band |

### 3.2 Full pipeline vs raw vs classical (counting MAE)

Reference: highway = 10, street = 9. Lower MAE is better.

**Highway**

| Condition | Full (MAE) | Raw (MAE) | Classical (MAE) |
|-----------|----------:|----------:|----------------:|
| day | **0** (10) | 0 (10) | 3 (13) |
| night | **0** (10) | 0 (10) | 1 (11) |
| rain | **0** (10) | 1 (9) | 3 (13) |
| fog | **0** (10) | 0 (10) | 1 (11) |
| harsh_shadow | **0** (10) | 0 (10) | 3 (13) |

**Street (hard)**

| Condition | Full (MAE) | Raw (MAE) | Classical (MAE) |
|-----------|----------:|----------:|----------------:|
| day | **1** (8) | 1 (8) | 15 (24) |
| night | **1** (8) | 1 (8) | 4 (13) |
| rain | **1** (8) | 1 (8) | 3 (12) |
| fog | **1** (8) | 1 (8) | 7 (16) |
| harsh_shadow | **1** (8) | 1 (8) | 1 (10) |

![Condition MAE highway](output/final/condition_mae_highway_720p.png)
![Condition MAE street](output/final/condition_mae_street.png)

### 3.3 What the processing pipeline contributes

1. **Rain on highway:** full pipeline holds MAE = 0; raw undercounts (MAE = 1).
   Bilateral denoise + CLAHE preserve vehicle edges under streak/speckle noise.
2. **Track stability under night (street):** full pipeline uses **29** unique
   track IDs vs **37** for raw — fewer ID switches in the dark, which is exactly
   what ByteTrack + cleaner inputs are meant to buy.
3. **Classical baseline remains dominated** on clean day (MAE 3 / 15) and most
   stressed conditions. It still cannot classify vehicles and still fragments
   tracks (209 IDs on street day).
4. **Daytime parity full ≈ raw** reproduces the midterm finding: on already-clean
   footage the stages are nearly free of count benefit — their value shows under
   degradation, and their cost (~2× FPS) still leaves the system real-time on CPU
   (18–55 FPS across conditions).

---

## 4. Final Results vs Baseline

### 4.1 Headline metrics (selected HP, day)

| Video | System | Count (ref) | MAE | Per-class | Track IDs | FPS (CPU) |
|-------|--------|-------------|----:|-----------|----------:|----------:|
| highway | **YOLOv8+ByteTrack (full)** | **10 / 10** | **0** | 8 car, 2 truck | 19 | 25.5 |
| highway | Raw (no processing) | 10 / 10 | 0 | 8 car, 2 truck | 18 | 55.3 |
| highway | MOG2 classical | 13 / 10 | 3 | n/a | 41 | 115 |
| street | **YOLOv8+ByteTrack (full)** | **8 / 9** | **1** | car/truck | 34 | 48.3 |
| street | Raw | 8 / 9 | 1 | car/truck | 35 | 61.0 |
| street | MOG2 classical | 24 / 9 | 15 | n/a | 209 | 204 |

### 4.2 Cross-condition summary

- Deep pipeline: **MAE ≤ 1** on every condition × clip pair tested.
- Classical: MAE ranges from 1–15; chronically overcounts and fragments.
- Real-time confirmed under all degradations (lowest observed: **18.6 FPS** night
  highway with full pipeline — still above 15 FPS interactive threshold).

### 4.3 Comparison to midterm

| Item | Midterm | Final |
|------|---------|-------|
| Architecture | Built & running | Unchanged; HP locked |
| Day counts | 10/10 and 8/~9 | Same under selected HP |
| Ablations | ±1 on day | Confirmed; rain shows pipeline win |
| Per-condition eval | Deferred | Completed via synthetic protocol |
| HPO | Planned | conf / IoU / imgsz swept & selected |

---

## 5. Roadblocks Carried Into Final

| Issue | Resolution |
|-------|------------|
| **UA-DETRAC official server still offline** | Kept midterm pivot: synthetic night/rain/fog/shadow on verified clips; documented as temporary stand-in for DETRAC's day/night/rain splits |
| Fine-tuning YOLOv8-s/m | Blocked without labeled DETRAC train; COCO-pretrained `n` + inference HPO delivers the counting system the proposal promised |
| Classical under fog/night still overcounts | Expected; reinforces Alternative A rejection |

**If a DETRAC mirror becomes available post-course:** convert labels → YOLO format,
fine-tune s/m variants, re-run the same condition protocol on real night/rain
sequences, and report mAP + MOTA/IDF1 alongside counting MAE.

---

## 6. Demonstration

Annotated demos (boxes, track IDs, counting line, live HUD):

- `output/final/highway_720p_day_full/annotated.mp4` — clean day, selected HP
- `output/final/highway_720p_night_full/annotated.mp4` — synthetic night
- Midterm contrast: `output/midterm/street_classical/annotated.mp4` — classical failure mode

Sample frames: `output/final/*/sample_frame.png`.

---

## 7. Repository Guide (this milestone)

| Path | Description |
|------|-------------|
| `src/conditions.py` | Synthetic day/night/rain/fog/harsh-shadow transforms |
| `src/run_final_experiments.py` | HPO + per-condition evaluation driver |
| `src/count_vehicles.py` | Extended with `--conf`, `--iou`, `--imgsz`, optional frame transform |
| `output/final/` | metrics, charts, annotated demos, `best_hyperparameters.json` |
| `FINAL.md` | This report |
| `FINAL_SLIDES.md` / `build_final_deck.py` / `FINAL_DECK.pptx` | Final presentation materials |

Reproduce:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/run_final_experiments.py
python build_final_deck.py
```

---

## 8. Closing

The pitch chose YOLOv8 + ByteTrack + domain-engineered processing over classical
background subtraction. Midterm proved the counting system works and the classical
baseline fails the way the literature predicted. Final locked inference
hyperparameters, showed where the processing pipeline earns its keep under rain and
night-like stress, and delivered a real-time demo on CPU — completing the
semester project as scoped.
