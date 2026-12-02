#!/usr/bin/env python3
"""TS1C iron hardware block diagram for https://openware-project.github.io/ts1c-iron.html

Facts: openware_site/.hqc/inbox/.../ts1c-iron-hw.md (the summary the ts1c_fw session wrote), ts1c-iron.html,
diagrams/ts1c-iron.dot. Drawn: what the summary marks as measured on the bench, seen in the stock firmware, done by
OpenWare's own code or seen on the photos; guesses and unchecked claims stay off the picture.
Same theme, block families and line colours as the MHP50 diagram, so the device pages look alike.
make diagrams  ->  img/ts1c-iron.svg (text as outlines, for the site); build/diagrams/: SVG with text, PNG, preview, lint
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

NAME = "ts1c-iron"
# ============================================================================================ facts
TITLE = "TS1C iron — block diagram"
SUBTITLE = ("Miniware TS1C cordless iron, hardware H1.60 · pins and buses as the firmware drives them; "
            "the board was not traced")
NOTES = ["OpenWare heats from the supercapacitor (SC8815 in reverse, 12 V on the node) or straight from the "
         "input: in the dock, on USB-C at 9–12 V, and idling at 150 °C on 5 V.",
         "Apparently no accelerometer: the stock firmware polls 0x32 on I²C1; only the PD chip answers.",
         "Not drawn: the 3.3 V rail (not identified), the antenna (not on the photos), PA6 / PWM4 (held off), "
         "PB2 / PWM8 (unused)."]

# block id -> (family, title, lines)
B = {
    # top row
    "x32m":  ("ours", "32 MHz crystal", ["system clock;", "the core at 32 MHz"]),
    "x32k":  ("ours", "32.768 kHz crystal", ["clock for the RTC", "and Bluetooth"]),
    "hold":  ("pwr", "Power hold", ["circuit not identified;", "USB-C 5 V turns it on"]),
    "boost": ("ours", "BOOST button", ["on the handle,", "low when pressed"]),
    "led":   ("act", "Tail LED", ["in the tail,", "shows the charge"]),
    # power inputs
    "dock":  ("pwr", "Dock contacts", ["two, power from", "the station"]),
    "swdock": ("pwr", "Dock switch", ["WSD4066DN (photo)"]),
    "pd":    ("pwr", "ET7301BY", ["FUSB302 clone,", "USB PD sink"]),
    "usbc":  ("pwr", "USB-C", ["in the tail:", "power, data, CC"]),
    "swusb": ("pwr", "USB-C switch", ["part not identified"]),
    # energy store
    "sc":    ("pwr", "SC8815", ["bidirectional buck-boost,", "2.2 µH inductor; reads", "V and I on both sides"]),
    "cap":   ("pwr", "Supercapacitor", ["LIC1840Q3R8757,", "750 F, 3.8 V; used", "from 2.6 to 4.1 V"]),
    "ntc":   ("ok", "Supercap NTC", ["charging stops", "above 50 °C"]),
    # heating
    "cj":    ("ok", "Cold-junction NTC", ["in the handle,", "25.6 °C at room"]),
    "tcamp": ("ok", "Thermocouple amp", ["part not identified"]),
    "isrc":  ("ok", "Current source", ["tip resistance,", "read on PA15"]),
    "swheat": ("pwr", "Heater switch", ["part not identified"]),
    "tc":    ("ok", "Thermocouple", ["tip temperature"]),
    "heat":  ("act", "Heater", ["≈ 4.2 Ω (4.10–4.19 Ω", "measured); the stock", "firmware heats only a", "tip of 3–7 Ω; OpenWare", "pulses up to 200 ms"]),
}
EXT_TITLE, EXT_LINES = "TS1C station", ["or a phone app"]
NODE_TITLE = "VBUS node"
NODE_SUB = "USB-C, dock, SC8815 and heater switch meet here"
USB_NOTE = ["With PB4 off, a path around this switch", "still feeds the node (not identified)."]
MCU_TITLE = "CH579M"
MCU_TEXT = [["WCH · Cortex-M0 · 32 MHz", "250 KB flash · 32 KB RAM", "QFN48"],
            ["Bluetooth LE 4.2 radio:", "peripheral, one link"],
            ["USB: serial port in OpenWare;", "stock: only the loader's disk"]]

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
LC = {                       # line colours: signals by bus type, power rails by rail (shared with the MHP50 page)
    "i2c":   o(0.91, 0.060, 95),
    "adc":   o(0.82, 0.110, 195),
    "pwm":   o(0.74, 0.160, 350),
    "usb":   o(0.68, 0.150, 265),
    "cc":    o(0.68, 0.150, 265),
    "gpio":  o(0.62, 0.015, 255),
    "ble":   o(0.78, 0.120, 285),
    "vbus":  o(0.82, 0.150, 80),
    "dock":  o(0.60, 0.190, 20),
    "node":  o(0.73, 0.170, 50),
    "cell":  o(0.74, 0.130, 165),
}
NODE_FILL = o(0.30, 0.060, 50)
TIP_ZONE = K.F["attention"]["solid"]
K.FLOW.update({f"bus_{k}": v for k, v in LC.items()})          # named tokens: not off-palette
K.TH["EXTRA"] = tuple(K.TH.get("EXTRA", ())) + (NODE_FILL,) + tuple(extra)
DASH = {"cc": "3 3", "ble": "8 5"}
POWER = ("vbus", "dock", "cell")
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
    for w_ in s.split():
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
                           ("family", "ours", "button, clocks"),
                           ("zone", TIP_ZONE, "tip"), ("zone", K.INK2, "another device")])
legend_row(142, "Signals", [("line", "i2c", "I²C"), ("line", "adc", "ADC, analog"), ("line", "pwm", "PWM"),
                            ("line", "usb", "USB data"), ("line", "cc", "USB-C CC"), ("line", "gpio", "GPIO"),
                            ("line", "ble", "Bluetooth LE")])
legend_row(168, "Power rails", [("line", "vbus", "USB-C VBUS"), ("line", "dock", "dock input"),
                                ("line", "node", "VBUS node, heater"), ("line", "cell", "supercapacitor")])
legend_row(194, "Arrows", [("dir", None, "direction"), ("both", None, "both ways"),
                           ("tap", None, "junction")])

# ============================================================================================ geometry
TOP_Y = 222
MCU = dict(x=710, w=260)
LEX = [MCU["x"] + 20 + 20 * i for i in range(3)]
REX = [MCU["x"] + 200 + 20 * i for i in range(2)]

# ---- top row: crystals and power hold on the left; the other end of the radio link straight above the MCU;
# button and LED on the right
left_top = [("x32m", 172), ("x32k", 176), ("hold", 196)]
right_top = [("boost", 170), ("led", 170)]
EXT_W = 196
TOP_H = max(need_h(k, w) for k, w in left_top + right_top)
gap = (MCU["x"] - 20 - M - sum(w for _, w in left_top)) / 2
x0 = M
for k, w in left_top:
    blk(k, x0, TOP_Y, w, TOP_H)
    x0 += w + gap
x0 = MCU["x"] + MCU["w"] + 10
gap = (W - M - x0 - sum(w for _, w in right_top)) / 2
for k, w in right_top:
    x0 += gap
    blk(k, x0, TOP_Y, w, TOP_H)
    x0 += w
EXT = dict(x=MCU["x"] + MCU["w"] / 2 - EXT_W / 2, y=TOP_Y, w=EXT_W, h=TOP_H)
K.rect(EXT["x"], EXT["y"], EXT["w"], EXT["h"], None, K.INK2, 1.4, 10, "6 4", role="box", name=EXT_TITLE)
K.text(EXT["x"] + 16, EXT["y"] + 27, EXT_TITLE, role="card", color=K.INK)
for i, s in enumerate(EXT_LINES):
    K.text(EXT["x"] + 16, EXT["y"] + 49 + 20 * i, s, role="body", color=K.INK2)
R["ext"] = EXT

top_bot = TOP_Y + TOP_H
LANES = [top_bot + 30 + 32 * i for i in range(3)]       # 0 = highest
MCU["y"] = LANES[-1] + 30

# ---- power inputs: two rows, right to left, connector -> sense tap -> through its switch -> the node channel
ZTOP_L = MCU["y"] + 2
CH, SWX, SWW = 58, 78, 166
XT, CNX, CNW = 280, 412, 146
y_pb8 = ZTOP_L + 72
y_pa2 = y_pb8 + 32
y_a1 = y_pa2 + 32
y_r1 = y_a1 + 62
CN_H = max(need_h("dock", CNW), need_h("usbc", CNW))
blk("dock", CNX, y_r1 - CN_H / 2, CNW, CN_H)
switch_box("swdock", SWX, y_r1, SWW, True)
blk("pd", 426, Bt("dock") + 24, 150, need_h("pd", 150))
blk("usbc", CNX, Bt("pd") + 54, CNW, CN_H)
y_r2 = R["usbc"]["y"] + CN_H / 2
switch_box("swusb", SWX, y_r2, SWW, False)
y_a2 = Bt("usbc") + 16
y_pb4 = y_a2 + 32
ZBOT_L = y_pb4 + 32

# ---- heating column + tip
HX, HW_ = 1114, 176
TZX = 1320
GX, GW = TZX + 20, 1560 - TZX - 40
y0 = MCU["y"] + 50
RH = max(need_h(k, HW_) for k in ("cj", "tcamp", "isrc"))
blk("cj", HX, y0, HW_, RH)
blk("tcamp", HX, y0 + RH + 16, HW_, RH)
blk("isrc", HX, y0 + 2 * (RH + 16), HW_, RH)
y_pb1 = Bt("isrc") + 22
y_pa3 = y_pb1 + 32
py_h = y_pa3 + 28 + GLYPH_IN
switch_box("swheat", HX, py_h, HW_, True)
blk("tc", GX, R["tcamp"]["y"], GW, RH)
HEAT_Y = R["isrc"]["y"]
blk("heat", GX, HEAT_Y, GW, max(need_h("heat", GW), py_h + 22 - HEAT_Y))
TZTOP = R["tcamp"]["y"] - 50
zone_frame(TZX, TZTOP, 1560 - TZX, Bt("heat") + 16 - TZTOP, "Tip", color=TIP_ZONE, dashed=True, width=1.6)

# ---- MCU
MB = max(y_pb4, y_pa3) + 22
MCU["h"] = MB - MCU["y"]
zone_frame(40, ZTOP_L, 556, ZBOT_L - ZTOP_L, "Power inputs", "OpenWare: USB-C wins over the dock")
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

# ---- energy store under the MCU, then the node plate
BL1 = max(MB, ZBOT_L) + 30
BL2 = BL1 + 32
BAND = BL2 + 24
SCX, SCW = 168, 236
blk("sc", SCX, BAND, SCW, need_h("sc", SCW))
blk("cap", 580, BAND, 200, need_h("cap", 200))
blk("ntc", 808, BAND, 146, need_h("ntc", 146))
PLATE = dict(x=40, y=max(Bt("sc"), Bt("cap")) + 76, h=46)
X_FEED = 1040
PLATE["w"] = X_FEED + 30 - PLATE["x"]
K.rect(PLATE["x"], PLATE["y"], PLATE["w"], PLATE["h"], NODE_FILL, LC["node"], 1.6, 7, role="box", name=NODE_TITLE)
pcx = 640
K.text(pcx, PLATE["y"] + 20, NODE_TITLE, role="card", color=LC["node"], anchor="middle")
K.text(pcx, PLATE["y"] + 38, NODE_SUB, role="small", color=K.INK2, anchor="middle")

switch_body("swdock", y_r1, True, LC["dock"], LC["node"])
switch_body("swusb", y_r2, False, LC["vbus"], LC["node"])
switch_body("swheat", py_h, True, LC["node"], LC["node"], flow="lr")

# ============================================================================================ wires
pt = PLATE["y"] - 2
# ---- power inputs: connector -> tap -> switch -> node channel -> plate
AT_IN = (CNX - 2 - (XT + CNX - 2) / 2) / (CNX - 2 - (SWX + SWW + 2))   # tag halfway between tap and connector
wire([(L("dock"), y_r1), (Rr("swdock"), y_r1)], "dock", tag="dock input", seg=0, at=AT_IN)
wire([(L("usbc"), y_r2), (Rr("swusb"), y_r2)], "vbus", tag="USB-C VBUS", seg=0,
     at=AT_IN - 5 / (CNX - 2 - (SWX + SWW + 2)))      # the wider tag 5 px right, clear of the tap dot
wire([(L("swdock"), y_r1), (CH, y_r1), (CH, pt)], "node")
wire([(L("swusb"), y_r2), (CH, y_r2)], "node", b=False)
dot(CH, y_r2, "node")
# ---- the SC8815 moves energy both ways: node <-> SC8815 <-> supercapacitor
xa, xb = SCX + 52, SCX + SCW - 64
wire([(xa, pt), (xa, Bt("sc"))], "node", tag="charge")
wire([(xb, Bt("sc")), (xb, pt)], "node", tag="reverse · 12 V")
ya, yb = cy("sc", 0.36), cy("sc", 0.74)
wire([(Rr("sc"), ya), (L("cap"), ya)], "cell", tag="4.1 V · 3.05 A")
wire([(L("cap"), yb), (Rr("sc"), yb)], "cell", tag="≤ 9.96 A")
# ---- node -> heater switch -> heater
wire([(X_FEED, pt), (X_FEED, py_h), (L("swheat"), py_h)], "node", tag="to the heater", seg=0, at=0.5)
wire([(Rr("swheat"), py_h), (L("heat"), py_h)], "node")

# ---- power-side signals (left zone)
wire([(ML, y_pb8), (SWX + 40, y_pb8), (SWX + 40, T("swdock"))], "gpio", tag="latch PB8", seg=0, at=0.62)
wire([(ML, y_pa2), (SWX + 92, y_pa2), (SWX + 92, T("swdock"))], "pwm", tag="PWM PA2 · 500 Hz, 1 %", seg=0, at=0.3)
wire([(XT, y_r1), (XT, y_a1), (ML, y_a1)], "adc", tag="ADC PA12 · ÷11", seg=1, at=0.76)
xcc = (R["pd"]["x"] + R["usbc"]["x"] + R["usbc"]["w"]) / 2
wire([(xcc, T("usbc")), (xcc, Bt("pd"))], "cc", a=True, tag="CC")
wire([(Rr("pd"), cy("pd", 0.30)), (ML, cy("pd", 0.30))], "i2c", a=True, tag="I²C1 PB9/PA7")
wire([(Rr("pd"), cy("pd", 0.72)), (ML, cy("pd", 0.72))], "gpio", tag="INT PB13")
wire([(Rr("usbc"), y_r2), (ML, y_r2)], "usb", a=True, tag="USB PB10/PB11")
wire([(XT, y_r2), (XT, y_a2), (ML, y_a2)], "adc", tag="ADC PA5 · ÷11", seg=1, at=0.76)
wire([(ML, y_pb4), (cx("swusb"), y_pb4), (cx("swusb"), Bt("swusb"))], "gpio", tag="GPIO PB4", seg=0, at=0.2)
dot(XT, y_r1, "dock")
dot(XT, y_r2, "vbus")
for i, s in enumerate(USB_NOTE):
    K.text(SWX, T("swusb") - 32 + 18 * i, s, role="small", color=K.MUTED)

# ---- heating
wire([(L("cj"), cy("cj")), (MR, cy("cj"))], "adc", tag="ADC PA4")
wire([(L("tc"), cy("tc")), (Rr("tcamp"), cy("tc"))], "adc")
wire([(L("tcamp"), cy("tcamp")), (MR, cy("tcamp"))], "adc", tag="ADC PA15")
wire([(MR, cy("isrc")), (L("isrc"), cy("isrc"))], "gpio", tag="GPIO PB0")
wire([(Rr("isrc"), cy("isrc")), (L("heat"), cy("isrc"))], "adc")
wire([(MR, y_pb1), (HX + 140, y_pb1), (HX + 140, T("swheat"))], "pwm", tag="PWM PB1 · limiter", seg=0, at=0.45)
wire([(MR, y_pa3), (HX + 36, y_pa3), (HX + 36, T("swheat"))], "pwm", tag="PWM PA3 · 100 kHz", seg=0, at=0.5)

# ---- energy store signals: a staircase from the MCU bottom
wire([(LEX[0], MBt), (LEX[0], BL1), (xa + 40, BL1), (xa + 40, T("sc"))], "i2c", a=True, tag="I²C2 PB16/PB17",
     seg=1, at=0.5)
wire([(LEX[1], MBt), (LEX[1], BL2), (xb - 10, BL2), (xb - 10, T("sc"))], "gpio", tag="PSTOP PB14 · /CE PB15",
     seg=1, at=0.5)
wire([(cx("ntc"), T("ntc")), (cx("ntc"), MBt)], "adc", tag="ADC PA8", at=0.5)

# ---- top: staircases from the MCU top
left = [("x32m", "gpio", "X32MI / X32MO", "both"),
        ("x32k", "gpio", "PA10 / PA11", "both"),
        ("hold", "gpio", "GPIO PA9", "out")]
for i, (k, kind, tag, d) in enumerate(left):
    lane = LANES[len(left) - 1 - i]
    wire([(LEX[i], MT), (LEX[i], lane), (cx(k), lane), (cx(k), Bt(k))], kind, a=d in ("in", "both"),
         b=d in ("out", "both"), tag=tag, seg=1, at=0.5)
right = [("boost", "gpio", "GPIO PA0", "in"),
         ("led", "gpio", "GPIO PB12", "out")]
for i, (k, kind, tag, d) in enumerate(right):
    lane = LANES[i]
    wire([(REX[i], MT), (REX[i], lane), (cx(k), lane), (cx(k), Bt(k))], kind, a=d in ("in", "both"),
         b=d in ("out", "both"), tag=tag, seg=1, at=0.5)
wire([(cx("ext"), MT), (cx("ext"), Bt("ext"))], "ble", a=True, tag="Bluetooth LE", at=0.5)

# ---- notes in the free corner under the tip: where the heat comes from, what is not on the picture
NX, NW = HX, W - M - HX
paras = [wrap(n, NW - 2 * K.ZONE_PAD, K.T["body"][0]) for n in NOTES]
NH = K.ZONE_PAD + 30 + 21 * sum(len(p_) for p_ in paras) + 10 * (len(paras) - 1) + 8
NY = min(BAND, PLATE["y"] + PLATE["h"] - NH)
NH = PLATE["y"] + PLATE["h"] - NY
K.rect(NX, NY, NW, NH, None, K.N["grid"], K.SW_ZONE, K.RX_ZONE, role="box", name="notes")
K.text(NX + K.ZONE_PAD, NY + K.ZONE_PAD + 14, "Notes", role="panel", color=K.MUTED)
ty = NY + K.ZONE_PAD + 40
for p_ in paras:
    for s_ in p_:
        K.text(NX + K.ZONE_PAD, ty, s_, role="body", color=K.INK2)
        ty += 21
    ty += 10

# ============================================================================================ foot
H = int(PLATE["y"] + PLATE["h"] + M)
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
