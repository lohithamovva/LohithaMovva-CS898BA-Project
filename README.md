# LohithaMovva-CS898BA-Project

**Real-Time Vehicle Detection and Counting from Traffic Footage**

A computer vision system that detects, classifies, and counts vehicles in traffic
surveillance video. Built for CS 898BA (Computer Vision).

## Overview
The system pairs a deep-learning detector (**YOLOv8**) with a multi-object tracker
(**ByteTrack**) and a domain-engineering image-processing pipeline (CLAHE, perspective
correction, ROI masking, shadow suppression) to produce per-class vehicle counts and
traffic-flow rates from roadside camera footage.

## Project Status
- [x] Milestone 1 — Project Pitch / Proposal (see [`PROPOSAL.md`](PROPOSAL.md))
- [ ] Milestone 2 — Midterm Progress Report
- [ ] Milestone 3 — Final Presentation

## Repository Contents
| File | Description |
|------|-------------|
| `PROPOSAL.md` | Full project proposal (problem, dataset, methods, lit review, alternatives, image processing) |
| `PITCH_DECK.pptx` | Designed pitch slide deck (10 slides) for the presentation video |
| `SLIDES.md` | Slide-by-slide outline / speaking script for the pitch video |
| `build_deck.py` | Script that generates `PITCH_DECK.pptx` (python-pptx) |
| `hello_world.py` | Initial commit Hello World program |
| `AI_USAGE.md` | Log of AI tool usage |

## Getting Started
```bash
python hello_world.py
```

## Dataset
Primary: **UA-DETRAC** traffic surveillance benchmark. Backups: BDD100K, AI City
Challenge, GRAM-RTM.

## Author
Lohitha Movva — CS 898BA, Wichita State University
