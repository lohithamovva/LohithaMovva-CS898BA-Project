# CS 898BA — Project Pitch (Proposal)

**Project Title:** Real-Time Vehicle Detection and Counting from Traffic Footage
**Student:** Lohitha
**Course:** CS 898BA — Computer Vision
**Instructor:** Cody Farlow (cody.farlow@wichita.edu)
**Milestone:** 1 of 3 — Project Pitch (Proposal)

---

## 1. Problem Statement (What problem am I solving?)

Urban road networks are increasingly congested, yet most traffic monitoring is still
done with fixed inductive-loop sensors or manual human counting from camera feeds.
These methods are expensive to install, hard to scale, and provide only coarse
aggregate numbers.

**Goal:** Build a computer vision system that automatically **detects, classifies, and
counts vehicles** in roadside / intersection traffic footage. The system reports
per-class vehicle counts (car, bus, truck, motorcycle) and directional traffic flow
(e.g., vehicles crossing a counting line per minute).

**Why it matters (real-world impact):**
- Enables low-cost, camera-only traffic-flow analytics for smart-city planning.
- Provides data for adaptive traffic-signal timing and congestion detection.
- Generalizes to incident detection, lane-occupancy estimation, and emissions modeling.

This is a genuine real-world problem with measurable outputs (counts, flow rate),
which makes the project easy to evaluate quantitatively.

---

## 2. Dataset (What data will I use?)

**Primary dataset — UA-DETRAC**
- ~10 hours of traffic surveillance video (~140,000 frames) recorded at 24 different
  locations in China.
- ~8,250 manually annotated vehicles with **1.2M+ labeled bounding boxes**.
- Class labels: car, bus, van, others; plus attributes for **weather**
  (sunny, cloudy, rainy, night) and **occlusion / truncation** levels.
- Why it fits: large, real surveillance viewpoints, and the weather/occlusion
  attributes let me explicitly test the domain-engineering image-processing pipeline.

**Secondary / backup datasets**
- **BDD100K** — 100k driving images with 2D bounding boxes (dash-cam viewpoint).
- **AI City Challenge** datasets — multi-camera vehicle tracking & counting.
- **GRAM-RTM** — small, fully annotated road-traffic monitoring set for quick tests.

**Data split:** standard 70% train / 15% validation / 15% test, stratified across the
weather attributes so the model is evaluated on day, night, and rain conditions.

---

## 3. Proposed Methods / Models (What will I build?)

A two-component pipeline that pairs a deep-learning **detector** with a lightweight
**multi-object tracker** for counting:

1. **Detection — YOLOv8 (one-stage, anchor-free CNN detector).**
   Produces class + bounding box per frame. Chosen for the best
   accuracy/speed trade-off for near-real-time video.

2. **Tracking & Counting — ByteTrack.**
   Associates detections across consecutive frames into persistent track IDs, then a
   **virtual counting line / region** increments per-class counts when a track crosses
   it. This converts per-frame detections into reliable, non-double-counted totals.

3. **Domain-engineering image-processing stage (see §6)** sits *before* the detector to
   make the input robust to lighting, weather, and camera perspective.

**Deep-learning hyperparameter optimization** (required by the course) will tune:
input image size, learning rate & schedule, optimizer (SGD vs. AdamW), batch size,
confidence & NMS-IoU thresholds, and augmentation strength — using validation mAP and
counting accuracy as the objective.

---

## 4. Short Literature Review (Existing solutions)

**Object detection foundations**
- **Faster R-CNN** (Ren et al., 2015) — two-stage region-proposal detector; high
  accuracy but slower, harder to run in real time.
- **SSD** (Liu et al., 2016) — single-shot multibox detector; faster, weaker on small
  objects (distant vehicles).
- **YOLO family** (Redmon 2016 → Jocher YOLOv8, 2023) — single-stage, real-time,
  strong modern accuracy; widely used in traffic applications.
- **DETR / Deformable DETR** (Carion et al., 2020) — transformer detectors that remove
  hand-designed NMS/anchors; powerful but data- and compute-hungry.

**Multi-object tracking for counting**
- **SORT** (Bewley et al., 2016) — Kalman filter + Hungarian matching; fast but loses
  IDs under occlusion.
- **DeepSORT** (Wojke et al., 2017) — adds an appearance re-ID embedding for robustness.
- **ByteTrack** (Zhang et al., 2022) — associates even low-confidence boxes;
  state-of-the-art MOT accuracy with low overhead.

**Traffic-specific work** has repeatedly shown that detector + tracker + line-crossing
counting is the dominant paradigm (e.g., AI City Challenge counting tasks), and that
*pre-processing for illumination/perspective* materially improves night and rain
performance — motivating the design below.

---

## 5. Alternative Approaches Considered (at least two) & Justification

| # | Approach | Pros | Cons | Verdict |
|---|----------|------|------|---------|
| A | **Classical background subtraction + blob tracking** (MOG2 + contour analysis) | No training, very fast, tiny compute | Fails at night/shadows, can't classify vehicle type, merges overlapping vehicles | Rejected — not robust, no class labels |
| B | **Two-stage Faster R-CNN + DeepSORT** | Very high detection accuracy | Too slow for real-time video, heavier to train/tune | Rejected as primary — kept as an accuracy baseline |
| C | **DETR (transformer) + ByteTrack** | No anchors/NMS, elegant | Needs large data + long training; slow convergence | Rejected — impractical for a one-semester project |
| ✅ | **YOLOv8 + ByteTrack (chosen)** | Real-time, strong accuracy, easy to tune, great tooling/community | Slightly below two-stage peak accuracy | **Selected** |

**Why the chosen approach is best:** YOLOv8 + ByteTrack delivers the best balance of
**accuracy, real-time speed, and engineering feasibility** for a semester project. It
classifies vehicle types (unlike A), runs in real time (unlike B), and trains reliably
on a single GPU within the timeline (unlike C). I will still implement **Approach B as a
quantitative baseline** to justify the decision with evidence in the midterm report.

---

## 6. Image Processing Beyond Simple Augmentation (Domain Engineering)

The course requires processing that goes beyond flips/crops/color-jitter augmentation.
My pipeline includes deliberate **domain-engineering** steps tailored to traffic video:

1. **Illumination normalization (CLAHE):** Contrast-Limited Adaptive Histogram
   Equalization on the luminance channel to recover detail in night / shadowed frames.
2. **Perspective correction (homography / IPM):** map the road plane to a bird's-eye
   view so vehicle size is consistent regardless of distance from the camera — improves
   small/distant detection and makes the counting line geometry reliable.
3. **Region-of-Interest masking:** restrict processing to the roadway polygon to remove
   irrelevant background (sky, sidewalks) and reduce false positives.
4. **Motion-based ROI via frame differencing / optical flow:** highlight moving regions
   to help separate stopped background from active traffic.
5. **Glare & rain artifact reduction:** denoising (Non-Local Means / bilateral filter)
   and reflection suppression for rainy-night frames.
6. **Shadow detection & suppression** in HSV space so vehicle shadows are not detected
   or counted as separate objects.

These steps are evaluated for their measured effect (ablation: with vs. without each
stage) so engineering decisions are justified with data, as the rubric requires.

---

## 7. Evaluation Plan

- **Detection quality:** mAP@0.5 and mAP@0.5:0.95, precision/recall per class.
- **Counting quality:** counting accuracy / MAE vs. ground-truth counts; tracking
  metrics MOTA & IDF1.
- **Robustness:** report metrics separately for day / night / rain subsets.
- **Efficiency:** frames per second (FPS) to confirm near-real-time operation.
- **Ablations:** quantify the contribution of each image-processing stage in §6.

---

## 8. Tentative Timeline

| Phase | Work | Target |
|-------|------|--------|
| Now | Proposal + repo setup (this milestone) | Milestone 1 |
| Weeks 1–2 | Data download, ROI/CLAHE/perspective pipeline, baseline YOLOv8 | |
| Weeks 3–5 | Integrate ByteTrack + line counting; Faster R-CNN baseline | |
| Midterm | Initial results, ablations, problems encountered | Milestone 2 |
| Weeks 6–9 | Hyperparameter optimization, night/rain robustness | |
| End | Final metrics, demo video, slide deck | Milestone 3 |

---

## 9. Deliverables for This Milestone

- [x] Problem, dataset, methods, literature review, alternatives, justification, and
      image-processing plan (this document).
- [x] Git repository named `Lohitha<Lastname>-CS898BA-Project`.
- [x] Initial commit with a "Hello World" Python program.
- [x] AI-usage tracking file (`AI_USAGE.md`).
- [ ] Pitch presentation video (YouTube) + slide deck (outline in `SLIDES.md`).

---

## 10. References

1. Ren, He, Girshick, Sun. *Faster R-CNN.* NeurIPS 2015.
2. Liu et al. *SSD: Single Shot MultiBox Detector.* ECCV 2016.
3. Redmon et al. *You Only Look Once.* CVPR 2016.
4. Jocher et al. *Ultralytics YOLOv8.* 2023.
5. Carion et al. *End-to-End Object Detection with Transformers (DETR).* ECCV 2020.
6. Bewley et al. *Simple Online and Realtime Tracking (SORT).* ICIP 2016.
7. Wojke et al. *Simple Online and Realtime Tracking with a Deep Association Metric
   (DeepSORT).* ICIP 2017.
8. Zhang et al. *ByteTrack: Multi-Object Tracking by Associating Every Detection Box.*
   ECCV 2022.
9. Wen et al. *UA-DETRAC: A New Benchmark and Protocol for Multi-Object Detection and
   Tracking.* CVIU 2020.
