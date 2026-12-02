#!/usr/bin/env python3
"""MHP50 hardware block diagram for https://openware-project.github.io/mhp50.html

Facts: the hardware summary by the mhp50_fw session (mhp50-hardware.md), mhp50.html, and that session's corrections
(the logic supply runs ahead of the switches, PC0 is the authenticity chip).
Only [плитка] and [код] facts are drawn; [тред] and [гипотеза] stay off the picture.
make diagrams  ->  img/mhp50.svg (text as outlines, for the site); build/diagrams/: SVG with text, PNG, preview, lint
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

# ============================================================================================ facts
TITLE = "MHP50 — block diagram"
SUBTITLE = ("Miniware MHP50 mini hot plate · pins and buses as the firmware drives them; "
            "the board itself was not traced")
FOOT = ("Not drawn: SWD and the stock firmware's debug UART (PC10); PC1, PC2, PA9 and PA10, "
        "whose use is not confirmed.")

# block id -> (family, title, lines)
B = {
    # power
    "dc":    ("pwr", "DC jack", ["5.5 × 2.5 mm"]),
    "swdc":  ("pwr", "DC switch", []),
    "usbc":  ("pwr", "USB-C", ["power, data, CC"]),
    "pd":    ("pwr", "ET7301B", ["USB PD"]),
    "swusb": ("pwr", "USB-C switch", []),
    "l33":   ("pwr", "Logic supply", ["fed by both inputs", "ahead of the switches", "chip not identified"]),
    # top row
    "acc":   ("ok", "SC7A20", ["accelerometer,", "tilt sensor"]),
    "auth":  ("ours", "Authenticity chip", ["1-Wire, checked by the", "Miniware bootloader", "at every boot"]),
    "flash": ("ours", "W25Q64 flash", ["8 MB,", "two FAT volumes"]),
    "fan":   ("act", "Fan", ["PWM 32 kHz (stock)", "with tachometer"]),
    "led":   ("act", "RGB LED", ["fed a bit stream", "by SPI2 and DMA"]),
    "buzz":  ("act", "Buzzer", ["2 kHz,", "timer TIM4"]),
    "btn":   ("ours", "Buttons A, B", ["on the case,", "low when pressed"]),
    # heating
    "tcamp": ("ok", "Thermocouple amp", ["≈ 9 mV/°C at ADC"]),
    "ramp":  ("ok", "Heater sense amp", ["heater resistance"]),
    "drv":   ("act", "Heater driver", ["bursts at 100 kHz;", "PD4 is toggled", "every 10 ms"]),
    # replaceable head
    "eep":   ("ours", "1-Wire EEPROM", ["head name, read only"]),
    "ntc":   ("ok", "NTC 100 kΩ", ["head body, cold junction"]),
    "tc":    ("ok", "Thermocouple", ["plate temperature"]),
    "heat":  ("act", "Heater", ["≈ 4.4 Ω on BS50_1;", "taken as a head at", "2–10 Ω at rest and",
                                "2–7 Ω while heating;", "the same reading", "shows contact"]),
}
LCD_TITLE = "ST7735 LCD"
LCD_SUB = [("Backlight", "PWM 20 kHz"), ("Controller", "160 × 80")]
MCU_TITLE = "CH32F208WBU6"
MCU_TEXT = [["WCH · Cortex-M3 · 96 MHz", "480 KB flash · 64 KB RAM", "QFN68"],
            ["Bluetooth LE radio:", "phone app, Nordic UART"],
            ["ADC reference ≈ 3.0 V"],
            ["hardware watchdog, always on"],
            ["USB device: serial port", "and disk mode"]]

# ============================================================================================ theme
K.use_theme("night", neutral={"page": "#111722"},
            hues={"pwr": (25, 0.12), "act": (322, 0.10)})
o = PAL.oklch
# Block families: the theme's fills are nearly one dark brown on this page, so each type gets its own hue with more
# chroma (fill, border, title).
FAMHUE = {"focus": (62, 0.36, 0.080), "pwr": (22, 0.29, 0.085), "act": (320, 0.29, 0.075),
          "ok": (165, 0.30, 0.065), "ours": (245, 0.29, 0.065)}
extra = []
for k, (h, fl, fc) in FAMHUE.items():
    K.C[k] = (o(0.60, 0.13, h), o(fl, fc, h), o(0.89, 0.075, h))
    extra += list(K.C[k])
LC = {                       # line colours: signals by bus type, power rails by rail
    "spi":   o(0.80, 0.150, 145),
    "i2c":   o(0.91, 0.060, 95),
    "adc":   o(0.82, 0.110, 195),
    "pwm":   o(0.74, 0.160, 350),
    "ow":    o(0.72, 0.140, 310),
    "usb":   o(0.68, 0.150, 265),
    "cc":    o(0.68, 0.150, 265),
    "gpio":  o(0.62, 0.015, 255),
    "dcin":  o(0.60, 0.190, 20),
    "vbus":  o(0.82, 0.150, 80),
    "heat":  o(0.73, 0.170, 50),
    "logic": o(0.90, 0.030, 240),
}
SPI_FILL = o(0.30, 0.050, 145)
HEAD_ZONE = K.F["attention"]["solid"]
K.FLOW.update({f"bus_{k}": v for k, v in LC.items()})          # named tokens: not off-palette
K.TH["EXTRA"] = tuple(K.TH.get("EXTRA", ())) + (SPI_FILL,) + tuple(extra)
DASH = {"ow": "6 4", "cc": "3 3"}
POWER = ("dcin", "vbus", "logic")
SIG_W, PWR_W, HEAT_W = 2.0, 5.0, 6.0
TAG = 15                                   # line tags: the site shows the picture at 1100-1400 px

W, M = 1600, K.MARGIN


# ============================================================================================ helpers
def head(x, y, d, col, big=False):
    """filled arrow head, tip at (x, y), pointing d = 'l' | 'r' | 'u' | 'd'"""
    L, H = (15, 8.5) if big else (10, 4.6)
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
    """move point q back towards p by n px (orthogonal segment)"""
    if p[0] == q[0]:
        return (q[0], q[1] - n if q[1] > p[1] else q[1] + n)
    return (q[0] - n if q[0] > p[0] else q[0] + n, q[1])


def wire(pts, kind, a=False, b=True, tag=None, seg=None, at=0.5, width=None):
    """orthogonal wire through pts; heads at the start (a) and/or end (b); tag on segment `seg`
    (default: the longest) at fraction `at`. Journaled as an arrow, so the linter checks it."""
    col = LC[kind]
    w = width or (HEAT_W if kind == "heat" else PWR_W if kind in POWER else SIG_W)
    big = w > 3
    p = list(pts)
    if b:
        n = head(*p[-1], _dir(p[-2], p[-1]), col, big) - 1
        p[-1] = _pull(p[-2], p[-1], n)
    if a:
        n = head(*p[0], _dir(p[1], p[0]), col, big) - 1
        p[0] = _pull(p[1], p[0], n)
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in p)
    dash = f' stroke-dasharray="{DASH[kind]}"' if kind in DASH else ""
    K.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w:g}"{dash} stroke-linejoin="round"/>')
    K._j("lines", polys=[list(pts)], arrow=True, stroke=col)
    if tag:
        segs = list(zip(pts, pts[1:]))
        s0, s1 = segs[seg] if seg is not None else max(
            segs, key=lambda q: abs(q[0][0] - q[1][0]) + abs(q[0][1] - q[1][1]))
        K.label(s0[0] + (s1[0] - s0[0]) * at, s0[1] + (s1[1] - s0[1]) * at, tag, col, size=TAG)


def dot(x, y, kind, r=None):
    r = r or (5.5 if kind in POWER + ("heat",) else 4)
    K.add(f'<path d="M{x - r:.1f},{y:.1f} a{r:g},{r:g} 0 1,0 {2 * r:g},0 a{r:g},{r:g} 0 1,0 {-2 * r:g},0 z" '
          f'fill="{LC[kind]}"/>')


R = {}


def blk(key, x, y, w, h):
    fam, title, lines = B[key]
    R[key] = K.card(x, y, w, h, fam, title, lines, name=title)
    return R[key]


def need_h(key, w):
    fam, title, lines = B[key]
    return K.card_h(w, title, lines)


def zone_frame(x, y, w, h, title, sub=None, color=None, dashed=False, width=None):
    col = color or K.N["grid"]
    K.rect(x, y, w, h, None, col, width or K.SW_ZONE, K.RX_ZONE, "7 5" if dashed else None, role="box", name=title)
    tc = K.F["attention"]["title"] if color else K.MUTED
    K.text(x + K.ZONE_PAD, y + K.ZONE_PAD + 14, title, role="panel", color=tc)
    if sub:
        K.text(x + K.ZONE_PAD, y + K.ZONE_PAD + 34, sub, role="small", color=K.MUTED)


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
        elif kind == "zone":
            K.add(f'<rect x="{x:.1f}" y="{cy_ - 7:.1f}" width="16" height="14" rx="3" fill="none" '
                  f'stroke="{HEAD_ZONE}" stroke-width="1.6" stroke-dasharray="4 3"/>')
            x += 24
        elif kind == "line":
            w_ = HEAT_W if key == "heat" else PWR_W if key in POWER else SIG_W
            dash = f' stroke-dasharray="{DASH[key]}"' if key in DASH else ""
            K.add(f'<line x1="{x:.1f}" y1="{cy_:.1f}" x2="{x + 30:.1f}" y2="{cy_:.1f}" stroke="{LC[key]}" '
                  f'stroke-width="{w_:g}"{dash}/>')
            x += 38
        elif kind == "dir":
            col = K.INK2
            K.add(f'<line x1="{x:.1f}" y1="{cy_:.1f}" x2="{x + 22:.1f}" y2="{cy_:.1f}" stroke="{col}" stroke-width="2"/>')
            head(x + 30, cy_, "r", col)
            x += 38
        elif kind == "both":
            col = K.INK2
            head(x, cy_, "l", col)
            K.add(f'<line x1="{x + 8:.1f}" y1="{cy_:.1f}" x2="{x + 26:.1f}" y2="{cy_:.1f}" stroke="{col}" stroke-width="2"/>')
            head(x + 34, cy_, "r", col)
            x += 42
        elif kind == "tap":
            K.add(f'<line x1="{x:.1f}" y1="{cy_:.1f}" x2="{x + 30:.1f}" y2="{cy_:.1f}" stroke="{K.INK2}" '
                  f'stroke-width="2"/>')
            K.add(f'<path d="M{x + 10:.1f},{cy_:.1f} a5,5 0 1,0 10,0 a5,5 0 1,0 -10,0 z" fill="{K.INK2}"/>')
            x += 38
        K.text(x, y, s, role="small", color=K.INK2)
        x += K.tw(s, K.T["small"][0]) + 26


legend_row(116, "Blocks", [("family", "focus", "microcontroller"), ("family", "pwr", "power"),
                           ("family", "ok", "analog front end, sensors"), ("family", "act", "actuators"),
                           ("family", "ours", "display, storage, buttons"),
                           ("zone", None, "replaceable head")])
legend_row(142, "Signals", [("line", "spi", "SPI"), ("line", "i2c", "I²C"), ("line", "adc", "ADC, analog"),
                            ("line", "pwm", "PWM"), ("line", "ow", "1-Wire"), ("line", "usb", "USB data"),
                            ("line", "cc", "USB-C CC"), ("line", "gpio", "GPIO")])
legend_row(168, "Power rails", [("line", "dcin", "DC input"), ("line", "vbus", "USB-C VBUS"),
                                ("line", "heat", "heater supply"), ("line", "logic", "logic supply")])
legend_row(194, "Arrows", [("dir", None, "direction"), ("both", None, "both ways"),
                           ("tap", None, "junction")])

# ============================================================================================ geometry
TOP_Y = 222
MCU = dict(x=690, w=260)
X_SPI = MCU["x"] + 124                     # SPI1 vertical; 4 exits left of it, 6 right, 20 px apart
LEX = [MCU["x"] + 40 + 20 * i for i in range(4)]
REX = [MCU["x"] + 144 + 20 * i for i in range(6)]

# ---- top row: accelerometer, authenticity chip | LCD, flash (SPI1 plate under them) | fan, LED, buzzer, buttons
TOP_H = max(need_h(k, w) for k, w in [("auth", 190), ("acc", 130), ("flash", 206), ("fan", 170)])
blk("acc", M, TOP_Y, 130, TOP_H)
blk("auth", M + 150, TOP_Y, 190, TOP_H)
LCD = dict(x=396, y=TOP_Y, w=274, h=TOP_H)
K.box(LCD["x"], LCD["y"], LCD["w"], LCD["h"], "ours", name=LCD_TITLE)
K.text(LCD["x"] + 16, LCD["y"] + 27, LCD_TITLE, role="card", color=K.C["ours"][2])
SUB = []
for i, (t, s) in enumerate(LCD_SUB):
    sx = LCD["x"] + 16 + i * 126
    r = K.box(sx, LCD["y"] + 40, 116, 60, "ours", fill=K.PAGE, name=t)
    K.text(sx + 12, LCD["y"] + 64, t, role="card", color=K.C["ours"][2])
    K.text(sx + 12, LCD["y"] + 86, s, role="body", color=K.INK2)
    SUB.append(r)
R["bl"], R["ctl"] = SUB
blk("flash", LCD["x"] + LCD["w"] + 20, TOP_Y, 206, TOP_H)
right = [("fan", 170), ("led", 150), ("buzz", 110), ("btn", 156)]
x0 = R["flash"]["x"] + R["flash"]["w"]
gap = (W - M - x0 - sum(w for _, w in right)) / len(right)
for k, w in right:
    x0 += gap
    blk(k, x0, TOP_Y, w, TOP_H)
    x0 += w

top_bot = TOP_Y + TOP_H
PLATE = dict(x=R["ctl"]["x"] + 66, y=top_bot + 40, h=46)
PLATE["w"] = X_SPI + 16 - PLATE["x"]
K.rect(PLATE["x"], PLATE["y"], PLATE["w"], PLATE["h"], SPI_FILL, LC["spi"], 1.4, 7, role="box", name="SPI1 bus")
pcx = PLATE["x"] + PLATE["w"] / 2
K.text(pcx, PLATE["y"] + 20, "SPI1 bus", role="card", color=LC["spi"], anchor="middle")
K.text(pcx, PLATE["y"] + 38, "SCK PA5 · MISO PA6 · MOSI PA7", role="small", color=K.INK2, anchor="middle")

LANES = [PLATE["y"] + PLATE["h"] + 30 + 32 * i for i in range(6)]       # 0 = highest
MCU["y"] = LANES[-1] + 30

# ---- power zone: power runs right to left in two straight rows, connector -> sense tap -> switch -> heater-supply
# channel; the logic supply sits between the rows and takes both inputs at the taps, ahead of the switches. Switch
# controls come in across the power path: DC from above, USB-C from below.
ZTOP_L = LANES[3] + 32
CH, SWX, SWW, SWH = 58, 78, 132, 72
XT, CNX, CNW = 244, 374, 140
GLYPH_IN = 30                              # power path: this far from the switch edge that faces its control
y_pc6 = ZTOP_L + 78
y_a1 = y_pc6 + 32
y_dc = y_a1 + 54
blk("dc", CNX, y_dc - 36, CNW, 72)
R["swdc"] = K.box(SWX, y_dc - GLYPH_IN, SWW, SWH, "pwr", name="DC switch")
blk("l33", 172, max(Bt("dc"), Bt("swdc")) + 22, 214, need_h("l33", 214))
y_lg = R["l33"]["y"] + 26
blk("pd", 404, y_lg + 26, 130, 72)
blk("usbc", CNX, Bt("pd") + 68, CNW, 72)
y_usb = R["usbc"]["y"] + 36
R["swusb"] = K.box(SWX, y_usb - (SWH - GLYPH_IN), SWW, SWH, "pwr", name="USB-C switch")
y_a2 = Bt("usbc") + 16
y_pc7 = y_a2 + 32

# ---- heating + head
ZTOP_R = MCU["y"] - 4
HX, HW_ = 1114, 176
HZX = 1320
GX, GW = HZX + 20, 200
y = ZTOP_R + 58
blk("eep", GX, y, GW, 72)
blk("ntc", GX, y + 88, GW, 72)
blk("tc", GX, y + 176, GW, 72)
blk("tcamp", HX, y + 176, HW_, 72)
blk("ramp", HX, y + 264, HW_, 72)
blk("drv", HX, y + 352, HW_, need_h("drv", HW_))
blk("heat", GX, y + 264, GW, Bt("drv") - 2 - (y + 264))

ZBOT = max(Bt("drv"), y_pc7 + 14) + 18
MCU["h"] = ZBOT - 18 - MCU["y"]
RAIL_Y = ZBOT + 22
zone_frame(40, ZTOP_L, 516, ZBOT - ZTOP_L, "Power", "the two switches are never both on")
zone_frame(HZX, ZTOP_R, 1560 - HZX, ZBOT - ZTOP_R, "Replaceable head", color=HEAD_ZONE, dashed=True, width=1.6)

# ---- MCU: one block, its facts as text (no inner frames: side lines must not seem to end on them)
fam = "focus"
K.box(MCU["x"], MCU["y"], MCU["w"], MCU["h"], fam, width=1.6, name=MCU_TITLE)
lh = 21
text_h = 30 + sum(len(g) * lh for g in MCU_TEXT) + 12 * (len(MCU_TEXT) - 1)
ty = MCU["y"] + (MCU["h"] - text_h) / 2 + 16
mx = MCU["x"] + 20
K.text(mx, ty, MCU_TITLE, role="section", color=K.C[fam][2])
ty += 30
for i, grp in enumerate(MCU_TEXT):
    for s in grp:
        K.text(mx, ty, s, role="body", color=K.INK if i else K.INK2)
        ty += lh
    ty += 12
ML, MR, MT = MCU["x"] - 2, MCU["x"] + MCU["w"] + 2, MCU["y"] - 2


def switch_body(k, py, up, col_in, col_out):
    """switch symbol on the power path (input on the right, switched output on the left) + the block title.
    up: the lever opens towards the top edge, where the control comes in; the title goes to the other half."""
    r = R[k]
    x0_, x1 = r["x"], r["x"] + r["w"]
    xl, xr, rad = x0_ + 44, x1 - 44, 4.5
    K.add(f'<line x1="{x0_:.1f}" y1="{py:.1f}" x2="{xl - rad:.1f}" y2="{py:.1f}" stroke="{col_out}" stroke-width="4"/>')
    K.add(f'<line x1="{xr + rad:.1f}" y1="{py:.1f}" x2="{x1:.1f}" y2="{py:.1f}" stroke="{col_in}" stroke-width="4"/>')
    for cxx in (xl, xr):
        K.add(f'<path d="M{cxx - rad:.1f},{py:.1f} a{rad:g},{rad:g} 0 1,0 {2 * rad:g},0 a{rad:g},{rad:g} 0 1,0 '
              f'{-2 * rad:g},0 z" fill="{K.C["pwr"][1]}" stroke="{K.INK2}" stroke-width="2"/>')
    ly = py - 14 if up else py + 14
    K.add(f'<line x1="{xl + rad * 0.8:.1f}" y1="{py + (-1 if up else 1) * rad * 0.6:.1f}" x2="{xr - 3:.1f}" '
          f'y2="{ly:.1f}" stroke="{K.INK2}" stroke-width="2.4" stroke-linecap="round"/>')
    ty_ = r["y"] + r["h"] - 17 if up else r["y"] + 29
    K.text(x0_ + 16, ty_, B[k][1], role="card", color=K.C["pwr"][2])


switch_body("swdc", y_dc, True, LC["dcin"], LC["heat"])
switch_body("swusb", y_usb, False, LC["vbus"], LC["heat"])

# ============================================================================================ wires
# ---- power: each input runs connector -> tap -> through its switch -> heater-supply channel in one straight line
wire([(L("dc"), y_dc), (Rr("swdc"), y_dc)], "dcin", tag="DC input", seg=0, at=0.4)
wire([(L("usbc"), y_usb), (Rr("swusb"), y_usb)], "vbus", tag="USB-C VBUS", seg=0, at=0.4)
wire([(L("swdc"), y_dc), (CH, y_dc), (CH, RAIL_Y), (cx("drv"), RAIL_Y), (cx("drv"), Bt("drv"))],
     "heat", tag="heater supply · 8 V or more to heat", seg=2, at=0.55)
wire([(L("swusb"), y_usb), (CH, y_usb)], "heat", b=False)
dot(CH, y_usb, "heat")
# logic supply: from both inputs at the taps, ahead of the switches (how they are joined is not known)
wire([(XT, y_dc), (XT, T("l33"))], "dcin")
wire([(XT, y_usb), (XT, Bt("l33"))], "vbus")
wire([(Rr("l33"), y_lg), (ML, y_lg)], "logic", tag="logic supply", at=0.55)
wire([(Rr("drv"), cy("drv")), (L("heat"), cy("drv"))], "heat")

# ---- power-side signals
wire([(XT, y_dc), (XT, y_a1), (ML, y_a1)], "adc", tag="ADC PC3", seg=1, at=0.76)
wire([(ML, y_pc6), (cx("swdc"), y_pc6), (cx("swdc"), T("swdc"))], "gpio", tag="GPIO PC6", seg=0, at=0.2)
wire([(Rr("usbc"), y_usb), (ML, y_usb)], "usb", a=True, tag="USB PA11/PA12", at=0.5)
xcc = (R["pd"]["x"] + R["usbc"]["x"] + R["usbc"]["w"]) / 2
wire([(xcc, T("usbc")), (xcc, Bt("pd"))], "cc", a=True, tag="CC")
wire([(Rr("pd"), cy("pd", 0.30)), (ML, cy("pd", 0.30))], "i2c", a=True, tag="I²C PB6/PB7", at=0.5)
wire([(Rr("pd"), cy("pd", 0.72)), (ML, cy("pd", 0.72))], "gpio", tag="INT PB4", at=0.5)
wire([(XT, y_usb), (XT, y_a2), (ML, y_a2)], "adc", tag="ADC PA2", seg=1, at=0.76)
wire([(ML, y_pc7), (cx("swusb"), y_pc7), (cx("swusb"), Bt("swusb"))], "gpio", tag="GPIO PC7", seg=0, at=0.2)
dot(XT, y_dc, "dcin")                      # junction dots last: over the sense lines that start at them
dot(XT, y_usb, "vbus")

# ---- heating / head
wire([(L("eep"), cy("eep")), (MR, cy("eep"))], "ow", a=True, tag="1-Wire PB12", at=0.8)
wire([(L("ntc"), cy("ntc")), (MR, cy("ntc"))], "adc", tag="ADC PA3", at=0.8)
wire([(L("tc"), cy("tc")), (Rr("tcamp"), cy("tc"))], "adc")
wire([(L("tcamp"), cy("tcamp")), (MR, cy("tcamp"))], "adc", tag="ADC PC5")
wire([(L("heat"), cy("ramp")), (Rr("ramp"), cy("ramp"))], "adc")
wire([(L("ramp"), cy("ramp")), (MR, cy("ramp"))], "adc", tag="ADC PB0")
wire([(MR, cy("drv", 0.25)), (L("drv"), cy("drv", 0.25))], "gpio", tag="enable PB13, PD4")
wire([(MR, cy("drv", 0.75)), (L("drv"), cy("drv", 0.75))], "pwm", tag="PWM PB1")

# ---- top: SPI1 bus plate and the staircases
pb, pt = PLATE["y"] + PLATE["h"] + 2, PLATE["y"] - 2
wire([(X_SPI, MT), (X_SPI, pb)], "spi", a=True)
wire([(R["ctl"]["x"] + 98, pt), (R["ctl"]["x"] + 98, R["ctl"]["y"] + R["ctl"]["h"] + 2)], "spi")
wire([(R["flash"]["x"] + 96, pt), (R["flash"]["x"] + 96, Bt("flash"))], "spi", a=True)
# left group: exit order left->right = farthest target first, lowest lane first
left = [("acc", cx("acc"), Bt("acc"), "i2c", "I²C PB10/PB11", "both"),
        ("auth", cx("auth"), Bt("auth"), "ow", "1-Wire PC0", "both"),
        ("bl", cx("bl"), R["bl"]["y"] + 62, "pwm", "PWM PA8", "out"),
        ("ctl", R["ctl"]["x"] + 14, R["ctl"]["y"] + 62, "gpio", "CS PA4 · D/C PD5 · RES PD6", "out")]
for i, (k, tx, ty_, kind, tag, d) in enumerate(left):
    lane = LANES[len(left) - 1 - i]
    wire([(LEX[i], MT), (LEX[i], lane), (tx, lane), (tx, ty_)], kind, a=d in ("in", "both"),
         b=d in ("out", "both"), tag=tag, seg=1, at=0.5)
right_w = [("flash", R["flash"]["x"] + R["flash"]["w"] - 24, "gpio", "CS PB14", "out"),
           ("fan", cx("fan", 0.28), "pwm", "PWM PA1", "out"),
           ("fan", cx("fan", 0.72), "gpio", "TIM2 input PA0", "in"),
           ("led", cx("led"), "spi", "SPI2 + DMA · PB15", "out"),
           ("buzz", cx("buzz"), "pwm", "PWM PB8", "out"),
           ("btn", cx("btn"), "gpio", "GPIO PC8, PC9", "in")]
for i, (k, tx, kind, tag, d) in enumerate(right_w):
    lane = LANES[i]
    pts = [(REX[i], MT), (REX[i], lane), (tx, lane), (tx, Bt(k))]
    if i == 0:      # flash CS: its run along the lane is short, so the tag sits on the rise beside the plate
        wire(pts, kind, b=True, tag=tag, seg=2, at=0.1)
    else:
        wire(pts, kind, a=d in ("in", "both"), b=d in ("out", "both"), tag=tag, seg=1, at=0.5)

# ============================================================================================ foot
K.text(M, RAIL_Y + 44, FOOT, role="small", color=K.MUTED)
H = int(RAIL_Y + 66)
res = K.write(os.path.join(OUT, "mhp50.svg"), W, H, show_warn=40)

# The site shows the SVG through <img>, where the visitor's browser has no IBM Plex: a copy with the text as
# outlines, drawn by rsvg-convert with the kit's own font files, looks the same everywhere.
paths = os.path.join(ROOT, "img", "mhp50.svg")
subprocess.run(["rsvg-convert", "-f", "svg", "-o", paths, res["svg"]], env=K.font_env(), check=True)
with open(paths, encoding="utf-8") as fh:
    svg = fh.read()
svg = re.sub(r"(-?\d+\.\d)\d+", r"\1", svg)                 # cairo writes 6 decimals; 0.1 px is plenty
svg = re.sub(r"rgb\(([\d.]+)%, ([\d.]+)%, ([\d.]+)%\)",
             lambda m: "#%02x%02x%02x" % tuple(round(float(v) * 2.55) for v in m.groups()), svg)
with open(paths, "w", encoding="utf-8") as fh:
    fh.write(svg)
print(f"paths:   {paths} ({os.path.getsize(paths) // 1024} KB, text as outlines)")
