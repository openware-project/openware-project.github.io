#!/usr/bin/env python3
"""MHP50 boot diagram: the Miniware loader, the OpenWare loader and the app — what lives where in flash, who starts
whom, who writes what. For https://openware-project.github.io/mhp50.html

Facts: openware_site/.hqc/inbox/156cc089-.../mhp50-boot.md (the summary the mhp50_fw session wrote, labels [плитка],
[сток], [код]) plus the coordinator's correction: the fault record and the stay after a watchdog reset are now checked
on the plate (SYSTem:CRASh, SYSTem:HANG). Unchecked: power loss in the middle of writing the loader.
The normal update path is USB without buttons (the app writes the loader, the loader writes the app); the Miniware
disk is drawn to the side, as the one-time install and the way back.
make diagrams  ->  img/mhp50-boot.svg (text as outlines, for the site); build/diagrams/: SVG with text, PNG, preview, lint
"""
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "diagrams")
sys.path.insert(0, "/Users/vvzvlad/.claude/skills/illustration/scripts")
import kit as K  # noqa: E402
import palette as PAL  # noqa: E402

NAME = "mhp50-boot"
NB = " "
# ============================================================================================ facts
TITLE = "MHP50 — how it boots"
SUBTITLE = "Two loaders and the app on the CH32F208: where each one lives, who starts whom, who writes what"

STOCK_TITLE = "Stock firmware"
STOCK = [("data", "Reset", ""), ("pwr", "Miniware loader", "the same three checks"),
         ("pwr", "Stock app", "at 0x08010000")]
STOCK_NOTE = ("No way from the app to the disk; updates only on the disk, button held; a hang restarts the "
              "same app.")
NOTES = [f"An image becomes bootable last: the loader writes the app's first 64{NB}bytes last, the app writes "
         "the loader's stack word last.",
         "Not checked: power loss while the loader is written (the next reset should open the disk)."]

MW = ("pwr", "Miniware loader", ["96 MHz, watchdog always", "on, the logo"])
D1 = ("Button A held?", ["PC8, read once"])
D2 = ("Authenticity chip passes?", ["1-Wire on PC0: CRCs,", "UID, key at 0x0800FFF0"])
D3 = ("Stack word valid?", ["only the first word at", "0x08010000 is checked"])
DISK = ("act", "USB disk MHP50_DFU", ["“DFU Mode V1.00”; takes", "a HEX, writes only", "0x08010000–0x08071FFF"])
NOTE_E = ("act", "Not e-Design Product!", ["then a watchdog reboot", "loop; silent if the chip",
                                          "is mute"])
LOADER = ("ok", "OpenWare loader", ["0x08010000 · 8 KB,", "nearly full; interrupts", "off, own vectors, feeds",
                                   "the watchdog. Staying, it", "is a USB serial port:", "commands, the log, the",
                                   "fault record"])
D4 = ("Stay in the loader?", ["LOAD in NOINIT;", "reset by the watchdog;", "the app is not valid"])
APP = ("ours", "OpenWare app", ["0x08012000 · 260 KB", "valid: stack in RAM,", "reset vector in range,",
                                "“MHP5” in vector word 7.", "A fault or a hang lands", "in the loader (checked:",
                                "SYSTem:CRASh, HANG)"])

MAP_TITLE = "Flash · CH32F208 · not to scale"
MAP_SUB = f"480{NB}KB"
# key, family, title, lines, minimum height (roughly by size)
REGIONS = [("r_mw", "pwr", "Miniware loader", ["0x08000000 · 64 KB", "never written; chip key", "at 0x0800FFF0"], 96),
           ("r_ld", "ok", "OpenWare loader", ["0x08010000 · 8 KB", "written by the app; by the",
                                              "Miniware disk once, or on", "the way back"], 96),
           ("r_app", "ours", "OpenWare app", ["0x08012000 · 260 KB", "written by our loader; its",
                                              "last page, 0x08052F00, holds", "the settings, written by",
                                              "the app"], 160),
           ("r_cal", "data", "Factory calibration", ["0x08053000 · 32 B", "not touched"], 60),
           ("r_ui", "data", "Stock UI pictures", ["0x08054000 · 120 KB", "not touched"], 110),
           ("r_st", "data", "Stock journal, Bluetooth", ["0x08072000, 0x08077C00;", "not touched; flash ends",
                                                         "at 0x08078000"], 60)]
RAM = ("data", "RAM · 64 KB", [])
NOINIT = ("ok", "NOINIT · 0x2000F800 · 2 KB", ["survives a reset: LOAD,", "fault record, 1 KB log,",
                                                "reset flags"])
EXT_TITLE = "W25Q64 · 8 MB, on SPI1"
EXT_VOL = [("pwr", "0x200000 · MHP50_DFU", ["the disk's volume"]),
           ("ours", "0x400000 · plate volume", ["profiles, RUNLOG.TXT;", "kept by the app"])]

# ============================================================================================ theme
K.use_theme("night", neutral={"page": "#111722"},
            hues={"pwr": (25, 0.12), "act": (322, 0.10)})
o = PAL.oklch
FAMHUE = {"focus": (62, 0.36, 0.080), "pwr": (22, 0.29, 0.085), "act": (320, 0.29, 0.075),
          "ok": (165, 0.30, 0.065), "ours": (245, 0.29, 0.065)}
extra = []
for k, (h, fl, fc) in FAMHUE.items():
    K.C[k] = (o(0.60, 0.13, h), o(fl, fc, h), o(0.89, 0.075, h))
    extra += list(K.C[k])
K.C["data"] = (o(0.55, 0.020, 255), o(0.27, 0.012, 255), o(0.88, 0.020, 255))
extra += list(K.C["data"])
HEX_FILL = o(0.22, 0.012, 255)
LC = {"flow": o(0.86, 0.010, 255),        # start path
      "back": o(0.80, 0.150, 75),         # back into our loader through a chip reset
      "wdisk": o(0.68, 0.170, 25),        # written by the Miniware disk
      "wload": o(0.80, 0.150, 150),       # written by the OpenWare loader
      "wapp": o(0.74, 0.120, 245)}        # written by the OpenWare app
K.FLOW.update({f"boot_{k}": v for k, v in LC.items()})
K.TH["EXTRA"] = tuple(K.TH.get("EXTRA", ())) + (HEX_FILL,) + tuple(extra)
DASH = {"wdisk": "7 4", "wload": "7 4", "wapp": "7 4"}
TAG = 15
W, M = 1600, K.MARGIN


# ============================================================================================ helpers
def head(x, y, d, col, big=False):
    L, H = (13, 7) if big else (10, 4.6)
    pts = {"r": [(x, y), (x - L, y - H), (x - L, y + H)], "l": [(x, y), (x + L, y - H), (x + L, y + H)],
           "d": [(x, y), (x - H, y - L), (x + H, y - L)], "u": [(x, y), (x - H, y + L), (x + H, y + L)]}[d]
    K.add(f'<path d="M{pts[0][0]:.1f},{pts[0][1]:.1f} L{pts[1][0]:.1f},{pts[1][1]:.1f} '
          f'L{pts[2][0]:.1f},{pts[2][1]:.1f} z" fill="{col}"/>')
    return L


def _dir(p, q):
    if q[0] > p[0]:
        return "r"
    if q[0] < p[0]:
        return "l"
    return "d" if q[1] > p[1] else "u"


def _pull(p, q, n):
    if p[0] == q[0]:
        return (q[0], q[1] - n if q[1] > p[1] else q[1] + n)
    return (q[0] - n if q[0] > p[0] else q[0] + n, q[1])


def wire(pts, kind, a=False, b=True, tag=None, seg=None, at=0.5, width=2.4):
    col = LC[kind]
    p = list(pts)
    if b:
        n = head(*p[-1], _dir(p[-2], p[-1]), col, True) - 1
        p[-1] = _pull(p[-2], p[-1], n)
    if a:
        n = head(*p[0], _dir(p[1], p[0]), col, True) - 1
        p[0] = _pull(p[1], p[0], n)
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in p)
    dash = f' stroke-dasharray="{DASH[kind]}"' if kind in DASH else ""
    K.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{width:g}"{dash} stroke-linejoin="round"/>')
    K._j("lines", polys=[list(pts)], arrow=True, stroke=col)
    if tag:
        segs = list(zip(pts, pts[1:]))
        s0, s1 = segs[seg] if seg is not None else max(
            segs, key=lambda q: abs(q[0][0] - q[1][0]) + abs(q[0][1] - q[1][1]))
        K.label(s0[0] + (s1[0] - s0[0]) * at, s0[1] + (s1[1] - s0[1]) * at, tag, col, size=TAG)


R = {}


def card(key, spec, x, y, w, h=None):
    fam, title, lines = spec
    h = h or K.card_h(w, title, lines)
    R[key] = K.card(x, y, w, h, fam, title, lines, name=title)
    return R[key]


def hexa(key, spec, cx_, cy_, w, h):
    """decision: a hexagon pointed left and right; the question as the title, details below"""
    title, lines = spec
    tip = h / 2 * 0.62
    x0, x1, y0, y1 = cx_ - w / 2, cx_ + w / 2, cy_ - h / 2, cy_ + h / 2
    K.add(f'<path d="M{x0:.1f},{cy_:.1f} L{x0 + tip:.1f},{y0:.1f} L{x1 - tip:.1f},{y0:.1f} L{x1:.1f},{cy_:.1f} '
          f'L{x1 - tip:.1f},{y1:.1f} L{x0 + tip:.1f},{y1:.1f} z" fill="{HEX_FILL}" stroke="{K.INK2}" '
          f'stroke-width="1.6"/>')
    R[key] = K.rect(x0, y0, w, h, None, None, 0, role="box", name=title)
    n = 1 + len(lines)
    ty = cy_ - (18 + 19 * (n - 1)) / 2 + 13
    K.text(cx_, ty, title, role="card", color=K.INK, anchor="middle")
    for i, s in enumerate(lines):
        K.text(cx_, ty + 21 + 19 * i, s, role="small", color=K.INK2, anchor="middle")
    return R[key]


def cy(k, f=0.5):
    return R[k]["y"] + R[k]["h"] * f


def cx(k, f=0.5):
    return R[k]["x"] + R[k]["w"] * f


def L(k):
    return R[k]["x"] - 2


def Rr(k):
    return R[k]["x"] + R[k]["w"] + 2


def T(k):
    return R[k]["y"] - 2


def Bt(k):
    return R[k]["y"] + R[k]["h"] + 2


def wrap(s, width, size):
    out, cur = [], ""
    for w_ in s.split(" "):
        t = (cur + " " + w_).strip()
        if cur and K.tw(t, size) > width:
            out.append(cur)
            cur = w_
        else:
            cur = t
    return out + [cur]


def panel(x, y, w, title, paras, h=None):
    ps = [wrap(p, w - 2 * K.ZONE_PAD, K.T["body"][0]) for p in paras]
    need = K.ZONE_PAD + 30 + 21 * sum(len(p) for p in ps) + 10 * (len(ps) - 1) + 8
    h = max(h or 0, need)
    K.rect(x, y, w, h, None, K.N["grid"], K.SW_ZONE, K.RX_ZONE, role="box", name=title)
    K.text(x + K.ZONE_PAD, y + K.ZONE_PAD + 14, title, role="panel", color=K.MUTED)
    ty = y + K.ZONE_PAD + 40
    for p in ps:
        for s in p:
            K.text(x + K.ZONE_PAD, ty, s, role="body", color=K.INK2)
            ty += 21
        ty += 10
    return dict(x=x, y=y, w=w, h=h)


# ============================================================================================ header + legend
K.text(M, 52, TITLE, role="title")
K.text(M, 80, SUBTITLE, role="subtitle", color=K.MUTED)


def legend_row(y, head_txt, items):
    K.text(M, y, head_txt, role="eyebrow", color=K.MUTED, upper=True)
    x = M + 118
    cy_ = y - 4.5
    for kind, key, s in items:
        if kind == "family":
            b_, f_, _ = K.C[key]
            K.add(f'<rect x="{x:.1f}" y="{cy_ - 7:.1f}" width="16" height="14" rx="3" fill="{f_}" '
                  f'stroke="{b_}" stroke-width="1.4"/>')
            x += 24
        elif kind == "hex":
            K.add(f'<path d="M{x:.1f},{cy_:.1f} L{x + 5:.1f},{cy_ - 7:.1f} L{x + 17:.1f},{cy_ - 7:.1f} '
                  f'L{x + 22:.1f},{cy_:.1f} L{x + 17:.1f},{cy_ + 7:.1f} L{x + 5:.1f},{cy_ + 7:.1f} z" '
                  f'fill="{HEX_FILL}" stroke="{K.INK2}" stroke-width="1.4"/>')
            x += 30
        elif kind == "line":
            dash = f' stroke-dasharray="{DASH[key]}"' if key in DASH else ""
            K.add(f'<line x1="{x:.1f}" y1="{cy_:.1f}" x2="{x + 22:.1f}" y2="{cy_:.1f}" stroke="{LC[key]}" '
                  f'stroke-width="2.4"{dash}/>')
            head(x + 32, cy_, "r", LC[key], True)
            x += 40
        K.text(x, y, s, role="small", color=K.INK2)
        x += K.tw(s, K.T["small"][0]) + 26


legend_row(116, "Blocks", [("family", "pwr", "Miniware code"), ("family", "ok", "OpenWare loader"),
                           ("family", "ours", "OpenWare app"), ("family", "data", "data"),
                           ("family", "act", "screen or USB disk"), ("hex", None, "decision")])
legend_row(142, "Starts", [("line", "flow", "start after a reset"),
                           ("line", "back", "back via a reset")])
legend_row(168, "Writes", [("line", "wload", "our loader writes"), ("line", "wapp", "the app writes"),
                           ("line", "wdisk", "the disk writes")])

# ============================================================================================ geometry
TOP = 236
LCX, LCW = 40, 250                         # left column: Not e-Design, stock firmware, notes
SX = 500                                   # the start spine
HW, BW = 320, 270
DX, DW_ = 740, 260                         # the Miniware disk
MX, MW_ = 1262, 298                        # flash map

# ---- spine: reset -> Miniware loader -> three checks
K.rect(SX - 110, TOP, 220, 36, K.C["data"][1], K.C["data"][0], 1.4, 18, role="box", name="reset")
K.text(SX, TOP + 23, "Reset or power-on", role="card", color=K.INK, anchor="middle")
R["reset"] = dict(x=SX - 110, y=TOP, w=220, h=36)
card("mw", MW, SX - BW / 2, TOP + 70, BW)
hexa("d1", D1, SX, Bt("mw") + 34 + 40, HW, 80)
hexa("d2", D2, SX, Bt("d1") + 38 + 50, HW, 100)
hexa("d3", D3, SX, Bt("d2") + 38 + 45, HW, 90)

# ---- the update loop: our loader <-> the app, the stay decision between them
LY = Bt("d3") + 96
y_wl = LY + 30                             # loader writes the app
y_wa = LY + 64                             # the app writes the loader
D4X, D4W, D4H = 780, 236, 112
LCY = y_wa + 20 + D4H / 2
y_stay = LCY + D4H / 2 + 24
y_back = y_stay + 36
LH = y_back + 26 - LY
card("loader", LOADER, SX - BW / 2, LY, BW, LH)
hexa("d4", D4, D4X, LCY, D4W, D4H)
AX = D4X + D4W / 2 + 92
card("app", APP, AX, LY, MX - 44 - AX, LH)
# the normal path, framed: updates over USB with no buttons
FX0, FX1 = SX - BW / 2 - 18, Rr("app") + 16
K.rect(FX0, LY - 50, FX1 - FX0, LH + 66, None, LC["wload"], 1.4, K.RX_ZONE, "7 5", role="box", name="usb loop")
K.text(FX1 - 18, LY - 18, "Normal path: updates over USB, no buttons", role="panel", color=LC["wload"],
       anchor="end")

# ---- Miniware disk and the dead end
dh = K.card_h(DW_, DISK[1], DISK[2])
DY0 = cy("d1") - 40
card("disk", DISK, DX, DY0, DW_, dh)
K.rect(DX - 18, DY0 - 50, DW_ + 36, dh + 66, None, LC["wdisk"], 1.4, K.RX_ZONE, "7 5", role="box",
       name="disk zone")
K.text(DX, DY0 - 18, "Once, and the way back", role="panel", color=LC["wdisk"])
neh = K.card_h(LCW, NOTE_E[1], NOTE_E[2])
card("note_e", NOTE_E, LCX, cy("d2") - neh / 2, LCW, neh)

# ---- flash map, RAM, external flash
K.text(MX, TOP + 18, MAP_TITLE, role="panel", color=K.INK)
K.text(MX, TOP + 40, MAP_SUB, role="small", color=K.INK2)
y = TOP + 56
for key, fam, title, lines, hmin in REGIONS:
    h = max(hmin, K.card_h(MW_, title, lines))
    b_, f_, t_ = K.C[fam]
    K.rect(MX, y, MW_, h, f_, b_, 1.2, 0, role="bg")
    K.text(MX + 16, y + 27, title, role="card", color=t_)
    for i, s_ in enumerate(lines):
        K.text(MX + 16, y + 49 + 20 * i, s_, role="body", color=K.INK2)
    R[key] = dict(x=MX, y=y, w=MW_, h=h)
    y += h
MAP_BOT = y
K.rect(MX, TOP + 56, MW_, MAP_BOT - TOP - 56, None, K.INK2, 1.4, 6, role="box", name="flash map")
RY = MAP_BOT + 26
nh = K.card_h(MW_ - 32, NOINIT[1], NOINIT[2])
K.box(MX, RY, MW_, nh + 62, "data", name=RAM[1])
K.text(MX + 16, RY + 27, RAM[1], role="card", color=K.C["data"][2])
card("noinit", NOINIT, MX + 16, RY + 44, MW_ - 32, nh)
R["ram"] = dict(x=MX, y=RY, w=MW_, h=nh + 62)


# ---- stock firmware for comparison: a strip under the normal path
SY = LY + LH + 16 + 40
K.text(FX0, SY + 18, STOCK_TITLE, role="panel", color=K.MUTED)
xx = FX0 + 150
sw = [110, 200, 170]
for i, ((fam, t, s_), w_) in enumerate(zip(STOCK, sw)):
    if s_:
        card(f"st{i}", (fam, t, [s_]), xx, SY, w_, 64)
    else:
        K.rect(xx, SY + 14, w_, 36, K.C["data"][1], K.C["data"][0], 1.4, 18, role="box", name=t)
        K.text(xx + w_ / 2, SY + 37, t, role="card", color=K.INK, anchor="middle")
        R[f"st{i}"] = dict(x=xx, y=SY + 14, w=w_, h=36)
    xx += w_ + 44
stock_note = wrap(STOCK_NOTE, FX1 - FX0, K.T["small"][0])
for i, s_ in enumerate(stock_note):
    K.text(FX0, SY + 64 + 26 + 18 * i, s_, role="small", color=K.INK2)
STOCK_BOT = SY + 64 + 26 + 18 * (len(stock_note) - 1) + 6
notes = panel(LCX, Bt("note_e") + 40, LCW, "Notes", NOTES)
EY = notes["y"] + notes["h"] + 30
vh = max(K.card_h(LCW - 32, t, ls) for _, t, ls in EXT_VOL)
K.box(LCX, EY, LCW, 44 + 2 * vh + 16 + 16, "data", name=EXT_TITLE)
K.text(LCX + 16, EY + 27, EXT_TITLE, role="card", color=K.C["data"][2])
for i, v in enumerate(EXT_VOL):
    card(f"vol{i}", v, LCX + 16, EY + 44 + i * (vh + 16), LCW - 32, vh)
R["ext"] = dict(x=LCX, y=EY, w=LCW, h=44 + 2 * vh + 16 + 16)

# ============================================================================================ wires
wire([(SX, Bt("reset")), (SX, T("mw"))], "flow")
wire([(SX, Bt("mw")), (SX, T("d1"))], "flow")
wire([(SX, Bt("d1")), (SX, T("d2"))], "flow", tag="no", at=0.5)
wire([(SX, Bt("d2")), (SX, T("d3"))], "flow", tag="yes", at=0.5)
wire([(SX, Bt("d3")), (SX, T("loader"))], "flow", tag="yes: MSP, jump", at=23 / (T("loader") - Bt("d3")))
wire([(Rr("d1"), cy("d1")), (L("disk"), cy("d1"))], "flow", tag="yes", at=0.45)
wire([(Rr("d3"), cy("d3")), (cx("disk"), cy("d3")), (cx("disk"), Bt("disk"))], "flow", tag="no", seg=0, at=0.4)
wire([(L("d2"), cy("d2")), (Rr("note_e"), cy("d2"))], "flow", tag="no", at=0.45)
# the stay decision
wire([(Rr("loader"), LCY), (L("d4"), LCY)], "flow")
wire([(Rr("d4"), LCY), (L("app"), LCY)], "flow", tag="no: start", at=0.5)
wire([(cx("d4"), Bt("d4")), (cx("d4"), y_stay), (Rr("loader"), y_stay)], "flow",
     tag="yes: stay", seg=1, at=0.5)
# the update loop over USB
wire([(Rr("loader"), y_wl), (L("app"), y_wl)], "wload", tag="make flash: the app, over USB", at=0.5)
wire([(L("app"), y_wa), (Rr("loader"), y_wa)], "wapp", tag="make flash-loader: our loader", at=0.5)
wire([(L("app"), y_back), (Rr("loader"), y_back)], "back", tag="RESet LOAD · a fault · a hang", at=0.5)
# the Miniware disk writes everything above its own loader
y_dw = cy("disk")
wire([(Rr("disk"), y_dw), (MX - 14, y_dw)], "wdisk", tag="first install, way back", at=0.5)
bx = MX - 8
K.add(f'<path d="M{bx + 6:.1f},{R["r_ld"]["y"] + 2:.1f} L{bx:.1f},{R["r_ld"]["y"] + 2:.1f} '
      f'L{bx:.1f},{Bt("r_ui") - 4:.1f} L{bx + 6:.1f},{Bt("r_ui") - 4:.1f}" fill="none" stroke="{LC["wdisk"]}" '
      f'stroke-width="2"/>')

for i in range(len(STOCK) - 1):
    wire([(Rr(f"st{i}"), cy(f"st{i}")), (L(f"st{i + 1}"), cy(f"st{i}"))], "flow")

# ============================================================================================ out
H = int(max(STOCK_BOT, Bt("ext"), Bt("ram")) + M)
res = K.write(os.path.join(OUT, f"{NAME}.svg"), W, H, show_warn=40)

paths = os.path.join(ROOT, "img", f"{NAME}.svg")
subprocess.run(["rsvg-convert", "-f", "svg", "-o", paths, res["svg"]], env=K.font_env(), check=True)
with open(paths, encoding="utf-8") as fh:
    svg = fh.read()
svg = re.sub(r"(-?\d+\.\d)\d+", r"\1", svg)
svg = re.sub(r"rgb\(([\d.]+)%, ([\d.]+)%, ([\d.]+)%\)",
             lambda m: "#%02x%02x%02x" % tuple(round(float(v) * 2.55) for v in m.groups()), svg)
with open(paths, "w", encoding="utf-8") as fh:
    fh.write(svg)
print(f"paths:   {paths} ({os.path.getsize(paths) // 1024} KB, text as outlines)")
