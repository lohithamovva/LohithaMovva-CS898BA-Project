# AI Usage Log

This file tracks all use of AI tools in this project, as required by CS 898BA.

| Date | AI Tool | What it was used for | How the output was used / verified |
|------|---------|----------------------|------------------------------------|
| 2026-06-21 | Claude Code | Drafting the project pitch/proposal structure, literature-review outline, and repo scaffolding | Reviewed, edited, and fact-checked all content; references verified against original papers before submission |
| 2026-06-21 | Claude Code | Verifying that all cited references are real and pulling official DOIs / arXiv links for §10 | Each citation confirmed via web search against the original publisher (Springer/IEEE/Elsevier) and arXiv; DOIs/links added to the proposal |
| 2026-06-21 | Claude Code | Generating the pitch slide deck (`PITCH_DECK.pptx`) from the SLIDES.md outline via a python-pptx script | Reviewed the rendered design and content; all technical claims match the proposal |
| 2026-07-12 | Claude Code | Prompt: "focus on section 2 [Midterm Progress Report of the course requirements]. i think 1 is already done as shared in folder" — implementing the midterm milestone: image-processing pipeline (`src/processing.py`), YOLOv8+ByteTrack counter (`src/count_vehicles.py`), MOG2 classical baseline (`src/classical_baseline.py`), experiment/ablation driver (`src/run_experiments.py`) | All code reviewed and run end-to-end locally; results in `output/midterm/` were generated on my machine and inspected (annotated videos + metrics). Two early sample videos turned out to contain no vehicles — caught by inspecting frames, replaced with verified clips |
| 2026-07-12 | Claude Code | Writing `MIDTERM.md` (condensed lit review, results tables, roadblocks) and generating `MIDTERM_DECK.pptx` via `build_midterm_deck.py`; updating README | Numbers in the report cross-checked against `output/midterm/results.csv`; reference counts verified by watching the annotated output videos; ablation claims deliberately kept honest (±1 count on daytime clips) |
| 2026-07-27 | Cursor (Claude) | Prompt: finish Milestone 3 (Final) per course requirements — architecture, HPO, image-analysis evaluation, metrics vs baseline, demo materials | Implemented `src/conditions.py`, `src/run_final_experiments.py`, extended `count_vehicles.py` with conf/iou/imgsz; ran full HPO + condition suite; wrote `FINAL.md`, `FINAL_SLIDES.md`, `build_final_deck.py`; updated README. Metrics verified against `output/final/results.json` |

## Guidelines I follow
- AI is used as a drafting and brainstorming aid, not a replacement for my own understanding.
- All AI-generated text and code is read, understood, edited, and tested by me.
- Citations and technical claims are independently verified.
- This log is updated whenever an AI tool is used.
