#!/usr/bin/env python3
"""TS1C boot diagram (station and iron, one chain): the Miniware loader, the OpenWare loader and the app — what lives
where in flash, who starts whom, who writes what. For the TS1C pages of https://openware-project.github.io/

Facts: openware_site/.hqc/inbox/ba59b9f8-.../ts1c-boot.md (the summary the ts1c_fw session wrote at v0.7.0, labels
замер / разбор стока / код OpenWare / даташит / не проверено). Station and iron differ in the ident string, the disk
button and the iron's power hold on PA9; those are labels. The normal update path is USB without buttons
(ts1c.py flash: our loader writes the app; ts1c.py flash-loader since v0.7.0: the app writes our loader); the Miniware
disk is drawn to the side, as the first install and the way back.
make diagrams  ->  img/ts1c-boot.svg (text as outlines, for the site); build/diagrams/: SVG with text, PNG, preview, lint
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

NAME = "ts1c-boot"
NB = " "
# ============================================================================================ facts
TITLE = "TS1C — how it boots"
SUBTITLE = "One chain for station and iron on the CH579M: who lives where, starts whom, writes what"

STOCK_TITLE = "Stock firmware"
STOCK = [("data", "Reset", []), ("pwr", "Miniware loader", ["same two checks"]),
         ("pwr", "Stock app", ["at 0x4000"])]
STOCK_NOTE = ("Updates only on the disk. Iron: button held on "
              f"USB-C at 4.0–6.8{NB}V starves the watchdog into it.")
NOTES = [f"An image becomes bootable last: the app's first 64{NB}bytes, the loader's 0x4300 string.",
         "No way from the app into the disk but the button."]
UNCHECKED = ["A reset mid flash-loader (should open the disk).",
             "The iron's Miniware loader (never dumped).",
             "PA9 alone holding the iron's power."]

ROM = ("WCH ROM loader?", ["may run before 0x0"])
MW = ("pwr", "Miniware loader", ["at 0x0 · 32 MHz"])
D1 = ("Button held?", ["read once; station: B on", "PA1, iron: the handle one"])
D2 = ("String at 0x4300?", ["the only check, 18 bytes:", "“TS1C Pedestal APP” or", "“TS1C Controler APP”"])
DISK = ("act", "USB disk TS1C_DFU", ["iron: TS1C_xxxx. Install:", "loader + app in one HEX,",
                                     "copied twice (.ERR, .RDY),", "no read-back, re-plug"])
LOADER = ("ok", "OpenWare loader", ["0x4000 · 8 KB; Miniware", "takes it for the app.", "Staying, it is a USB",
                                   "serial port: commands,", "log, fault record. Iron:", "drops PA9 after 7 s of",
                                   "USB suspend"])
D4 = ("Stay in the loader?", ["LOAD in NOINIT;", "the app not valid;", "after a watchdog reset,",
                              "the host within 5 s"])
APP = ("ours", "OpenWare app", ["0x6000 · ≈226 KB", "valid: SP in RAM, Thumb", "entry in [0x6000,",
                                "0x3E800). Starts with the", "watchdog on. Iron: drops", "PA9 after 7 s with no",
                                "USB-C, dock or BLE"])

MAP_TITLE = "Flash · CH579M · not to scale"
MAP_SUB = f"250{NB}KB code + 2{NB}KB data + 4{NB}KB ROM"
# key, family, title, lines, minimum height (roughly by size)
REGIONS = [("r_mw", "pwr", "Miniware loader", [f"0x0 · 16{NB}KB", "never written; its disk",
                                               "refuses below 0x4000"], 96),
           ("r_ld", "ok", "OpenWare loader", [f"0x4000 · 8{NB}KB, string at", "0x4300; written by the app,",
                                              "once by the disk"], 96),
           ("r_app", "ours", "OpenWare app", [f"0x6000 · ≈226{NB}KB", "written by our loader;",
                                              f"skips 512{NB}B at 0xFA00, a row", "the bench iron can't program"], 170),
           ("r_df", "data", "DataFlash", [f"0x3E800 · 2{NB}KB", "station settings, by the", "app"], 60),
           ("r_rom", "data", "WCH ROM loader", [f"0x3F000 · 4{NB}KB", "unused"], 60),
           ("r_inf", "data", "InfoFlash", [f"0x40000 · 1{NB}KB", "config; MAC at 0x40608"],
            60)]
RAM_T = f"RAM · 32{NB}KB"
RAM_CARDS = [("data", f"Vectors · 0x20000000 · 256{NB}B", ["Miniware forwards", "exceptions here"]),
             ("ok", f"NOINIT · 0x20007000 · 2{NB}KB", ["survives resets, not power-off:", "LOAD, fault record, 1 KB log"])]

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
      "back": o(0.80, 0.150, 75),         # back through a chip reset
      "unk": o(0.66, 0.010, 255),         # not checked
      "wdisk": o(0.68, 0.170, 25),        # written by the Miniware disk
      "wload": o(0.80, 0.150, 150),       # written by the OpenWare loader
      "wapp": o(0.74, 0.120, 245)}        # written by the OpenWare app
K.FLOW.update({f"boot_{k}": v for k, v in LC.items()})
K.TH["EXTRA"] = tuple(K.TH.get("EXTRA", ())) + (HEX_FILL,) + tuple(extra)
DASH = {"wdisk": "7 4", "wload": "7 4", "wapp": "7 4", "unk": "2 4"}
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
    K._j("lines", polys=[list(pts)], arrow=b or a, stroke=col)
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


def dcard(key, spec, x, y, w):
    """a block that may not be there: dotted border, no fill"""
    title, lines = spec
    h = 44 + 20 * len(lines) + 4
    K.rect(x, y, w, h, None, LC["unk"], 1.6, 10, "2 4", role="box", name=title)
    K.text(x + 16, y + 27, title, role="card", color=K.INK2)
    for i, s in enumerate(lines):
        K.text(x + 16, y + 49 + 20 * i, s, role="body", color=K.INK2)
    R[key] = dict(x=x, y=y, w=w, h=h)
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
        elif kind == "unk":
            K.add(f'<rect x="{x:.1f}" y="{cy_ - 7:.1f}" width="16" height="14" rx="3" fill="none" '
                  f'stroke="{LC["unk"]}" stroke-width="1.6" stroke-dasharray="2 3"/>')
            K.add(f'<line x1="{x + 22:.1f}" y1="{cy_:.1f}" x2="{x + 44:.1f}" y2="{cy_:.1f}" stroke="{LC["unk"]}" '
                  f'stroke-width="2.4" stroke-dasharray="{DASH["unk"]}"/>')
            x += 52
        K.text(x, y, s, role="small", color=K.INK2)
        x += K.tw(s, K.T["small"][0]) + 26


legend_row(116, "Blocks", [("family", "pwr", "Miniware code"), ("family", "ok", "OpenWare loader"),
                           ("family", "ours", "OpenWare app"), ("family", "data", "data"),
                           ("family", "act", "USB disk"), ("hex", None, "decision")])
legend_row(142, "Starts", [("line", "flow", "start after a reset"), ("line", "back", "back via a reset"),
                           ("unk", None, "not checked")])
legend_row(168, "Writes", [("line", "wload", "our loader writes"), ("line", "wapp", "the app writes"),
                           ("line", "wdisk", "the disk writes")])

# ============================================================================================ geometry
TOP = 236
LCX, LCW = 40, 250                         # left column: notes, not checked
SX = 490                                   # the start spine
HW, BW = 320, 260
DX, DW_ = 740, 270                         # the Miniware disk
MX, MW_ = 1270, 290                        # flash map

# ---- spine: reset -> Miniware loader -> two checks
K.rect(SX - 110, TOP, 220, 36, K.C["data"][1], K.C["data"][0], 1.4, 18, role="box", name="reset")
K.text(SX, TOP + 23, "Reset or power-on", role="card", color=K.INK, anchor="middle")
R["reset"] = dict(x=SX - 110, y=TOP, w=220, h=36)
card("mw", MW, SX - BW / 2, TOP + 70, BW)
hexa("d1", D1, SX, Bt("mw") + 34 + 45, HW, 90)
hexa("d2", D2, SX, Bt("d1") + 38 + 95, HW, 110)
dcard("rom", ROM, DX, TOP - 6, DW_)

# ---- the update loop: our loader <-> the app, the stay decision between them
LY = Bt("d2") + 96
y_wl = LY + 30                             # loader writes the app
y_wa = LY + 64                             # the app writes the loader
D4X, D4W, D4H = 790, 262, 128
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

# ---- the Miniware disk
dh = K.card_h(DW_, DISK[1], DISK[2])
DY0 = cy("d1") - 34
card("disk", DISK, DX, DY0, DW_, dh)
K.rect(DX - 18, DY0 - 50, DW_ + 36, dh + 66, None, LC["wdisk"], 1.4, K.RX_ZONE, "7 5", role="box",
       name="disk zone")
K.text(DX, DY0 - 18, "Once, and the way back", role="panel", color=LC["wdisk"])

# ---- flash map, RAM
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
chs = [K.card_h(MW_ - 32, t, ls) for _, t, ls in RAM_CARDS]
RH = 44 + sum(chs) + 16 * (len(chs) - 1) + 18
K.box(MX, RY, MW_, RH, "data", name=RAM_T)
K.text(MX + 16, RY + 27, RAM_T, role="card", color=K.C["data"][2])
yy = RY + 44
for i, (spec, ch) in enumerate(zip(RAM_CARDS, chs)):
    card(f"ram{i}", spec, MX + 16, yy, MW_ - 32, ch)
    yy += ch + 16
R["ram"] = dict(x=MX, y=RY, w=MW_, h=RH)

# ---- stock firmware for comparison: a strip under the normal path
SY = LY + LH + 16 + 40
SH = 64
K.text(FX0, SY + 18, STOCK_TITLE, role="panel", color=K.MUTED)
xx = FX0 + 150
sw = [110, 220, 250]
for i, ((fam, t, ls), w_) in enumerate(zip(STOCK, sw)):
    if ls:
        card(f"st{i}", (fam, t, ls), xx, SY, w_, SH)
    else:
        K.rect(xx, SY + SH / 2 - 18, w_, 36, K.C["data"][1], K.C["data"][0], 1.4, 18, role="box", name=t)
        K.text(xx + w_ / 2, SY + SH / 2 + 5, t, role="card", color=K.INK, anchor="middle")
        R[f"st{i}"] = dict(x=xx, y=SY + SH / 2 - 18, w=w_, h=36)
    xx += w_ + 44
y_sb = SY + SH + 26                         # the iron's stock way back into the disk
stock_note = wrap(STOCK_NOTE, FX1 - FX0, K.T["small"][0])
for i, s_ in enumerate(stock_note):
    K.text(FX0, y_sb + 34 + 18 * i, s_, role="small", color=K.INK2)
STOCK_BOT = y_sb + 34 + 18 * (len(stock_note) - 1) + 6

notes = panel(LCX, TOP + 14, LCW, "Notes", NOTES)
unchecked = panel(LCX, notes["y"] + notes["h"] + 30, LCW, "Not checked", UNCHECKED)
R["unchecked"] = unchecked

# ============================================================================================ wires
wire([(SX, Bt("reset")), (SX, T("mw"))], "flow")
wire([(SX, Bt("mw")), (SX, T("d1"))], "flow")
wire([(SX, Bt("d1")), (SX, T("d2"))], "flow", tag="no", at=0.5)
wire([(SX, Bt("d2")), (SX, T("loader"))], "flow", tag="yes: MSP, jump", at=23 / (T("loader") - Bt("d2")))
wire([(Rr("d1"), cy("d1")), (L("disk"), cy("d1"))], "flow", tag="yes", at=0.45)
wire([(Rr("d2"), cy("d2")), (cx("disk"), cy("d2")), (cx("disk"), Bt("disk"))], "flow", tag="no", seg=0, at=0.4)
K.label(cx("disk"), (cy("d2") + Bt("disk") + 16) / 2, "station: “APP NO MACH”", LC["flow"], size=TAG)
wire([(Rr("reset"), cy("reset")), (L("rom"), cy("reset"))], "unk", b=False)
# the stay decision
wire([(Rr("loader"), LCY), (L("d4"), LCY)], "flow")
wire([(Rr("d4"), LCY), (L("app"), LCY)], "flow", tag="no: start", at=0.5)
wire([(cx("d4"), Bt("d4")), (cx("d4"), y_stay), (Rr("loader"), y_stay)], "flow",
     tag="yes: stay", seg=1, at=0.5)
# the update loop over USB
wire([(Rr("loader"), y_wl), (L("app"), y_wl)], "wload", tag="ts1c.py flash: the app", at=0.5)
wire([(L("app"), y_wa), (Rr("loader"), y_wa)], "wapp", tag="ts1c.py flash-loader (v0.7.0)", at=0.5)
wire([(L("app"), y_back), (Rr("loader"), y_back)], "back", tag=":SYST:RES LOAD · fault · hang", at=0.5)
# the Miniware disk writes everything from 0x4000 up
y_dw = cy("disk")
wire([(Rr("disk"), y_dw), (MX - 14, y_dw)], "wdisk", tag="first install, way back", at=0.5)
bx = MX - 8
K.add(f'<path d="M{bx + 6:.1f},{R["r_ld"]["y"] + 2:.1f} L{bx:.1f},{R["r_ld"]["y"] + 2:.1f} '
      f'L{bx:.1f},{Bt("r_app") - 4:.1f} L{bx + 6:.1f},{Bt("r_app") - 4:.1f}" fill="none" stroke="{LC["wdisk"]}" '
      f'stroke-width="2"/>')

for i in range(len(STOCK) - 1):
    wire([(Rr(f"st{i}"), cy(f"st{i + 1}")), (L(f"st{i + 1}"), cy(f"st{i + 1}"))], "flow")
wire([(cx("st2"), Bt("st2")), (cx("st2"), y_sb), (cx("st1"), y_sb), (cx("st1"), Bt("st1"))], "back",
     tag="iron only", seg=1, at=0.5)

# ============================================================================================ out
H = int(max(STOCK_BOT, Bt("unchecked"), Bt("ram")) + M)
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
