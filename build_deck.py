"""Generate a polished pitch deck (PITCH_DECK.pptx) for the CS 898BA project.

Dark, modern 16:9 theme. Font: Helvetica Neue (native on macOS).
Run:  python3 build_deck.py
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# ---- palette -------------------------------------------------------------
BG       = RGBColor(0x0B, 0x12, 0x20)   # deep navy
PANEL    = RGBColor(0x14, 0x1E, 0x33)   # raised panel
PANEL2   = RGBColor(0x1B, 0x29, 0x44)
ACCENT   = RGBColor(0x22, 0xD3, 0xEE)   # cyan
ACCENT2  = RGBColor(0xF5, 0x9E, 0x0B)   # amber
GREEN    = RGBColor(0x34, 0xD3, 0x99)   # success
RED      = RGBColor(0xF8, 0x71, 0x71)   # reject
WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
TEXT     = RGBColor(0xE8, 0xED, 0xF6)
MUTED    = RGBColor(0x93, 0xA3, 0xBD)

FONT     = "Helvetica Neue"
FONT_LT  = "Helvetica Neue"   # use light weight via bold=False

EMU_W, EMU_H = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width  = EMU_W
prs.slide_height = EMU_H
BLANK = prs.slide_layouts[6]


# ---- helpers -------------------------------------------------------------
def slide():
    s = prs.slides.add_slide(BLANK)
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, EMU_W, EMU_H)
    r.fill.solid(); r.fill.fore_color.rgb = BG
    r.line.fill.background()
    r.shadow.inherit = False
    return s


def box(s, x, y, w, h, fill=None, line=None, line_w=1.0, round_=False, shadow=False):
    shape = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if round_ else MSO_SHAPE.RECTANGLE,
        x, y, w, h)
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid(); shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line; shape.line.width = Pt(line_w)
    shape.shadow.inherit = False
    if shadow:
        el = shape._element.spPr
        ef = el.makeelement(qn('a:effectLst'), {})
        sh = ef.makeelement(qn('a:outerShdw'),
                            {'blurRad': '90000', 'dist': '40000',
                             'dir': '5400000', 'rotWithShape': '0'})
        clr = sh.makeelement(qn('a:srgbClr'), {'val': '000000'})
        alpha = clr.makeelement(qn('a:alpha'), {'val': '45000'})
        clr.append(alpha); sh.append(clr); ef.append(sh); el.append(ef)
    return shape


def text(s, x, y, w, h, runs, size=18, bold=False, color=TEXT, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font=FONT, space=6, line_spacing=None):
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
            r = p.add_run(); r.text = txt
            r.font.name = font; r.font.size = Pt(size)
            r.font.bold = b; r.font.color.rgb = c
    return tb


def kicker(s, label, num):
    box(s, Inches(0.6), Inches(0.62), Inches(0.09), Inches(0.5), fill=ACCENT)
    text(s, Inches(0.82), Inches(0.6), Inches(8), Inches(0.5),
         [[(label.upper(), ACCENT, True)]], size=13.5, font=FONT)
    # slide number chip
    text(s, Inches(11.6), Inches(0.62), Inches(1.1), Inches(0.4),
         [[(f"{num:02d}", MUTED, True), (" / 10", MUTED, False)]],
         size=12, align=PP_ALIGN.RIGHT)


def title(s, t, y=Inches(1.02), size=33):
    text(s, Inches(0.8), y, Inches(11.8), Inches(1.0),
         [[(t, WHITE, True)]], size=size)


def footer(s):
    text(s, Inches(0.8), Inches(7.02), Inches(8), Inches(0.35),
         [[("Real-Time Vehicle Detection & Counting", MUTED, False)]], size=10)
    text(s, Inches(9.0), Inches(7.02), Inches(3.5), Inches(0.35),
         [[("CS 898BA · Lohitha Movva", MUTED, False)]], size=10, align=PP_ALIGN.RIGHT)


def bullets(s, items, x=Inches(0.85), y=Inches(2.2), w=Inches(11.6), size=18,
            gap=14, marker="▸", mcolor=ACCENT):
    tb = s.shapes.add_textbox(x, y, w, Inches(4.2))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap); p.line_spacing = 1.05
        sub = isinstance(it, tuple)
        label = it[0] if sub else it
        if sub:
            r = p.add_run(); r.text = "    – "
            r.font.name = FONT; r.font.size = Pt(size-3); r.font.color.rgb = MUTED
        else:
            r = p.add_run(); r.text = f"{marker}  "
            r.font.name = FONT; r.font.size = Pt(size); r.font.color.rgb = mcolor
            r.font.bold = True
        # allow inline emphasis via [[text]] -> accent
        parts = label.split("**")
        for j, seg in enumerate(parts):
            if not seg:
                continue
            r = p.add_run(); r.text = seg
            r.font.name = FONT; r.font.size = Pt(size-3 if sub else size)
            r.font.color.rgb = (ACCENT if j % 2 else (MUTED if sub else TEXT))
            r.font.bold = bool(j % 2)
    return tb


# =========================================================================
# Slide 1 — Title
# =========================================================================
s = slide()
# accent gradient bands
box(s, 0, 0, EMU_W, Inches(0.16), fill=ACCENT)
box(s, Inches(0.0), Inches(2.0), Inches(0.16), Inches(3.5), fill=ACCENT2)
text(s, Inches(0.9), Inches(1.55), Inches(11), Inches(0.5),
     [[("CS 898BA · COMPUTER VISION  ·  PROJECT PITCH (MILESTONE 1)", ACCENT, True)]],
     size=15)
text(s, Inches(0.85), Inches(2.25), Inches(11.6), Inches(2.4),
     [[("Real-Time Vehicle Detection", WHITE, True)],
      [("& Counting from Traffic Footage", WHITE, True)]],
     size=46, line_spacing=1.02)
box(s, Inches(0.9), Inches(4.55), Inches(2.4), Inches(0.05), fill=ACCENT)
text(s, Inches(0.9), Inches(4.8), Inches(11), Inches(0.6),
     [[("Detect · Classify · Count vehicles in surveillance video — with a deep "
        "detector paired with real engineering of the image pipeline.", MUTED, False)]],
     size=16, line_spacing=1.2)
# tech chips
chips = [("YOLOv8", ACCENT), ("ByteTrack", ACCENT), ("CLAHE + IPM", ACCENT2),
         ("UA-DETRAC", ACCENT2)]
cx = Inches(0.9)
for name, col in chips:
    w = Inches(0.18 + 0.135 * len(name))
    c = box(s, cx, Inches(5.65), w, Inches(0.52), fill=PANEL, line=col, line_w=1.25,
            round_=True)
    text(s, cx, Inches(5.65), w, Inches(0.52), [[(name, col, True)]],
         size=13.5, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    cx += w + Inches(0.22)
text(s, Inches(0.9), Inches(6.55), Inches(11), Inches(0.5),
     [[("Lohitha Movva", WHITE, True),
       ("   ·   Wichita State University   ·   Instructor: Cody Farlow", MUTED, False)]],
     size=14)

# =========================================================================
# Slide 2 — The Problem
# =========================================================================
s = slide(); kicker(s, "The Problem", 2); title(s, "Counting traffic shouldn't need expensive hardware")
bullets(s, [
    "Traffic monitoring still relies on **inductive-loop sensors** or **manual counting** from camera feeds",
    "These are costly to install, hard to scale, and give only coarse aggregate numbers",
    "**Goal:** a camera-only system that detects, classifies & counts vehicles — and reports flow rate",
    "**Why it matters:** smart-city planning, adaptive signal timing, congestion & incident detection",
], y=Inches(2.15), gap=18, size=19)
# stat panels
stats = [("$0", "extra hardware\nbeyond a camera"),
         ("4", "vehicle classes\ncar · bus · truck · moto"),
         ("/min", "directional flow\nper counting line")]
sx = Inches(0.85)
for big, lab in stats:
    p = box(s, sx, Inches(5.0), Inches(3.7), Inches(1.55), fill=PANEL, round_=True,
            shadow=True)
    text(s, sx, Inches(5.2), Inches(3.7), Inches(0.7), [[(big, ACCENT, True)]],
         size=34, align=PP_ALIGN.CENTER)
    text(s, sx, Inches(5.95), Inches(3.7), Inches(0.6),
         [[(lab.replace("\n", "  "), MUTED, False)]], size=12.5, align=PP_ALIGN.CENTER)
    sx += Inches(3.95)
footer(s)

# =========================================================================
# Slide 3 — Dataset
# =========================================================================
s = slide(); kicker(s, "Dataset", 3); title(s, "UA-DETRAC — real surveillance, real conditions")
bullets(s, [
    "Primary: **UA-DETRAC** — ~140k frames, **1.2M+** labeled vehicle bounding boxes",
    "Built-in **weather & occlusion attributes**: day, night, rain — ideal for robustness testing",
    "Split: **70 / 15 / 15** train-val-test, stratified across weather conditions",
    "Backups: **BDD100K**, **AI City Challenge**, **GRAM-RTM**",
], y=Inches(2.15), gap=18, size=19, w=Inches(7.0))
# side info card
card = box(s, Inches(8.5), Inches(2.15), Inches(4.1), Inches(4.1), fill=PANEL,
          round_=True, shadow=True)
box(s, Inches(8.5), Inches(2.15), Inches(4.1), Inches(0.12), fill=ACCENT2)
text(s, Inches(8.85), Inches(2.45), Inches(3.5), Inches(0.5),
     [[("AT A GLANCE", ACCENT2, True)]], size=13)
rows = [("Frames", "~140,000"), ("Boxes", "1.2M+"), ("Locations", "24 (China)"),
        ("Classes", "car · bus · van"), ("Attributes", "weather · occlusion")]
ry = Inches(3.05)
for k, v in rows:
    text(s, Inches(8.85), ry, Inches(1.8), Inches(0.5), [[(k, MUTED, False)]], size=14)
    text(s, Inches(10.4), ry, Inches(2.05), Inches(0.5), [[(v, WHITE, True)]],
         size=14, align=PP_ALIGN.RIGHT)
    ry += Inches(0.62)
footer(s)

# =========================================================================
# Slide 4 — Proposed Approach (pipeline diagram)
# =========================================================================
s = slide(); kicker(s, "Proposed Approach", 4); title(s, "A detector + tracker pipeline, fed by clean images")
stages = [("Image\nProcessing", "CLAHE · IPM · ROI", ACCENT2),
          ("YOLOv8\nDetector", "anchor-free, real-time", ACCENT),
          ("ByteTrack\nTracker", "persistent track IDs", ACCENT),
          ("Line-Cross\nCounting", "per-class totals", GREEN)]
bw, bh, gap = Inches(2.7), Inches(1.7), Inches(0.42)
total = bw * 4 + gap * 3
x = (EMU_W - total) / 2
y = Inches(2.5)
for i, (name, sub, col) in enumerate(stages):
    b = box(s, x, y, bw, bh, fill=PANEL, line=col, line_w=1.5, round_=True, shadow=True)
    text(s, x, y + Inches(0.28), bw, Inches(0.9),
         [[(name.replace("\n", " "), WHITE, True)]], size=18, align=PP_ALIGN.CENTER)
    text(s, x, y + Inches(1.08), bw, Inches(0.5), [[(sub, col, False)]],
         size=12.5, align=PP_ALIGN.CENTER)
    if i < 3:
        ar = box(s, x + bw + Inches(0.02), y + bh/2 - Inches(0.18),
                 gap - Inches(0.04), Inches(0.36))
        ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + bw + Inches(0.04),
                                y + bh/2 - Inches(0.14), gap - Inches(0.08),
                                Inches(0.28))
        ar.fill.solid(); ar.fill.fore_color.rgb = MUTED; ar.line.fill.background()
        ar.shadow.inherit = False
    x += bw + gap
text(s, Inches(0.85), Inches(4.9), Inches(11.6), Inches(1.5),
     [[("Hyperparameter optimization (required): ", ACCENT, True),
       ("learning rate & schedule · input image size · optimizer (SGD vs AdamW) · "
        "batch size · confidence & NMS-IoU thresholds — tuned on validation mAP and "
        "counting accuracy.", TEXT, False)]], size=16.5, line_spacing=1.25)
footer(s)

# =========================================================================
# Slide 5 — Literature Review
# =========================================================================
s = slide(); kicker(s, "Literature Review", 5); title(s, "Standing on proven detection & tracking work")
col1 = box(s, Inches(0.8), Inches(2.15), Inches(5.7), Inches(3.9), fill=PANEL,
          round_=True, shadow=True)
box(s, Inches(0.8), Inches(2.15), Inches(5.7), Inches(0.12), fill=ACCENT)
text(s, Inches(1.1), Inches(2.42), Inches(5), Inches(0.5), [[("DETECTORS", ACCENT, True)]], size=14)
bullets(s, [
    "**Faster R-CNN** — two-stage, accurate but slow",
    "**SSD** — single-shot, weak on small objects",
    "**YOLO family** — single-stage, real-time",
    "**DETR** — transformer, no anchors/NMS",
], x=Inches(1.1), y=Inches(2.95), w=Inches(5.1), gap=12, size=16)
col2 = box(s, Inches(6.85), Inches(2.15), Inches(5.7), Inches(3.9), fill=PANEL,
          round_=True, shadow=True)
box(s, Inches(6.85), Inches(2.15), Inches(5.7), Inches(0.12), fill=ACCENT2)
text(s, Inches(7.15), Inches(2.42), Inches(5), Inches(0.5), [[("TRACKERS", ACCENT2, True)]], size=14)
bullets(s, [
    "**SORT** — Kalman + Hungarian, very fast",
    "**DeepSORT** — adds appearance re-ID",
    "**ByteTrack** — associates every box, SOTA",
], x=Inches(7.15), y=Inches(2.95), w=Inches(5.1), gap=12, size=16, mcolor=ACCENT2)
text(s, Inches(7.15), Inches(4.95), Inches(5.1), Inches(1.0),
     [[("Detector + tracker + line counting is the proven traffic paradigm.",
        GREEN, True)]], size=15, line_spacing=1.2)
footer(s)

# =========================================================================
# Slide 6 — Alternatives (table)
# =========================================================================
s = slide(); kicker(s, "Alternatives Considered", 6); title(s, "Why not the other options?")
data = [
    ("A", "Background subtraction + blobs", "No training, tiny compute",
     "No classes, fails at night", "Rejected", RED),
    ("B", "Faster R-CNN + DeepSORT", "Very high accuracy",
     "Too slow for real-time", "Baseline", ACCENT2),
    ("C", "DETR + ByteTrack", "Elegant, no anchors/NMS",
     "Data & compute hungry", "Rejected", RED),
    ("✓", "YOLOv8 + ByteTrack", "Real-time, accurate, tunable",
     "Slightly below 2-stage peak", "CHOSEN", GREEN),
]
cols = [Inches(0.6), Inches(1.4), Inches(4.45), Inches(7.55), Inches(10.4)]
widths = [Inches(0.7), Inches(3.0), Inches(3.0), Inches(2.75), Inches(2.3)]
headers = ["", "Approach", "Pros", "Cons", "Verdict"]
hy = Inches(2.2)
for c, w, h in zip(cols, widths, headers):
    if h:
        text(s, c, hy, w, Inches(0.4), [[(h.upper(), MUTED, True)]], size=12)
ry = Inches(2.7)
rh = Inches(0.92)
for tag, app, pro, con, verdict, col in data:
    chosen = verdict == "CHOSEN"
    box(s, Inches(0.55), ry, Inches(12.2), rh - Inches(0.12),
        fill=(PANEL2 if chosen else PANEL), line=(GREEN if chosen else None),
        line_w=1.5, round_=True)
    # tag circle
    tc = box(s, cols[0], ry + Inches(0.2), Inches(0.42), Inches(0.42),
             fill=col, round_=True)
    text(s, cols[0], ry + Inches(0.2), Inches(0.42), Inches(0.42),
         [[(tag, BG, True)]], size=14, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, cols[1], ry, widths[1], rh - Inches(0.12), [[(app, WHITE, True)]],
         size=14.5, anchor=MSO_ANCHOR.MIDDLE)
    text(s, cols[2], ry, widths[2], rh - Inches(0.12), [[(pro, TEXT, False)]],
         size=13, anchor=MSO_ANCHOR.MIDDLE)
    text(s, cols[3], ry, widths[3], rh - Inches(0.12), [[(con, MUTED, False)]],
         size=13, anchor=MSO_ANCHOR.MIDDLE)
    text(s, cols[4], ry, widths[4], rh - Inches(0.12), [[(verdict, col, True)]],
         size=13.5, anchor=MSO_ANCHOR.MIDDLE)
    ry += rh
footer(s)

# =========================================================================
# Slide 7 — Image Processing
# =========================================================================
s = slide(); kicker(s, "Image Processing — Beyond Augmentation", 7)
title(s, "Real domain engineering, not just flips & crops")
items = [
    ("CLAHE", "Illumination normalization for night & shadowed frames"),
    ("Perspective / IPM", "Bird's-eye warp → consistent vehicle size & reliable counting line"),
    ("ROI Masking", "Restrict to the roadway polygon, cut false positives"),
    ("Motion ROI", "Frame differencing / optical flow to isolate active traffic"),
    ("Denoising", "Non-Local Means / bilateral for glare & rain artifacts"),
    ("Shadow Suppression", "HSV-space removal so shadows aren't counted"),
]
positions = [(Inches(0.8), Inches(2.2)), (Inches(4.85), Inches(2.2)),
             (Inches(8.9), Inches(2.2)), (Inches(0.8), Inches(4.05)),
             (Inches(4.85), Inches(4.05)), (Inches(8.9), Inches(4.05))]
for (x, y), (name, desc) in zip(positions, items):
    box(s, x, y, Inches(3.65), Inches(1.6), fill=PANEL, round_=True, shadow=True)
    box(s, x, y, Inches(0.1), Inches(1.6), fill=ACCENT)
    text(s, x + Inches(0.32), y + Inches(0.22), Inches(3.2), Inches(0.5),
         [[(name, ACCENT, True)]], size=16)
    text(s, x + Inches(0.32), y + Inches(0.72), Inches(3.2), Inches(0.8),
         [[(desc, TEXT, False)]], size=12.5, line_spacing=1.12)
text(s, Inches(0.8), Inches(5.95), Inches(11.8), Inches(0.6),
     [[("Each stage is ablated (with vs. without) so every engineering choice is "
        "backed by measured impact.", GREEN, True)]], size=14.5)
footer(s)

# =========================================================================
# Slide 8 — Why This Wins
# =========================================================================
s = slide(); kicker(s, "Why This Approach Wins", 8); title(s, "The right balance for a one-semester build")
cards = [
    ("Real-time", "Runs at video frame rates — unlike two-stage detectors", ACCENT),
    ("Classifies", "Per-type vehicle counts — unlike classical blob methods", ACCENT2),
    ("Feasible", "Trains on a single GPU within the semester timeline", GREEN),
    ("Proven", "Benchmarked vs. a Faster R-CNN baseline to justify with data", ACCENT),
]
x = Inches(0.8)
for name, desc, col in cards:
    box(s, x, Inches(2.4), Inches(2.85), Inches(3.0), fill=PANEL, round_=True, shadow=True)
    box(s, x, Inches(2.4), Inches(2.85), Inches(0.14), fill=col)
    text(s, x + Inches(0.3), Inches(2.85), Inches(2.3), Inches(0.6),
         [[(name, col, True)]], size=20)
    text(s, x + Inches(0.3), Inches(3.55), Inches(2.3), Inches(1.7),
         [[(desc, TEXT, False)]], size=14, line_spacing=1.25)
    x += Inches(3.05)
footer(s)

# =========================================================================
# Slide 9 — Evaluation Plan
# =========================================================================
s = slide(); kicker(s, "Evaluation Plan", 9); title(s, "Measured on accuracy, counting, robustness & speed")
groups = [
    ("Detection", ACCENT, ["mAP@0.5", "mAP@0.5:0.95", "Precision / Recall"]),
    ("Counting", ACCENT2, ["Counting accuracy / MAE", "MOTA", "IDF1"]),
    ("Robustness", GREEN, ["Day vs. Night vs. Rain", "Per-condition metrics"]),
    ("Efficiency", RED, ["Frames per second (FPS)", "Near-real-time target"]),
]
x = Inches(0.8)
for name, col, metrics in groups:
    box(s, x, Inches(2.3), Inches(2.85), Inches(3.3), fill=PANEL, round_=True, shadow=True)
    text(s, x + Inches(0.3), Inches(2.55), Inches(2.3), Inches(0.5),
         [[(name, col, True)]], size=18)
    box(s, x + Inches(0.3), Inches(3.1), Inches(0.9), Inches(0.05), fill=col)
    bullets(s, metrics, x=x + Inches(0.3), y=Inches(3.35), w=Inches(2.3),
            gap=11, size=13.5, mcolor=col)
    x += Inches(3.05)
text(s, Inches(0.8), Inches(5.95), Inches(11.8), Inches(0.6),
     [[("Plus ablations quantifying the contribution of every image-processing stage.",
        MUTED, False)]], size=14)
footer(s)

# =========================================================================
# Slide 10 — Timeline & Close
# =========================================================================
s = slide(); kicker(s, "Timeline & Deliverables", 10); title(s, "From proposal to demo")
phases = [("Now", "Proposal + repo"), ("Wk 1-2", "Data + pipeline\n+ baseline YOLOv8"),
          ("Wk 3-5", "ByteTrack +\nline counting"), ("Midterm", "Results +\nablations"),
          ("Wk 6-9", "Hyperparam tuning\n+ robustness"), ("Final", "Metrics + demo\n+ slides")]
n = len(phases)
bw = Inches(1.78); gap = Inches(0.23)
total = bw * n + gap * (n - 1)
x = (EMU_W - total) / 2
y = Inches(2.35)
# timeline line
box(s, x, y + Inches(0.62), total, Inches(0.04), fill=PANEL2)
for i, (ph, desc) in enumerate(phases):
    last = i == n - 1
    col = GREEN if last else ACCENT
    dot = box(s, x + bw/2 - Inches(0.1), y + Inches(0.52), Inches(0.24), Inches(0.24),
              fill=col, round_=True)
    box(s, x, y + Inches(1.0), bw, Inches(1.7), fill=(PANEL2 if last else PANEL),
        line=(GREEN if last else None), line_w=1.5, round_=True, shadow=True)
    text(s, x, y + Inches(1.2), bw, Inches(0.5), [[(ph, col, True)]],
         size=15, align=PP_ALIGN.CENTER)
    text(s, x, y + Inches(1.7), bw, Inches(0.9), [[(desc.replace("\n", " "), TEXT, False)]],
         size=12, align=PP_ALIGN.CENTER, line_spacing=1.1)
    x += bw + gap
# deliverables strip
box(s, Inches(0.8), Inches(5.5), Inches(11.73), Inches(1.0), fill=PANEL, round_=True)
text(s, Inches(1.1), Inches(5.62), Inches(11), Inches(0.4),
     [[("DELIVERABLES", ACCENT, True)]], size=12)
text(s, Inches(1.1), Inches(5.95), Inches(11), Inches(0.45),
     [[("Git repo  ·  Hello-World commit  ·  AI-usage log  ·  Proposal  ·  ", TEXT, False),
       ("Pitch video + slide deck", ACCENT, True)]], size=15)
text(s, Inches(0.8), Inches(6.75), Inches(11.8), Inches(0.5),
     [[("Thank you", WHITE, True),
       ("   ·   Lohitha Movva   ·   cody.farlow@wichita.edu", MUTED, False)]],
     size=14, align=PP_ALIGN.CENTER)

prs.save("PITCH_DECK.pptx")
print("Saved PITCH_DECK.pptx with", len(prs.slides._sldIdLst), "slides")
