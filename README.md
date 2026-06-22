# Lohitha-CS898BA-Project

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
| `SLIDES.md` | Outline for the pitch presentation video |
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
Lohitha — CS 898BA, Wichita State University
