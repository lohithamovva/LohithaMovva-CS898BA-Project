"""Generate the final deck (FINAL_DECK.pptx) for CS 898BA Milestone 3.

Dark 16:9 theme matching prior decks. Embeds figures from output/final/.
Run AFTER src/run_final_experiments.py:  python3 build_final_deck.py
"""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BG = RGBColor(0x0B, 0x12, 0x20)
PANEL = RGBColor(0x14, 0x1E, 0x33)
PANEL2 = RGBColor(0x1B, 0x29, 0x44)
ACCENT = RGBColor(0x22, 0xD3, 0xEE)
ACCENT2 = RGBColor(0xF5, 0x9E, 0x0B)
GREEN = RGBColor(0x34, 0xD3, 0x99)
RED = RGBColor(0xF8, 0x71, 0x71)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEXT = RGBColor(0xE8, 0xED, 0xF6)
MUTED = RGBColor(0x93, 0xA3, 0xBD)
FONT = "Helvetica Neue"

EMU_W, EMU_H = Inches(13.333), Inches(7.5)
N_SLIDES = 8
OUT = Path("output/final")

prs = Presentation()
prs.slide_width, prs.slide_height = EMU_W, EMU_H
BLANK = prs.slide_layouts[6]


def slide():
    s = prs.slides.add_slide(BLANK)
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, EMU_W, EMU_H)
    r.fill.solid()
    r.fill.fore_color.rgb = BG
    r.line.fill.background()
    r.shadow.inherit = False
    return s


def box(s, x, y, w, h, fill=None, line=None, line_w=1.0, round_=False):
    shape = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if round_ else MSO_SHAPE.RECTANGLE, x, y, w, h
    )
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
    shape.shadow.inherit = False
    return shape


def text(s, x, y, w, h, runs, size=18, bold=False, color=TEXT, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, space=6, line_spacing=None):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    if isinstance(runs, str):
        runs = [[(runs, color, bold)]]
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        p.space_before = Pt(0)
        if line_spacing:
            p.line_spacing = line_spacing
        if isinstance(para, str):
            para = [(para, color, bold)]
        for txt, c, b in para:
            r = p.add_run()
            r.text = txt
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = b
            r.font.color.rgb = c
    return tb


def kicker(s, label, num):
    box(s, Inches(0.6), Inches(0.62), Inches(0.09), Inches(0.5), fill=ACCENT)
    text(s, Inches(0.82), Inches(0.6), Inches(9), Inches(0.5),
         [[(label.upper(), ACCENT, True)]], size=13.5)
    text(s, Inches(11.6), Inches(0.62), Inches(1.1), Inches(0.4),
         [[(f"{num:02d}", MUTED, True), (f" / {N_SLIDES}", MUTED, False)]],
         size=12, align=PP_ALIGN.RIGHT)


def title(s, t, size=30):
    text(s, Inches(0.8), Inches(1.02), Inches(11.8), Inches(1.0),
         [[(t, WHITE, True)]], size=size)


def footer(s):
    text(s, Inches(0.8), Inches(7.02), Inches(8), Inches(0.35),
         [[("Vehicle Detection & Counting — Final", MUTED, False)]], size=10)
    text(s, Inches(9.0), Inches(7.02), Inches(3.5), Inches(0.35),
         [[("CS 898BA · Lohitha Movva", MUTED, False)]], size=10,
         align=PP_ALIGN.RIGHT)


def bullets(s, items, x=Inches(0.85), y=Inches(2.2), w=Inches(11.6), size=18,
            gap=14, mcolor=ACCENT):
    tb = s.shapes.add_textbox(x, y, w, Inches(4.4))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.05
        r = p.add_run()
        r.text = "▸  "
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.color.rgb = mcolor
        r.font.bold = True
        for j, seg in enumerate(it.split("**")):
            if not seg:
                continue
            r = p.add_run()
            r.text = seg
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.color.rgb = ACCENT if j % 2 else TEXT
            r.font.bold = bool(j % 2)
    return tb


def picture(s, path, x, y, w=None, h=None):
    if Path(path).exists():
        return s.shapes.add_picture(str(path), x, y, width=w, height=h)
    text(s, x, y, w or Inches(5), Inches(0.6),
         [[(f"[missing: {path}]", RED, True)]], size=12)
    return None


# ===================== Slide 1 — Title =====================
s = slide()
box(s, 0, 0, EMU_W, Inches(0.16), fill=ACCENT)
box(s, 0, Inches(2.0), Inches(0.16), Inches(3.5), fill=ACCENT2)
text(s, Inches(0.9), Inches(1.5), Inches(11), Inches(0.5),
     [[("CS 898BA · COMPUTER VISION · FINAL PRESENTATION (MILESTONE 3)", ACCENT, True)]],
     size=15)
text(s, Inches(0.85), Inches(2.2), Inches(11.6), Inches(2.2),
     [[("Real-Time Vehicle Detection & Counting", WHITE, True)],
      [("Architecture locked. HPO done. Conditions tested.", ACCENT2, True)]],
     size=38, line_spacing=1.05)
text(s, Inches(0.9), Inches(4.6), Inches(11), Inches(0.8),
     [[("YOLOv8 + ByteTrack with domain-engineered preprocessing, inference "
        "hyperparameter optimization, and per-condition evaluation under "
        "synthetic night / rain / fog / shadow stress.", MUTED, False)]],
     size=16, line_spacing=1.25)
chips = [("conf=0.40 selected", GREEN), ("MAE ≤ 1 all conditions", ACCENT),
         ("18–55 FPS on CPU", ACCENT2)]
cx = Inches(0.9)
for name, col in chips:
    w = Inches(0.4 + 0.132 * len(name))
    box(s, cx, Inches(5.7), w, Inches(0.52), fill=PANEL, line=col, line_w=1.25, round_=True)
    text(s, cx, Inches(5.7), w, Inches(0.52), [[(name, col, True)]],
         size=13.5, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    cx += w + Inches(0.22)
text(s, Inches(0.9), Inches(6.55), Inches(11), Inches(0.5),
     [[("Lohitha Movva", WHITE, True),
       ("   ·   Wichita State University   ·   Instructor: Cody Farlow", MUTED, False)]],
     size=14)

# ===================== Slide 2 — Architecture =====================
s = slide()
kicker(s, "Final Architecture", 2)
title(s, "End-to-end pipeline, unchanged from the pitch")
bullets(s, [
    "**Denoise → CLAHE → shadow soften → ROI** then **YOLOv8-n + ByteTrack** + line counter",
    "**IPM bird's-eye** used only for counting geometry — not detector input",
    "**Classical MOG2 baseline** retained for quantitative comparison",
    "Every processing stage remains **toggleable** for ablation and condition tests",
], y=Inches(2.15), gap=15, size=18)
stages = [("Preprocess", "domain eng."), ("Detect", "YOLOv8-n"),
          ("Track", "ByteTrack"), ("Count", "line cross"), ("Compare", "vs MOG2")]
x = Inches(0.85)
for name, sub in stages:
    box(s, x, Inches(5.2), Inches(2.2), Inches(1.2), fill=PANEL, line=ACCENT, line_w=1.2, round_=True)
    text(s, x, Inches(5.35), Inches(2.2), Inches(0.45), [[(name, WHITE, True)]],
         size=14, align=PP_ALIGN.CENTER)
    text(s, x, Inches(5.85), Inches(2.2), Inches(0.4), [[(sub, ACCENT, True)]],
         size=12, align=PP_ALIGN.CENTER)
    x += Inches(2.4)
footer(s)

# ===================== Slide 3 — HPO =====================
s = slide()
kicker(s, "Hyperparameter Optimization", 3)
title(s, "Inference knobs that move counting accuracy", size=28)
picture(s, OUT / "hp_sweep_highway.png", Inches(0.55), Inches(1.9), w=Inches(8.0))
bullets(s, [
    "Swept **conf**, **NMS IoU**, **imgsz** on both clips",
    "Objective: **min MAE** vs ref counts; FPS as tie-break",
    "**Selected: conf=0.40, iou=0.70, imgsz=640**",
    "conf=0.50 misses a highway vehicle; imgsz=416 undercounts",
], x=Inches(8.7), y=Inches(2.2), w=Inches(4.2), gap=12, size=14)
footer(s)

# ===================== Slide 4 — Image analysis =====================
s = slide()
kicker(s, "Image Analysis Evaluation", 4)
title(s, "Where preprocessing earns its keep", size=28)
picture(s, OUT / "condition_mae_highway_720p.png", Inches(0.5), Inches(1.95), w=Inches(6.2))
picture(s, OUT / "condition_mae_street.png", Inches(6.85), Inches(1.95), w=Inches(6.0))
text(s, Inches(0.8), Inches(5.85), Inches(11.8), Inches(0.9),
     [[("Synthetic night/rain/fog/shadow (UA-DETRAC still offline). ", TEXT, False),
       ("Rain: full MAE=0 vs raw MAE=1 on highway. ", GREEN, True),
       ("Classical overcounts on nearly every condition.", RED, True)]],
     size=14, line_spacing=1.2)
footer(s)

# ===================== Slide 5 — Results =====================
s = slide()
kicker(s, "Final Results", 5)
title(s, "Deep pipeline vs classical — day, selected HP")
hdrs = ["Video", "System", "Count (ref)", "MAE", "Tracks", "FPS"]
data = [
    ("highway", "YOLOv8+ByteTrack", "10 / 10", "0", "19", "25.5", GREEN),
    ("highway", "MOG2 classical", "13 / 10", "3", "41", "115", RED),
    ("street", "YOLOv8+ByteTrack", "8 / 9", "1", "34", "48.3", GREEN),
    ("street", "MOG2 classical", "24 / 9", "15", "209", "204", RED),
]
cols = [Inches(0.7), Inches(2.5), Inches(5.5), Inches(7.5), Inches(9.2), Inches(11.0)]
widths = [Inches(1.8), Inches(3.0), Inches(1.9), Inches(1.5), Inches(1.6), Inches(1.5)]
for c, w, hd in zip(cols, widths, hdrs):
    text(s, c, Inches(2.1), w, Inches(0.35), [[(hd.upper(), MUTED, True)]], size=12)
ry = Inches(2.5)
for video, system, cnt, mae, ids, fps, col in data:
    box(s, Inches(0.6), ry, Inches(12.1), Inches(0.78), fill=PANEL, round_=True,
        line=(GREEN if col == GREEN else None), line_w=1.0)
    vals = [video, system, cnt, mae, ids, fps]
    for c, w, v, emph in zip(cols, widths, vals, [False, True, True, True, False, False]):
        text(s, c, ry, w, Inches(0.78),
             [[(v, (col if emph else TEXT), emph)]], size=14, anchor=MSO_ANCHOR.MIDDLE)
    ry += Inches(0.9)
text(s, Inches(0.8), Inches(6.25), Inches(11.8), Inches(0.55),
     [[("Across all conditions: deep MAE ≤ 1; classical MAE up to 15. "
        "Real-time on CPU under every degradation tested (lowest 18.6 FPS).",
        TEXT, False)]], size=14)
footer(s)

# ===================== Slide 6 — Demo =====================
s = slide()
kicker(s, "Demonstration", 6)
title(s, "Day vs synthetic night — same pipeline")
p1 = OUT / "highway_720p_day_full" / "sample_frame.png"
p2 = OUT / "highway_720p_night_full" / "sample_frame.png"
picture(s, p1, Inches(0.7), Inches(2.05), w=Inches(5.9))
picture(s, p2, Inches(6.85), Inches(2.05), w=Inches(5.9))
text(s, Inches(0.7), Inches(5.55), Inches(5.9), Inches(0.4),
     [[("Day — count 10/10, selected HP", GREEN, True)]], size=13.5, align=PP_ALIGN.CENTER)
text(s, Inches(6.85), Inches(5.55), Inches(5.9), Inches(0.4),
     [[("Night — count still 10/10", ACCENT, True)]], size=13.5, align=PP_ALIGN.CENTER)
text(s, Inches(0.8), Inches(6.15), Inches(11.8), Inches(0.5),
     [[("Video demos: output/final/highway_720p_day_full/annotated.mp4  ·  "
        "highway_720p_night_full/annotated.mp4", MUTED, False)]],
     size=12.5, align=PP_ALIGN.CENTER)
footer(s)

# ===================== Slide 7 — Decisions =====================
s = slide()
kicker(s, "Engineering Decisions", 7)
title(s, "What we defend, and what we deferred")
rows = [
    ("YOLOv8 + ByteTrack over classical", "Data from both milestones: MAE 0–1 vs 3–15; classes + direction; fewer ID switches", GREEN),
    ("Keep processing stages on", "Day cost ~2× FPS still real-time; rain/night show measurable wins", ACCENT),
    ("Synthetic conditions", "UA-DETRAC offline; preserves day/night/rain protocol with reproducible transforms", ACCENT2),
    ("Inference HPO, not fine-tune", "No labeled DETRAC train yet; conf/imgsz are the knobs that move counts today", MUTED),
]
ry = Inches(2.15)
for name, desc, col in rows:
    box(s, Inches(0.8), ry, Inches(11.73), Inches(1.0), fill=PANEL, round_=True)
    box(s, Inches(0.8), ry, Inches(0.1), Inches(1.0), fill=col)
    text(s, Inches(1.15), ry + Inches(0.12), Inches(4.2), Inches(0.8),
         [[(name, WHITE, True)]], size=14, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.08)
    text(s, Inches(5.5), ry + Inches(0.12), Inches(6.8), Inches(0.8),
         [[(desc, TEXT, False)]], size=13, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.08)
    ry += Inches(1.12)
footer(s)

# ===================== Slide 8 — Close =====================
s = slide()
kicker(s, "Closing", 8)
title(s, "Milestone 3 complete")
bullets(s, [
    "**FINAL.md** — architecture, HPO, image-analysis eval, metrics, roadblocks",
    "**output/final/** — sweep + condition results, charts, annotated demos",
    "**FINAL_DECK.pptx** — this deck; script in FINAL_SLIDES.md",
    "Repo: **LohithaMovva-CS898BA-Project** — pitch → midterm → final",
], y=Inches(2.2), gap=16, size=18)
box(s, Inches(0.8), Inches(5.2), Inches(11.73), Inches(1.2), fill=PANEL, round_=True)
text(s, Inches(1.1), Inches(5.4), Inches(11), Inches(0.4),
     [[("Pitch chose the design. Midterm proved it. Final locked the knobs and "
       "tested the hard conditions.", ACCENT, True)]], size=16)
text(s, Inches(1.1), Inches(5.9), Inches(11), Inches(0.35),
     [[("Thank you — Lohitha Movva · cody.farlow@wichita.edu", MUTED, False)]], size=14)
footer(s)

prs.save("FINAL_DECK.pptx")
print("Saved FINAL_DECK.pptx with", len(prs.slides._sldIdLst), "slides")
