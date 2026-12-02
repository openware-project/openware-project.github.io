#!/usr/bin/env python3
"""TS1C station hardware block diagram for https://openware-project.github.io/ts1c-station.html

Facts: openware_site/.hqc/inbox/.../ts1c-station-hw.md (the summary the ts1c_fw session wrote), ts1c-station.html,
diagrams/ts1c-station.dot. Drawn: what the summary marks as measured on the bench, seen in the stock firmware, done by
OpenWare's own code or seen on the photos; where a link is only a guess, the block says what is not identified.
Same theme, block families and line colours as the MHP50 and TS1C iron diagrams, so the device pages look alike.
make diagrams  ->  img/ts1c-station.svg (text as outlines, for the site); build/diagrams/: SVG with text, PNG, preview, lint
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

NAME = "ts1c-station"
# ============================================================================================ facts
TITLE = "TS1C station — block diagram"
SUBTITLE = ("Miniware TS1C station, hardware H1.80 · pins and buses as the firmware drives them; "
            "the board was not traced")
NOTES = ["OpenWare gives the dock the PD contract's current less 200 mA and holds the PB3 reference at "
         "104 of 128, the stock value for 3 A.",
         "That PB9 drives the HM4805A is a guess.",
         "No LEDs; no temperature sensor besides the chip's own.",
         "Not drawn: PA7 (never read), the stock debug UART on PB7, the S32 diode, 3 × 100 µF on VBUS."]

# block id -> (family, title, lines)
B = {
    # top row
    "x32m":  ("ours", "32 MHz crystal", ["YXC on the photos;", "the core at 32 MHz"]),
    "x32k":  ("ours", "32.768 kHz crystal", ["RTC and Bluetooth;", "under the MCU (photo)"]),
    "buzz":  ("act", "Buzzer", ["4 kHz from TMR0;", "on the underside (photo)"]),
    "btn":   ("ours", "Buttons A, B", ["low when pressed; B", "at plug-in: loader"]),
    "enc":   ("ours", "Encoder", ["4 edges per click,", "clockwise = up"]),
    "oled":  ("ours", "SSD1306 OLED", ["128 × 64; rows 0–15", "yellow, 16–63 cyan"]),
    # power
    "usbc":  ("pwr", "USB-C", ["power, PD, data"]),
    "pd":    ("pwr", "ET7301B", ["USB PD sink,", "FUSB302B-like"]),
    "logic": ("pwr", "Logic supply", ["fed from VBUS; HAF2D", "on the photos, inductor", "likely next to the MCU;", "3.3 V is a guess"]),
    "clim":  ("ok", "Current limit", ["circuit not identified;", "PA9 rises on overload"]),
    "shunt": ("pwr", "R010 shunt", ["10 mΩ (photo)"]),
    "swdock": ("pwr", "Dock switch", ["likely HM4805A (photo)"]),
    "cont":  ("pwr", "Dock contacts", ["two; 4.93 V with", "PB9 on"]),
    # right
    "sens":  ("ok", "Dock sensor", ["Hall sensor, sees the iron;", "which of PA2 / PA4 it", "drives is not known"]),
    "ant":   ("ours", "Antenna", ["spring, marked", "RF ANT (photo)"]),
}
EXT_TITLE, EXT_LINES = "TS1C iron", ["charges and heats", "from the dock"]
MCU_TITLE = "CH579M"
MCU_TEXT = [["WCH · Cortex-M0 · 32 MHz", "250 KB flash · 32 KB RAM", "QFN48"],
            ["Bluetooth LE 4.2 radio:", "central, one link"],
            ["USB: serial port in", "OpenWare, a disk in", "the stock firmware"]]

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
LC = {                       # line colours: signals by bus type, power rails by rail (shared with the other pages)
    "spi":   o(0.80, 0.150, 145),
    "i2c":   o(0.91, 0.060, 95),
    "adc":   o(0.82, 0.110, 195),
    "pwm":   o(0.74, 0.160, 350),
    "usb":   o(0.68, 0.150, 265),
    "cc":    o(0.68, 0.150, 265),
    "gpio":  o(0.62, 0.015, 255),
    "rf":    o(0.78, 0.120, 285),
    "ble":   o(0.78, 0.120, 285),
    "vbus":  o(0.82, 0.150, 80),
    "logic": o(0.90, 0.030, 240),
    "dock":  o(0.60, 0.190, 20),
}
K.FLOW.update({f"bus_{k}": v for k, v in LC.items()})          # named tokens: not off-palette
K.TH["EXTRA"] = tuple(K.TH.get("EXTRA", ())) + tuple(extra)
DASH = {"cc": "3 3", "ble": "8 5"}
POWER = ("vbus", "logic", "dock")
SIG_W, PWR_W, NODE_W = 2.0, 5.0, 6.0
TAG = 15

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
    if p[0] == q[0]:
        return (q[0], q[1] - n if q[1] > p[1] else q[1] + n)
    return (q[0] - n if q[0] > p[0] else q[0] + n, q[1])


def lw(kind):
    return NODE_W if kind == "node" else PWR_W if kind in POWER else SIG_W


def wire(pts, kind, a=False, b=True, tag=None, seg=None, at=0.5):
    """orthogonal wire through pts; heads at the start (a) and/or end (b); tag on segment `seg`
    (default: the longest) at fraction `at`. Journaled as an arrow, so the linter checks it."""
    col = LC[kind]
    w = lw(kind)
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
    r = r or (5.5 if kind in POWER + ("node",) else 4)
    K.add(f'<path d="M{x - r:.1f},{y:.1f} a{r:g},{r:g} 0 1,0 {2 * r:g},0 a{r:g},{r:g} 0 1,0 {-2 * r:g},0 z" '
          f'fill="{LC[kind]}"/>')


R = {}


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


SW_H, GLYPH_IN = 92, 30                    # switch blocks: power path this far from the edge facing the control


def switch_box(k, x, py, w, up):
    """a switch block whose power path runs at y = py; its control comes in from the top (up) or the bottom"""
    y = py - GLYPH_IN if up else py - (SW_H - GLYPH_IN)
    R[k] = K.box(x, y, w, SW_H, "pwr", name=B[k][1])
    return R[k]


def switch_body(k, py, up, col_in, col_out, flow="rl"):
    """switch symbol on the power path + the block's title and line in the other half.
    flow 'rl': power comes in on the right and leaves on the left; 'lr' the other way."""
    r = R[k]
    x0_, x1 = r["x"], r["x"] + r["w"]
    xl, xr, rad = x0_ + 44, x1 - 44, 4.5
    c_left, c_right = (col_out, col_in) if flow == "rl" else (col_in, col_out)
    K.add(f'<line x1="{x0_:.1f}" y1="{py:.1f}" x2="{xl - rad:.1f}" y2="{py:.1f}" stroke="{c_left}" stroke-width="4"/>')
    K.add(f'<line x1="{xr + rad:.1f}" y1="{py:.1f}" x2="{x1:.1f}" y2="{py:.1f}" stroke="{c_right}" stroke-width="4"/>')
    for cxx in (xl, xr):
        K.add(f'<path d="M{cxx - rad:.1f},{py:.1f} a{rad:g},{rad:g} 0 1,0 {2 * rad:g},0 a{rad:g},{rad:g} 0 1,0 '
              f'{-2 * rad:g},0 z" fill="{K.C["pwr"][1]}" stroke="{K.INK2}" stroke-width="2"/>')
    ly = py - 14 if up else py + 14
    K.add(f'<line x1="{xl + rad * 0.8:.1f}" y1="{py + (-1 if up else 1) * rad * 0.6:.1f}" x2="{xr - 3:.1f}" '
          f'y2="{ly:.1f}" stroke="{K.INK2}" stroke-width="2.4" stroke-linecap="round"/>')
    ty_ = r["y"] + r["h"] - 37 if up else r["y"] + 29
    K.text(x0_ + 16, ty_, B[k][1], role="card", color=K.C["pwr"][2])
    K.text(x0_ + 16, ty_ + 20, B[k][2][0], role="body", color=K.INK2)


def shunt_body(k, py, col):
    """a current-sense resistor on the power path at y = py (in on the left, out on the right) + title and line"""
    r = R[k]
    x0_, x1 = r["x"], r["x"] + r["w"]
    xm = (x0_ + x1) / 2
    K.add(f'<line x1="{x0_:.1f}" y1="{py:.1f}" x2="{xm - 22:.1f}" y2="{py:.1f}" stroke="{col}" stroke-width="4"/>')
    K.add(f'<line x1="{xm + 22:.1f}" y1="{py:.1f}" x2="{x1:.1f}" y2="{py:.1f}" stroke="{col}" stroke-width="4"/>')
    K.add(f'<rect x="{xm - 22:.1f}" y="{py - 7:.1f}" width="44" height="14" rx="2" fill="{K.C["pwr"][1]}" '
          f'stroke="{K.INK2}" stroke-width="2"/>')
    ty_ = r["y"] + r["h"] - 37
    K.text(x0_ + 16, ty_, B[k][1], role="card", color=K.C["pwr"][2])
    K.text(x0_ + 16, ty_ + 20, B[k][2][0], role="body", color=K.INK2)


def ext_box(x, y, w, h, title, lines):
    K.rect(x, y, w, h, None, K.INK2, 1.4, 10, "6 4", role="box", name=title)
    K.text(x + 16, y + 27, title, role="card", color=K.INK)
    for i, s in enumerate(lines):
        K.text(x + 16, y + 49 + 20 * i, s, role="body", color=K.INK2)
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
        elif kind == "zone":
            K.add(f'<rect x="{x:.1f}" y="{cy_ - 7:.1f}" width="16" height="14" rx="3" fill="none" '
                  f'stroke="{key}" stroke-width="1.6" stroke-dasharray="4 3"/>')
            x += 24
        elif kind == "line":
            dash = f' stroke-dasharray="{DASH[key]}"' if key in DASH else ""
            K.add(f'<line x1="{x:.1f}" y1="{cy_:.1f}" x2="{x + 30:.1f}" y2="{cy_:.1f}" stroke="{LC[key]}" '
                  f'stroke-width="{lw(key):g}"{dash}/>')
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
                           ("family", "ok", "analog, sensors"), ("family", "act", "actuators"),
                           ("family", "ours", "interface, clocks"), ("zone", K.INK2, "another device")])
legend_row(142, "Signals", [("line", "spi", "SPI"), ("line", "i2c", "I²C"), ("line", "adc", "ADC, analog"),
                            ("line", "pwm", "PWM"), ("line", "usb", "USB data"), ("line", "cc", "USB-C CC"),
                            ("line", "gpio", "GPIO"), ("line", "rf", "antenna feed"),
                            ("line", "ble", "Bluetooth LE")])
legend_row(168, "Power rails", [("line", "vbus", "USB-C VBUS"), ("line", "logic", "logic supply"),
                                ("line", "dock", "dock output")])
legend_row(194, "Arrows", [("dir", None, "direction"), ("both", None, "both ways"),
                           ("tap", None, "junction")])

# ============================================================================================ geometry
TOP_Y = 222
MCU = dict(x=710, w=260)
LEX = [MCU["x"] + 20 + 20 * i for i in range(3)]
REX = [MCU["x"] + 160 + 20 * i for i in range(4)]

# ---- top row: crystals and buzzer on the left; the display board (on its own flat cable) on the right
TOP_IN = 66                                # the display board's frame title sits above its blocks
left_top = [("x32m", 172), ("x32k", 192), ("buzz", 212)]
disp = [("btn", 186), ("enc", 166), ("oled", 196)]
TOP_H = max(need_h(k, w) for k, w in left_top + disp)
BY = TOP_Y + TOP_IN
DZW = sum(w for _, w in disp) + 20 * (len(disp) + 1)
DZX = W - M - DZW
# the buzzer sits right over its MCU exit, so its line runs straight up; the second crystal halfway between
XBZ = MCU["x"] + 60
blk("x32m", M, BY, 172, TOP_H)
blk("buzz", XBZ - 106, BY, 212, TOP_H)
blk("x32k", (M + 172 + XBZ - 106) / 2 - 96, BY, 192, TOP_H)
x0 = DZX + 20
for k, w in disp:
    blk(k, x0, BY, w, TOP_H)
    x0 += w + 20
top_bot = BY + TOP_H
zone_frame(DZX, TOP_Y, DZW, top_bot + 18 - TOP_Y, "Display board", "on a flat cable to the main board")
LANES = [top_bot + 18 + 30 + 32 * i for i in range(4)]       # 0 = highest
MCU["y"] = LANES[-1] + 30

# ---- power: USB-C VBUS runs left, feeds the logic supply at a tap, then goes down the channel to the dock path
ZTOP_L = MCU["y"] + 2
CH, XT = 58, 244
CNX, CNW = 384, 150
blk("logic", 120, ZTOP_L + 62, 236, need_h("logic", 236))
y_lg = R["logic"]["y"] + 26
CN_H = need_h("usbc", CNW)
y_usb = Bt("logic") + 44
blk("usbc", CNX, y_usb - CN_H / 2, CNW, CN_H)
blk("pd", 400, Bt("usbc") + 54, 150, need_h("pd", 150))
y_pb3 = Bt("pd") + 24
y_pa9 = y_pb3 + 32
blk("clim", 120, y_usb + 40, 214, need_h("clim", 214))
ZBOT_L = y_pa9 + 30

# ---- right column: dock sensor and antenna; the iron sits under the antenna, at the end of the dock path
RX, RW = 1340, 220
y0 = MCU["y"] + 50
RH = max(need_h(k, RW) for k in ("sens", "ant"))
blk("sens", RX, y0, RW, RH)
blk("ant", RX, y0 + RH + 34, RW, RH)

# ---- MCU
MB = max(y_pa9, cy("ant")) + 22
MCU["h"] = MB - MCU["y"]
zone_frame(40, ZTOP_L, 536, ZBOT_L - ZTOP_L, "Power", "no battery; VBUS up to 12 V in OpenWare, 20 V in the stock firmware")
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
MBt = MB + 2

# ---- notes under the right-hand lines: top 26 px under the antenna feed's tag
NX = MR + 24
NW = RX - 24 - NX
paras = [wrap(n, NW - 2 * K.ZONE_PAD, K.T["body"][0]) for n in NOTES]
NH = K.ZONE_PAD + 30 + 21 * sum(len(p_) for p_ in paras) + 10 * (len(paras) - 1) + 8
NY = cy("ant") + 26
CONT_H = need_h("cont", 160)

# ---- dock path along the bottom: shunt -> switch -> contacts -> the iron
BAND_Y = max(max(MB, ZBOT_L) + 30 + GLYPH_IN + 40, NY + NH + 16 + CONT_H / 2)
R["shunt"] = K.box(150, BAND_Y - GLYPH_IN, 170, SW_H, "pwr", name=B["shunt"][1])
switch_box("swdock", MCU["x"] + 30, BAND_Y, 190, True)
blk("cont", 1110, BAND_Y - CONT_H / 2, 160, CONT_H)
IRON = ext_box(RX, BAND_Y - CONT_H / 2, RW, CONT_H, EXT_TITLE, EXT_LINES)
R["iron"] = IRON
shunt_body("shunt", BAND_Y, LC["vbus"])
switch_body("swdock", BAND_Y, True, LC["vbus"], LC["dock"], flow="lr")

# ---- notes
K.rect(NX, NY, NW, NH, None, K.N["grid"], K.SW_ZONE, K.RX_ZONE, role="box", name="notes")
K.text(NX + K.ZONE_PAD, NY + K.ZONE_PAD + 14, "Notes", role="panel", color=K.MUTED)
ty = NY + K.ZONE_PAD + 40
for p_ in paras:
    for s_ in p_:
        K.text(NX + K.ZONE_PAD, ty, s_, role="body", color=K.INK2)
        ty += 21
    ty += 10

# ============================================================================================ wires
# ---- power
wire([(L("usbc"), y_usb), (CH, y_usb), (CH, BAND_Y), (L("shunt"), BAND_Y)], "vbus", tag="USB-C VBUS", seg=0,
     at=0.20)
wire([(XT, y_usb), (XT, Bt("logic"))], "vbus")
wire([(Rr("logic"), y_lg), (ML, y_lg)], "logic", tag="logic supply", at=0.55)
wire([(Rr("shunt"), BAND_Y), (L("swdock"), BAND_Y)], "vbus", tag="VBUS to the dock", at=0.5)
wire([(Rr("swdock"), BAND_Y), (L("cont"), BAND_Y)], "dock", tag="dock output", at=0.5)
wire([(Rr("cont"), BAND_Y), (L("iron"), BAND_Y)], "dock")
dot(XT, y_usb, "vbus")

# ---- power-side signals
wire([(Rr("usbc"), y_usb), (ML, y_usb)], "usb", a=True, tag="USB PB10/PB11")
xcc = (R["pd"]["x"] + R["usbc"]["x"] + R["usbc"]["w"]) / 2
wire([(xcc, Bt("usbc")), (xcc, T("pd"))], "cc", a=True, tag="CC")
wire([(Rr("pd"), cy("pd", 0.30)), (ML, cy("pd", 0.30))], "i2c", a=True, tag="I²C PB1/PB2")
wire([(Rr("pd"), cy("pd", 0.72)), (ML, cy("pd", 0.72))], "gpio", tag="INT PB0")
# the current limit's lines come from under the PD chip and turn up into it: the farther turn takes the lower line
wire([(ML, y_pb3), (cx("clim", 0.78), y_pb3), (cx("clim", 0.78), Bt("clim"))], "pwm", tag="PWM PB3 · 10 kHz",
     seg=0, at=0.4)
wire([(cx("clim", 0.30), Bt("clim")), (cx("clim", 0.30), y_pa9), (ML, y_pa9)], "gpio",
     tag="GPIO PA9 · overload", seg=1, at=0.6)
wire([(cx("swdock"), MBt), (cx("swdock"), T("swdock"))], "gpio", tag="GPIO PB9 · 1 = on", at=0.45)

# ---- right column
wire([(L("sens"), cy("sens", 0.32)), (MR, cy("sens", 0.32))], "gpio", tag="GPIO PA2")
wire([(L("sens"), cy("sens", 0.70)), (MR, cy("sens", 0.70))], "adc", tag="ADC PA4")
wire([(MR, cy("ant")), (L("ant"), cy("ant"))], "rf", a=True, tag="RF · ANT pin")
wire([(cx("ant"), Bt("ant")), (cx("iron"), T("iron"))], "ble", a=True, tag="Bluetooth LE · central")

# ---- top: staircases from the MCU top
left = [("x32m", "gpio", "X32MI / X32MO", "both"),
        ("x32k", "gpio", "PA10 / PA11", "both")]
for i, (k, kind, tag, d) in enumerate(left):
    lane = LANES[2 - i]
    wire([(LEX[i], MT), (LEX[i], lane), (cx(k), lane), (cx(k), Bt(k))], kind, a=d in ("in", "both"),
         b=d in ("out", "both"), tag=tag, seg=1, at=0.5)
ytag = top_bot + 34                        # above the crystals' lanes, where only the buzzer's line runs
wire([(XBZ, MT), (XBZ, Bt("buzz"))], "pwm", tag="PWM PB19 · 4 kHz", at=(MT - ytag) / (MT - Bt("buzz")))
right = [(cx("btn"), Bt("btn"), "gpio", "GPIO PA0, PA1", "in"),
         (cx("enc"), Bt("enc"), "gpio", "GPIO PA5, PA6", "in"),
         (R["oled"]["x"] + 50, Bt("oled"), "gpio", "RES PA12 · D/C PB17 · CS PB18", "out"),
         (R["oled"]["x"] + 146, Bt("oled"), "spi", "SPI0 8 MHz · SCK PA13, MOSI PA14", "out")]
for i, (tx, ty_, kind, tag, d) in enumerate(right):
    lane = LANES[i]
    wire([(REX[i], MT), (REX[i], lane), (tx, lane), (tx, ty_)], kind, a=d in ("in", "both"),
         b=d in ("out", "both"), tag=tag, seg=1, at=0.5)

# ============================================================================================ out
H = int(max(Bt("swdock"), Bt("iron")) + M)
res = K.write(os.path.join(OUT, f"{NAME}.svg"), W, H, show_warn=40)

# The site shows the SVG through <img>, where the visitor's browser has no IBM Plex: a copy with the text as
# outlines, drawn by rsvg-convert with the kit's own font files, looks the same everywhere.
paths = os.path.join(ROOT, "img", f"{NAME}.svg")
subprocess.run(["rsvg-convert", "-f", "svg", "-o", paths, res["svg"]], env=K.font_env(), check=True)
with open(paths, encoding="utf-8") as fh:
    svg = fh.read()
svg = re.sub(r"(-?\d+\.\d)\d+", r"\1", svg)                 # cairo writes 6 decimals; 0.1 px is plenty
svg = re.sub(r"rgb\(([\d.]+)%, ([\d.]+)%, ([\d.]+)%\)",
             lambda m: "#%02x%02x%02x" % tuple(round(float(v) * 2.55) for v in m.groups()), svg)
with open(paths, "w", encoding="utf-8") as fh:
    fh.write(svg)
print(f"paths:   {paths} ({os.path.getsize(paths) // 1024} KB, text as outlines)")
