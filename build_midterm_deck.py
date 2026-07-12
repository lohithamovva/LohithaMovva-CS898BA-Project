"""Generate the midterm deck (MIDTERM_DECK.pptx) for CS 898BA Milestone 2.

Same dark 16:9 theme as the pitch deck. Embeds result figures from
output/midterm/. Run AFTER src/run_experiments.py:  python3 build_midterm_deck.py
"""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BG      = RGBColor(0x0B, 0x12, 0x20)
PANEL   = RGBColor(0x14, 0x1E, 0x33)
PANEL2  = RGBColor(0x1B, 0x29, 0x44)
ACCENT  = RGBColor(0x22, 0xD3, 0xEE)
ACCENT2 = RGBColor(0xF5, 0x9E, 0x0B)
GREEN   = RGBColor(0x34, 0xD3, 0x99)
RED     = RGBColor(0xF8, 0x71, 0x71)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
TEXT    = RGBColor(0xE8, 0xED, 0xF6)
MUTED   = RGBColor(0x93, 0xA3, 0xBD)
FONT    = "Helvetica Neue"

EMU_W, EMU_H = Inches(13.333), Inches(7.5)
N_SLIDES = 10
OUT = Path("output/midterm")

prs = Presentation()
prs.slide_width, prs.slide_height = EMU_W, EMU_H
BLANK = prs.slide_layouts[6]


def slide():
    s = prs.slides.add_slide(BLANK)
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, EMU_W, EMU_H)
    r.fill.solid(); r.fill.fore_color.rgb = BG
    r.line.fill.background(); r.shadow.inherit = False
    return s


def box(s, x, y, w, h, fill=None, line=None, line_w=1.0, round_=False):
    shape = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if round_ else MSO_SHAPE.RECTANGLE, x, y, w, h)
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid(); shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line; shape.line.width = Pt(line_w)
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
        p.alignment = align; p.space_after = Pt(space); p.space_before = Pt(0)
        if line_spacing:
            p.line_spacing = line_spacing
        if isinstance(para, str):
            para = [(para, color, bold)]
        for txt, c, b in para:
            r = p.add_run(); r.text = txt
            r.font.name = FONT; r.font.size = Pt(size)
            r.font.bold = b; r.font.color.rgb = c
    return tb


def kicker(s, label, num):
    box(s, Inches(0.6), Inches(0.62), Inches(0.09), Inches(0.5), fill=ACCENT)
    text(s, Inches(0.82), Inches(0.6), Inches(9), Inches(0.5),
         [[(label.upper(), ACCENT, True)]], size=13.5)
    text(s, Inches(11.6), Inches(0.62), Inches(1.1), Inches(0.4),
         [[(f"{num:02d}", MUTED, True), (f" / {N_SLIDES}", MUTED, False)]],
         size=12, align=PP_ALIGN.RIGHT)


def title(s, t, size=32):
    text(s, Inches(0.8), Inches(1.02), Inches(11.8), Inches(1.0),
         [[(t, WHITE, True)]], size=size)


def footer(s):
    text(s, Inches(0.8), Inches(7.02), Inches(8), Inches(0.35),
         [[("Vehicle Detection & Counting — Midterm", MUTED, False)]], size=10)
    text(s, Inches(9.0), Inches(7.02), Inches(3.5), Inches(0.35),
         [[("CS 898BA · Lohitha Movva", MUTED, False)]], size=10,
         align=PP_ALIGN.RIGHT)


def bullets(s, items, x=Inches(0.85), y=Inches(2.2), w=Inches(11.6), size=18,
            gap=14, mcolor=ACCENT):
    tb = s.shapes.add_textbox(x, y, w, Inches(4.4))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap); p.line_spacing = 1.05
        r = p.add_run(); r.text = "▸  "
        r.font.name = FONT; r.font.size = Pt(size); r.font.color.rgb = mcolor
        r.font.bold = True
        for j, seg in enumerate(it.split("**")):
            if not seg:
                continue
            r = p.add_run(); r.text = seg
            r.font.name = FONT; r.font.size = Pt(size)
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
     [[("CS 898BA · COMPUTER VISION · MIDTERM PROGRESS (MILESTONE 2)", ACCENT, True)]],
     size=15)
text(s, Inches(0.85), Inches(2.2), Inches(11.6), Inches(2.4),
     [[("Real-Time Vehicle Detection & Counting", WHITE, True)],
      [("Both systems built. Design justified with data.", ACCENT2, True)]],
     size=42, line_spacing=1.05)
text(s, Inches(0.9), Inches(4.7), Inches(11), Inches(0.9),
     [[("YOLOv8 + ByteTrack pipeline and the classical MOG2 baseline run "
        "end-to-end, with a full ablation harness for the image-processing "
        "stages.", MUTED, False)]], size=16, line_spacing=1.25)
chips = [("10/10 highway count", GREEN), ("26–61 FPS on CPU", ACCENT),
         ("Ablations measured", ACCENT2)]
cx = Inches(0.9)
for name, col in chips:
    w = Inches(0.4 + 0.132 * len(name))
    box(s, cx, Inches(5.7), w, Inches(0.52), fill=PANEL, line=col, line_w=1.25,
        round_=True)
    text(s, cx, Inches(5.7), w, Inches(0.52), [[(name, col, True)]],
         size=13.5, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    cx += w + Inches(0.22)
text(s, Inches(0.9), Inches(6.55), Inches(11), Inches(0.5),
     [[("Lohitha Movva", WHITE, True),
       ("   ·   Wichita State University   ·   Instructor: Cody Farlow",
        MUTED, False)]], size=14)

# ===================== Slide 2 — Where We Are =====================
s = slide(); kicker(s, "Progress Summary", 2); title(s, "From proposal to two working systems")
bullets(s, [
    "**YOLOv8 + ByteTrack** counting pipeline is live — detector, tracker, line-crossing counter",
    "**Classical MOG2 baseline** (Alternative A) implemented for a data-backed comparison",
    "**Ablation harness** — every processing stage toggleable and measured independently",
    "Roadblock: **UA-DETRAC server offline** → pivoted to mirrors + verified sample footage",
], y=Inches(2.2), gap=16, size=19)
steps = [("Proposal", GREEN, "done"), ("Pipeline code", GREEN, "done"),
         ("Baselines run", GREEN, "done"), ("Ablations", GREEN, "done"),
         ("Fine-tune + HPO", MUTED, "final phase")]
x = Inches(0.85)
for name, col, sub in steps:
    box(s, x, Inches(5.15), Inches(2.25), Inches(1.15), fill=PANEL,
        line=(col if col == GREEN else None), line_w=1.25, round_=True)
    text(s, x, Inches(5.35), Inches(2.25), Inches(0.5), [[(name, WHITE, True)]],
         size=14, align=PP_ALIGN.CENTER)
    text(s, x, Inches(5.82), Inches(2.25), Inches(0.4), [[(sub, col, True)]],
         size=11.5, align=PP_ALIGN.CENTER)
    x += Inches(2.42)
footer(s)

# ===================== Slide 3 — Condensed Lit Review =====================
s = slide(); kicker(s, "Condensed Literature Review", 3)
title(s, "Four papers actually shaped the build")
rows = [
    ("YOLOv8", "The detector — real-time confirmed: 26–61 FPS on CPU alone", ACCENT),
    ("ByteTrack (ECCV '22)", "Keeps low-confidence boxes; persistent IDs make count-once-per-vehicle possible", ACCENT),
    ("SORT (ICIP '16)", "Basis of the classical baseline tracker — reproduces the ID-switch failure (209 IDs for ~20 vehicles)", ACCENT2),
    ("UA-DETRAC (CVIU '20)", "Evaluation protocol adopted: report per condition — day / night / rain", GREEN),
]
ry = Inches(2.25)
for name, desc, col in rows:
    box(s, Inches(0.8), ry, Inches(11.73), Inches(0.98), fill=PANEL, round_=True)
    box(s, Inches(0.8), ry, Inches(0.1), Inches(0.98), fill=col)
    text(s, Inches(1.15), ry + Inches(0.12), Inches(3.1), Inches(0.7),
         [[(name, col, True)]], size=16, anchor=MSO_ANCHOR.MIDDLE)
    text(s, Inches(4.4), ry + Inches(0.12), Inches(7.9), Inches(0.74),
         [[(desc, TEXT, False)]], size=14, anchor=MSO_ANCHOR.MIDDLE,
         line_spacing=1.1)
    ry += Inches(1.12)
text(s, Inches(0.8), Inches(6.68), Inches(11.8), Inches(0.5),
     [[("Synthesis: detector + tracker + counting line is the dominant paradigm — "
        "and counting errors come from ID switches, not missed detections.",
        MUTED, False)]], size=13)
footer(s)

# ===================== Slide 4 — Processing Pipeline =====================
s = slide(); kicker(s, "Data Pipeline & Processing", 4)
title(s, "Domain engineering, stage by stage", size=30)
picture(s, OUT / "pipeline_stages_highway_720p.png", Inches(0.65), Inches(1.95),
        w=Inches(12.0))
text(s, Inches(0.8), Inches(6.3), Inches(11.8), Inches(0.6),
     [[("Bilateral denoise → CLAHE (LAB) → HSV shadow softening → roadway ROI → "
        "motion mask → IPM bird's-eye warp.  ", TEXT, False),
       ("Every stage toggleable → ablation-ready by design.", ACCENT, True)]],
     size=14, line_spacing=1.2)
footer(s)

# ===================== Slide 5 — Counting Logic =====================
s = slide(); kicker(s, "Counting Logic", 5)
title(s, "Count each vehicle exactly once")
bullets(s, [
    "**ByteTrack persistent ID** + virtual line crossing → one count per vehicle",
    "**Direction recorded** (up / down) at the moment of crossing",
    "**Parked cars**: detected & tracked, but never counted — no line crossing",
    "**Robust to detector flicker** — a momentary dropout can't double-count",
], y=Inches(2.2), gap=16, size=19, w=Inches(6.3))
picture(s, OUT / "highway_720p_full" / "sample_frame.png", Inches(7.15),
        Inches(2.2), w=Inches(5.5))
text(s, Inches(7.15), Inches(5.45), Inches(5.5), Inches(0.5),
     [[("Live HUD: pipeline label, per-class counts, direction, FPS",
        MUTED, False)]], size=12, align=PP_ALIGN.CENTER)
footer(s)

# ===================== Slide 6 — Results =====================
s = slide(); kicker(s, "Baseline Results", 6)
title(s, "The chosen design is justified with data")
hdrs = ["Video", "System", "Count (ref)", "Per-class", "Track IDs", "FPS"]
data = [
    ("highway", "YOLOv8+ByteTrack", "10 / 10", "8 car · 2 truck", "23", "26.4", GREEN),
    ("highway", "MOG2 classical", "13 / 10", "n/a", "41", "93.5", RED),
    ("street (hard)", "YOLOv8+ByteTrack", "8 / ~9", "6 car · 2 truck", "56", "47.2", GREEN),
    ("street (hard)", "MOG2 classical", "24 / ~9", "n/a", "209", "204.5", RED),
]
cols = [Inches(0.7), Inches(2.6), Inches(5.6), Inches(7.3), Inches(9.6), Inches(11.2)]
widths = [Inches(1.9), Inches(3.0), Inches(1.7), Inches(2.3), Inches(1.6), Inches(1.4)]
for c, w, hd in zip(cols, widths, hdrs):
    text(s, c, Inches(2.15), w, Inches(0.4), [[(hd.upper(), MUTED, True)]], size=12)
ry = Inches(2.6)
for video, system, cnt, pc, ids, fps, col in data:
    box(s, Inches(0.6), ry, Inches(12.1), Inches(0.78), fill=PANEL, round_=True,
        line=(GREEN if col == GREEN else None), line_w=1.0)
    vals = [video, system, cnt, pc, ids, fps]
    for c, w, v, emph in zip(cols, widths, vals,
                             [False, True, True, False, False, False]):
        text(s, c, ry, w, Inches(0.78),
             [[(v, (col if emph else TEXT), emph)]], size=13.5,
             anchor=MSO_ANCHOR.MIDDLE)
    ry += Inches(0.92)
text(s, Inches(0.8), Inches(6.35), Inches(11.8), Inches(0.7),
     [[("Classical overcounts by 30–170%, can't classify, and fragments tracks "
        "(209 IDs ≈ 20 vehicles). ", TEXT, False),
       ("Exactly the failure modes the proposal predicted.", ACCENT2, True)]],
     size=14.5, line_spacing=1.2)
footer(s)

# ===================== Slide 7 — Ablations =====================
s = slide(); kicker(s, "Ablations & Honest Findings", 7)
title(s, "What the processing stages do (and don't) buy — yet", size=28)
picture(s, OUT / "comparison_street.png", Inches(0.7), Inches(1.95), w=Inches(7.4))
bullets(s, [
    "On **clean daytime clips**, each stage shifts counts by at most **±1** — expected",
    "Stages target **night / rain / harsh shadow** — absent from this footage",
    "Cost: ~2× throughput (56 → 26 FPS) — **still real-time on CPU**",
    "Real test = **UA-DETRAC night & rain subsets** → final-phase priority",
], x=Inches(8.35), y=Inches(2.3), w=Inches(4.35), gap=13, size=14.5)
footer(s)

# ===================== Slide 8 — Roadblocks =====================
s = slide(); kicker(s, "Roadblocks & Pivots", 8)
title(s, "What broke, and how it was fixed")
rows = [
    ("UA-DETRAC server offline", "Pivot to mirrored copies; validated the whole pipeline on sample footage — no schedule slip", ACCENT2),
    ("Sample videos had zero vehicles / HTML-as-MP4", "Added footage verification: decode check + detection spot-check before adopting any clip", RED),
    ("Zero counts despite a working detector", "Counting line sat where vehicles never crossed → made it a CLI parameter, validated visually", RED),
    ("MOG2 counted shadows as vehicles", "Thresholded out MOG2's shadow label — live demonstration of why the HSV shadow stage exists", GREEN),
]
ry = Inches(2.2)
for prob, fix, col in rows:
    box(s, Inches(0.8), ry, Inches(11.73), Inches(1.0), fill=PANEL, round_=True)
    box(s, Inches(0.8), ry, Inches(0.1), Inches(1.0), fill=col)
    text(s, Inches(1.15), ry + Inches(0.12), Inches(4.1), Inches(0.8),
         [[(prob, WHITE, True)]], size=13.5, anchor=MSO_ANCHOR.MIDDLE,
         line_spacing=1.08)
    text(s, Inches(5.5), ry + Inches(0.12), Inches(6.8), Inches(0.8),
         [[(fix, TEXT, False)]], size=12.5, anchor=MSO_ANCHOR.MIDDLE,
         line_spacing=1.08)
    ry += Inches(1.14)
footer(s)

# ===================== Slide 9 — Demo =====================
s = slide(); kicker(s, "Demonstration", 9)
title(s, "Deep pipeline vs. classical, side by side")
p1 = picture(s, OUT / "highway_720p_full" / "sample_frame.png", Inches(0.8),
             Inches(2.15), w=Inches(5.8))
p2 = picture(s, OUT / "street_classical" / "sample_frame.png", Inches(6.95),
             Inches(2.15), w=Inches(5.8))
text(s, Inches(0.8), Inches(5.55), Inches(5.8), Inches(0.5),
     [[("YOLOv8 + ByteTrack — IDs, classes, direction", GREEN, True)]],
     size=13.5, align=PP_ALIGN.CENTER)
text(s, Inches(6.95), Inches(5.55), Inches(5.8), Inches(0.5),
     [[("MOG2 blobs — merging, fragmenting, no classes", RED, True)]],
     size=13.5, align=PP_ALIGN.CENTER)
text(s, Inches(0.8), Inches(6.25), Inches(11.8), Inches(0.5),
     [[("Video demo: annotated.mp4 clips in output/midterm/ (played in the "
        "recorded presentation)", MUTED, False)]], size=12.5,
     align=PP_ALIGN.CENTER)
footer(s)

# ===================== Slide 10 — Road to Final =====================
s = slide(); kicker(s, "Road to Final", 10); title(s, "Unchanged trajectory")
phases = [("Data", "UA-DETRAC mirror →\nYOLO labels"),
          ("Fine-tune", "YOLOv8-s/m on\nDETRAC train"),
          ("HPO", "LR · imgsz · optim ·\nbatch · conf/NMS"),
          ("Evaluate", "day/night/rain ·\nMAE · MOTA/IDF1"),
          ("Deliver", "demo video ·\nfinal deck")]
n = len(phases)
bw, gap = Inches(2.2), Inches(0.22)
total = bw * n + gap * (n - 1)
x = (EMU_W - total) / 2
y = Inches(2.5)
box(s, x, y + Inches(0.62), total, Inches(0.04), fill=PANEL2)
for i, (ph, desc) in enumerate(phases):
    last = i == n - 1
    col = GREEN if last else ACCENT
    box(s, x + bw / 2 - Inches(0.1), y + Inches(0.52), Inches(0.24), Inches(0.24),
        fill=col, round_=True)
    box(s, x, y + Inches(1.0), bw, Inches(1.7), fill=(PANEL2 if last else PANEL),
        line=(GREEN if last else None), line_w=1.5, round_=True)
    text(s, x, y + Inches(1.2), bw, Inches(0.5), [[(ph, col, True)]],
         size=15, align=PP_ALIGN.CENTER)
    text(s, x, y + Inches(1.7), bw, Inches(0.95),
         [[(desc.replace("\n", " "), TEXT, False)]], size=11.5,
         align=PP_ALIGN.CENTER, line_spacing=1.12)
    x += bw + gap
box(s, Inches(0.8), Inches(5.6), Inches(11.73), Inches(0.9), fill=PANEL, round_=True)
text(s, Inches(1.1), Inches(5.72), Inches(11), Inches(0.4),
     [[("THIS MILESTONE'S DELIVERABLES", ACCENT, True)]], size=12)
text(s, Inches(1.1), Inches(6.02), Inches(11), Inches(0.45),
     [[("Working code · results CSV/plots · annotated videos · MIDTERM.md · "
        "this deck · updated AI log", TEXT, False)]], size=14)
text(s, Inches(0.8), Inches(6.75), Inches(11.8), Inches(0.5),
     [[("Thank you", WHITE, True),
       ("   ·   Lohitha Movva   ·   cody.farlow@wichita.edu", MUTED, False)]],
     size=14, align=PP_ALIGN.CENTER)

prs.save("MIDTERM_DECK.pptx")
print("Saved MIDTERM_DECK.pptx with", len(prs.slides._sldIdLst), "slides")
