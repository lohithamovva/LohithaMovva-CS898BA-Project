# Pitch Presentation — Slide Deck Outline

Use this as the script for your YouTube pitch video (~6–8 minutes). One slide per section.
Keep each slide to 3–5 bullets; speak to the details.

---

### Slide 1 — Title
- Real-Time Vehicle Detection and Counting from Traffic Footage
- Lohitha — CS 898BA — Project Pitch (Milestone 1)

### Slide 2 — The Problem
- Traffic monitoring still relies on costly loop sensors / manual counting
- Need: low-cost, camera-only vehicle detection + counting + flow rate
- Impact: smart-city planning, adaptive signals, congestion detection

### Slide 3 — Dataset
- Primary: UA-DETRAC — ~140k frames, 1.2M+ vehicle bounding boxes
- Weather/occlusion attributes (day, night, rain) for robustness testing
- Backups: BDD100K, AI City Challenge, GRAM-RTM
- Split: 70/15/15, stratified by weather

### Slide 4 — Proposed Approach
- Detector: YOLOv8 (real-time, anchor-free CNN)
- Tracker + counting: ByteTrack + virtual line crossing
- Domain image-processing pipeline feeds the detector
- Hyperparameter optimization: LR, image size, optimizer, NMS/conf thresholds

### Slide 5 — Literature Review
- Detectors: Faster R-CNN, SSD, YOLO family, DETR
- Trackers: SORT, DeepSORT, ByteTrack
- Detector + tracker + line counting is the proven traffic paradigm

### Slide 6 — Alternatives Considered
- A) Background subtraction + blobs — no classes, fails at night ❌
- B) Faster R-CNN + DeepSORT — accurate but too slow ❌ (kept as baseline)
- C) DETR + ByteTrack — data/compute hungry ❌
- ✅ Chosen: YOLOv8 + ByteTrack — best accuracy/speed/feasibility

### Slide 7 — Image Processing Beyond Augmentation
- CLAHE illumination normalization (night/shadows)
- Perspective correction (bird's-eye / IPM) for consistent vehicle size
- ROI masking to the roadway polygon
- Motion ROI (frame differencing / optical flow)
- Denoising + shadow suppression (HSV)

### Slide 8 — Why This Approach Wins
- Real-time speed (unlike two-stage) + vehicle classification (unlike classical)
- Trains on a single GPU within the semester
- Will benchmark vs. Faster R-CNN baseline to prove the choice with data

### Slide 9 — Evaluation Plan
- Detection: mAP@0.5, mAP@0.5:0.95, precision/recall
- Counting: counting accuracy / MAE, MOTA, IDF1
- Robustness: day vs. night vs. rain; Efficiency: FPS
- Ablations on each image-processing stage

### Slide 10 — Timeline & Deliverables
- Repo + proposal now → baseline → tracking/counting → tuning → final demo
- Deliverables: Git repo, pitch video, slide deck
- Thank you / contact

---

**Recording tips**
- Open with the problem (relatable: traffic jams), then the solution.
- Show a screenshot/diagram of the YOLOv8 → ByteTrack → counting-line pipeline.
- Emphasize the image-processing pipeline — the rubric explicitly weights it.
- End by stating clearly why YOLOv8 + ByteTrack is the chosen approach.
