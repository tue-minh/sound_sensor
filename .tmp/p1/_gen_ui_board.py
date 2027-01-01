# -*- coding: utf-8 -*-
"""Plan 17 + 18 + 19 + 20: regenerate sound_sensor/ui_board.kicad_sch for Option A.

Single JST-SH 4P connector J21 (B1_I2C2_EXT <-> Board 1 J11), MCP23008-xSO I2C
GPIO expander U20 (addr 0x20) + SSD1306 OLED J20 in I2C mode (addr 0x3C) + 2x
EC11 encoders with RC debounce + 6 named test points TP20..TP25 (D1.5mm).

Reads ONLY the pre-extracted symbols in .tmp/p1/ui_board_syms.txt (no raw
.kicad_sym access). Power/ground use local labels UI_3V3 / UI_GND plus
power:PWR_FLAG markers only (zero other power:* symbols).

Plan 19: real wired topology (shared rails, junctions, RC ladders). PIN_NETS is
the electrical reference; validate() derives connectivity from the geometry and
compares it with PIN_NETS. Plan 20: J20/J21 keep signal labels; OLED passives and
test points are separate labeled blocks. Symbol UUIDs are kept from the existing sheet.

Per user request: no part is deleted; every symbol is marked excluded
(in_bom no, on_board no, dnp yes).
"""

import os
import re
import uuid

ROOT_DIR = r"D:\Project_Kicad\sound_sensor"
SYMS_FILE = os.path.join(ROOT_DIR, ".tmp", "p1", "ui_board_syms.txt")
OUT_SCH = os.path.join(ROOT_DIR, "sound_sensor", "ui_board.kicad_sch")
ROOT_SCH = os.path.join(ROOT_DIR, "sound_sensor", "sound_sensor.kicad_sch")

ROOT_UUID = "92a3d6fa-5518-4ec1-881a-e49db38cf71d"
SHEET_UUID = "2bc19bf3-a6dd-49c6-adb8-369631e526e3"
INST_PATH = "/" + ROOT_UUID + "/" + SHEET_UUID
GRID = 1.27

LIB_30 = "Connector_Generic:Conn_01x30"
LIB_04 = "Connector_Generic_MountingPin:Conn_01x04_MountingPin"
LIB_TP = "Connector:TestPoint"
LIB_MCP = "Interface_Expansion:MCP23008-xSO"
LIB_ENC = "Device:RotaryEncoder_Switch"
LIB_R = "Device:R"
LIB_C = "Device:C"
LIB_FLAG = "power:PWR_FLAG"

LIB_ORDER = (LIB_30, LIB_04, LIB_TP, LIB_MCP, LIB_ENC, LIB_R, LIB_C, LIB_FLAG)

DESC_30 = ("Generic connector, single row, 01x30, "
           "script generated (kicad-library-utils/schlib/autogen/connector/)")
DESC_04 = ("Generic connectable mounting pin connector, single row, 01x04, "
           "script generated (kicad-library-utils/schlib/autogen/connector/)")
DESC_TP = "test point"
DESC_MCP = "8-bit I/O expander, I2C, interrupts, SOIC-18"
DESC_ENC = "Rotary encoder, dual channel, incremental quadrate outputs, with switch"
DESC_R = "Resistor"
DESC_C = "Unpolarized capacitor"
DESC_FLAG = "Special symbol for telling ERC where power comes from"

FP_30 = "Display:OLED-128O064D"
FP_04 = "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"
FP_TP = "TestPoint:TestPoint_Pad_D1.5mm"
FP_MCP = "Package_SO:SOIC-18W_7.5x11.6mm_P1.27mm"
FP_ENC = "Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm"
FP_R = "Resistor_SMD:R_0603_1608Metric_Pad0.98x0.95mm_HandSolder"
FP_C = "Capacitor_SMD:C_0603_1608Metric_Pad1.08x0.95mm_HandSolder"

DS_MCP = ("http://ww1.microchip.com/downloads/en/DeviceDoc/"
          "MCP23008-MCP23S08-Data-Sheet-20001919F.pdf")

_used_uuids = set()


def new_uuid():
    while True:
        u = str(uuid.uuid4())
        if u not in _used_uuids:
            _used_uuids.add(u)
            return u


def fmt(v):
    s = "%.4f" % float(v)
    s = s.rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s


def rkey(x, y):
    return (round(float(x), 4), round(float(y), 4))


def on_grid(v):
    k = float(v) / GRID
    return abs(k - round(k)) < 1e-6


# ---------------------------------------------------------------- symbols ---
def load_symbols(path):
    raw = open(path, "rb").read()
    text = raw.decode("utf-8")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    blocks = {}
    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        if stripped.startswith("(symbol "):
            m = re.match(r'\(symbol "([^"]+)"', stripped)
            if not m:
                raise RuntimeError("cannot parse symbol name: %r" % stripped)
            name = m.group(1)
            depth = 0
            block = []
            while i < len(lines):
                ln = lines[i]
                block.append(ln)
                depth += ln.count("(") - ln.count(")")
                i += 1
                if depth == 0:
                    break
            if depth != 0:
                raise RuntimeError("unbalanced symbol block: %s" % name)
            blocks[name] = block
        else:
            i += 1
    return blocks


# ---------------------------------------------------------------- elements --
E = {
    "texts": [],       # (text, x, y)
    "wires": [],       # (x1, y1, x2, y2, net)  net = intent, checked by validate()
    "labels": [],      # (net, x, y, angle)
    "junctions": [],   # (x, y), computed by finalize_wires()
    "no_connects": [], # (x, y)
    "symbols": [],     # dict
    "pins": [],        # (ref, pin_no, x, y, net or None)
    "hidden_nc": [],   # (ref, pin_no, x, y) hidden no_connect pins, left floating
}

LIB_PINS = {}          # lib_id -> [(pin_no, px, py, hidden)], filled from SYMS_FILE


def load_lib_pins(lib_blocks):
    for name in LIB_ORDER:
        text = "\n".join(lib_blocks[name])
        pins = []
        for chunk in re.split(r"\(pin (?=\w+ \w+\s)", text)[1:]:
            at = re.search(r"\(at (\S+) (\S+) \S+\)", chunk)
            num = re.search(r'\(number "([^"]+)"', chunk)
            hidden = "(hide yes)" in chunk[:chunk.index("(name ")]
            pins.append((num.group(1), float(at.group(1)), float(at.group(2)), hidden))
        LIB_PINS[name] = pins


# Electrical reference (Plan 18): every pin -> net. None = no_connect.
def _two(a, b):
    return {"1": a, "2": b}


PIN_NETS = {
    "J20": dict(
        [(str(n), "UI_GND") for n in (1, 8, 10, 12, 13, 15, 16, 17, 21, 22, 23,
                                      24, 25, 29, 30)] +
        [("2", "OLED_C2N"), ("3", "OLED_C2P"), ("4", "OLED_C1P"), ("5", "OLED_C1N"),
         ("6", "UI_3V3"), ("7", None), ("9", "UI_3V3"), ("11", "UI_3V3"),
         ("14", "OLED_RST"), ("18", "UI_SCL"), ("19", "UI_SDA"), ("20", "UI_SDA"),
         ("26", "OLED_IREF"), ("27", "OLED_VCOMH"), ("28", "OLED_VCC")]),
    "C40": _two("OLED_C2P", "OLED_C2N"),
    "C41": _two("OLED_C1P", "OLED_C1N"),
    "C42": _two("UI_3V3", "UI_GND"),
    "C43": _two("UI_3V3", "UI_GND"),
    "C52": _two("UI_3V3", "UI_GND"),
    "C44": _two("OLED_VCOMH", "UI_GND"),
    "C45": _two("OLED_VCC", "UI_GND"),
    "R30": _two("OLED_IREF", "UI_GND"),
    "U20": {"1": "UI_SCL", "2": "UI_SDA", "3": "UI_GND", "4": "UI_GND", "5": "UI_GND",
            "6": "MCP_RST", "8": None, "9": "UI_GND", "10": "ENC1_A", "11": "ENC1_B",
            "12": "ENC1_SW", "13": "ENC2_A", "14": "ENC2_B", "15": "ENC2_SW",
            "16": "OLED_RST", "17": None, "18": "UI_3V3"},
    "R43": _two("UI_3V3", "UI_SCL"),
    "R44": _two("UI_3V3", "UI_SDA"),
    "R45": _two("UI_3V3", "OLED_RST"),
    "R46": _two("UI_3V3", "MCP_RST"),
    "C53": _two("UI_3V3", "UI_GND"),
    "C54": _two("OLED_RST", "UI_GND"),
    "#FLG201": {"1": "UI_3V3"},
    "#FLG202": {"1": "UI_GND"},
    "J21": {"1": "UI_SDA", "2": "UI_SCL", "3": "UI_3V3", "4": "UI_GND", "MP": "UI_GND"},
    "TP20": {"1": "UI_GND"}, "TP21": {"1": "UI_3V3"}, "TP22": {"1": "UI_SDA"},
    "TP23": {"1": "UI_SCL"}, "TP24": {"1": "OLED_VCC"}, "TP25": {"1": "OLED_RST"},
}

# encoder -> ((switch pin, out suffix, R_PU, R_SER, C_FLT), ...)
ENC_CHANNELS = {
    "SW20": ("ENC1", (("S1", "SW", "R35", "R36", "C48"),
                      ("A", "A", "R31", "R32", "C46"),
                      ("B", "B", "R33", "R34", "C47"))),
    "SW21": ("ENC2", (("S1", "SW", "R41", "R42", "C51"),
                      ("A", "A", "R37", "R38", "C49"),
                      ("B", "B", "R39", "R40", "C50"))),
}
for _sw, (_enc, _chs) in ENC_CHANNELS.items():
    PIN_NETS[_sw] = {"C": "UI_GND", "S2": "UI_GND"}
    for _pin, _sfx, _rpu, _rser, _cflt in _chs:
        _raw, _out = "%s_%s" % (_sw, _sfx), "%s_%s" % (_enc, _sfx)
        PIN_NETS[_sw][_pin] = _raw
        PIN_NETS[_rpu] = _two("UI_3V3", _raw)
        PIN_NETS[_rser] = _two(_raw, _out)
        PIN_NETS[_cflt] = _two(_out, "UI_GND")


def add_text(txt, x, y):
    E["texts"].append((txt, x, y))


def add_wire(net, *pts):
    """Orthogonal polyline through pts, all on one net."""
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        E["wires"].append((x1, y1, x2, y2, net))


def add_label(net, x, y, angle=0):
    E["labels"].append((net, x, y, angle))


def pin_xy(x, y, px, py, rot, mirror):
    """Library pin (Y up) -> sheet point (Y down)."""
    dx, dy = {0: (px, -py), 90: (-py, -px), 180: (-px, py)}[rot]
    return (x - dx if mirror else x + dx, y + dy)


def place(lib, ref, val, fp, desc, x, y, ref_at, val_at, rot=0, mirror=False,
          justify=None, ref_hide=False, datasheet="~"):
    """Place a symbol; ref_at/val_at are offsets. Returns {pin_no: (x, y)}."""
    pts = {}
    for pn, px, py, hidden in LIB_PINS[lib]:
        k = pin_xy(x, y, px, py, rot, mirror)
        if hidden and ref == "U20":
            E["hidden_nc"].append((ref, pn, k[0], k[1]))
            continue
        net = PIN_NETS[ref][pn]
        E["pins"].append((ref, pn, k[0], k[1], net))
        if net is None:
            E["no_connects"].append(k)
        pts[pn] = k
    E["symbols"].append(dict(
        lib=lib, ref=ref, val=val, fp=fp, desc=desc, datasheet=datasheet,
        x=x, y=y, rot=rot, mirror=mirror,
        pins=[p[0] for p in LIB_PINS[lib]],
        ref_at=(x + ref_at[0], y + ref_at[1]), val_at=(x + val_at[0], y + val_at[1]),
        ref_justify=justify, val_justify=justify, ref_hide=ref_hide,
    ))
    return pts


def add_rc(ref, val, x, y, rot=0):
    """R/C. Vertical: text right of the body. Horizontal (rot=90): above/below."""
    lib, fp, desc = ((LIB_R, FP_R, DESC_R) if ref.startswith("R")
                     else (LIB_C, FP_C, DESC_C))
    if rot == 90:
        return place(lib, ref, val, fp, desc, x, y, (0, -2.54), (0, 2.54), rot=90)
    return place(lib, ref, val, fp, desc, x, y, (2.54, -1.27), (2.54, 1.27),
                 justify="left")


def add_testpoint(ref, val, x, y):
    return place(LIB_TP, ref, val, FP_TP, DESC_TP, x, y, (0, -7.62), (0, -5.08))


def add_flag(ref, x, y):
    return place(LIB_FLAG, ref, "PWR_FLAG", "", DESC_FLAG, x, y,
                 (0, -5.08), (0, -3.81), ref_hide=True)


# ---------------------------------------------------------------- layout ----
def layout_oled():
    """Block 1a: J20 with signal labels only. Runs of adjacent pins on one net
    are tied together and share a label, so no wire crosses another."""
    add_text("OLED 0.96 SSD1306 30P (I2C 0x3C)", 53.34, 63.50)
    p = place(LIB_30, "J20", "OLED_0.96_SSD1306_30P", FP_30, DESC_30,
              50.80, 114.30, (0, -41.91), (0, -39.37))
    nets = PIN_NETS["J20"]
    for n in range(1, 31):
        net, (x, y) = nets[str(n)], p[str(n)]
        if net is None:
            continue
        if nets.get(str(n - 1)) == net:
            add_wire(net, (x, y), (x - 2.54, y), (x - 2.54, y - 2.54))
        else:
            add_wire(net, (x, y), (x - 5.08, y))
            add_label(net, x - 5.08, y, 180)


def layout_oled_passives():
    """Block 1b: OLED caps/resistor, tied to J20 by labels."""
    add_text("OLED Passives", 111.76, 63.50)
    for ref, x in (("C40", 88.90), ("C41", 119.38)):
        c = add_rc(ref, "1uF/16V", x, 86.36)
        for pin, dy in (("1", -2.54), ("2", 2.54)):
            net, end = PIN_NETS[ref][pin], (x, c[pin][1] + dy)
            add_wire(net, c[pin], end)
            add_label(net, *end)

    top, bot = 114.30, 134.62
    parts = (("C42", "1uF/16V"), ("C43", "1uF/16V"), ("C52", "10uF/16V"),
             ("R30", "390k"), ("C44", "4.7uF/16V"), ("C45", "4.7uF/16V"))
    xs = [73.66 + 15.24 * i for i in range(len(parts))]
    for (ref, val), x in zip(parts, xs):
        c = add_rc(ref, val, x, 123.19)
        net = PIN_NETS[ref]["1"]
        add_wire(net, (x, top), c["1"])
        add_wire("UI_GND", c["2"], (x, bot))
        if net != "UI_3V3":
            add_label(net, x, top)
    add_wire("UI_3V3", (xs[0], top), (xs[2], top))
    add_label("UI_3V3", xs[0] + 2.54, top)
    add_wire("UI_GND", (xs[0], bot), (xs[-1], bot))
    add_label("UI_GND", xs[0] + 2.54, bot)


def layout_mcp():
    """Block 2: U20 between a 3V3 top rail and a GND bottom rail."""
    add_text("U20 MCP23008-xSO (I2C 0x20) + Pull-ups", 223.52, 58.42)
    top, bot = 71.12, 139.70
    u = place(LIB_MCP, "U20", "MCP23008-xSO", FP_MCP, DESC_MCP, 236.22, 109.22,
              (-8.89, -13.97), (8.89, -13.97), datasheet=DS_MCP)
    add_wire("UI_3V3", u["18"], (u["18"][0], top))
    add_wire("UI_GND", u["9"], (u["9"][0], bot))

    # pull-ups: nearest column serves the topmost row, so nothing crosses
    for ref, val, x, pin in (("R46", "10k", 213.36, "6"), ("R43", "4.7k", 198.12, "1"),
                             ("R44", "4.7k", 182.88, "2")):
        r = add_rc(ref, val, x, 80.01)
        add_wire("UI_3V3", (x, top), r["1"])
        add_wire(PIN_NETS["U20"][pin], r["2"], (x, u[pin][1]), u[pin])
    add_label("UI_SCL", 200.66, u["1"][1])
    add_label("UI_SDA", 185.42, u["2"][1])

    # address straps A2/A1/A0 -> GND
    ax = u["3"][0] - 5.08
    for pin in ("3", "4", "5"):
        add_wire("UI_GND", u[pin], (ax, u[pin][1]))
    add_wire("UI_GND", (ax, u["3"][1]), (ax, bot))

    c = add_rc("C53", "100nF", 167.64, 105.41)
    add_wire("UI_3V3", (167.64, top), c["1"])
    add_wire("UI_GND", c["2"], (167.64, bot))
    add_flag("#FLG201", 175.26, top)
    add_flag("#FLG202", 180.34, bot)

    for pin in ("10", "11", "12", "13", "14", "15"):
        x, y = u[pin]
        add_wire(PIN_NETS["U20"][pin], (x, y), (x + 2.54, y))
        add_label(PIN_NETS["U20"][pin], x + 2.54, y)

    # OLED_RST: pull-up and cap on one line
    ry = u["16"][1]
    add_wire("OLED_RST", u["16"], (287.02, ry))
    add_label("OLED_RST", 261.62, ry)
    r = add_rc("R45", "10k", 276.86, 80.01)
    add_wire("UI_3V3", (276.86, top), r["1"])
    add_wire("OLED_RST", r["2"], (276.86, ry))
    c = add_rc("C54", "100nF", 287.02, 127.00)
    add_wire("OLED_RST", (287.02, ry), c["1"])
    add_wire("UI_GND", c["2"], (287.02, bot))

    add_wire("UI_3V3", (167.64, top), (276.86, top))
    add_label("UI_3V3", 218.44, top)
    add_wire("UI_GND", (167.64, bot), (287.02, bot))
    add_label("UI_GND", 200.66, bot)


def layout_encoder(sw, val, sx):
    """Block 3: encoder (mirrored, A/C/B on the right) + three RC ladders."""
    top, bot, sy = 185.42, 243.84, 215.90
    s = place(LIB_ENC, sw, val, FP_ENC, DESC_ENC, sx, sy,
              (0, 7.62), (0, 10.16), mirror=True)
    left_x = s["S1"][0] - 2.54
    row_sw = sy - 10.16
    enc, chans = ENC_CHANNELS[sw]
    for i, (pin, sfx, rpu, rser, cflt) in enumerate(chans):
        raw, out = "%s_%s" % (sw, sfx), "%s_%s" % (enc, sfx)
        x = sx + 20.32 + 30.48 * i
        if pin == "S1":
            y = row_sw
            add_wire(raw, s["S1"], (left_x, s["S1"][1]), (left_x, y), (x, y))
        else:
            y = s[pin][1]
            add_wire(raw, s[pin], (x, y))
        r = add_rc(rpu, "10k", x, 194.31)
        add_wire("UI_3V3", (x, top), r["1"])
        add_wire(raw, r["2"], (x, y))
        r = add_rc(rser, "10k", x + 7.62, y, rot=90)
        add_wire(raw, (x, y), r["1"])
        cx = x + 15.24
        add_wire(out, r["2"], (cx, y), (cx + 2.54, y))
        add_label(out, cx + 2.54, y)
        c = add_rc(cflt, "100nF", cx, 232.41)
        add_wire(out, (cx, y), c["1"])
        add_wire("UI_GND", c["2"], (cx, bot))
    add_wire("UI_GND", s["S2"], (left_x, s["S2"][1]), (left_x, bot))
    add_wire("UI_GND", s["C"], (s["C"][0] + 2.54, sy), (s["C"][0] + 2.54, bot))
    x1, x3 = sx + 20.32, sx + 81.28
    add_wire("UI_3V3", (x1, top), (x3, top))
    add_label("UI_3V3", x1 + 10.16, top)
    add_wire("UI_GND", (left_x, bot), (x3 + 15.24, bot))
    add_label("UI_GND", x1, bot)


def layout_connector():
    """Block 4a: J21 with signal labels; pin 4 and MP tied together."""
    add_text("J21 B1_I2C2_EXT (only JST-SH 4P)", 355.60, 76.20)
    j = place(LIB_04, "J21", "B1_I2C2_EXT", FP_04, DESC_04, 355.60, 93.98,
              (0, -8.89), (0, -6.35))
    for pin in ("1", "2", "3", "4"):
        net, (x, y) = PIN_NETS["J21"][pin], j[pin]
        add_wire(net, (x, y), (x - 5.08, y))
        add_label(net, x - 5.08, y, 180)
    gx, gy = j["4"][0] - 2.54, j["MP"][1] + 2.54
    add_wire("UI_GND", (gx, j["4"][1]), (gx, gy), (j["MP"][0], gy), j["MP"])


def layout_testpoints():
    """Block 4b: TP20..TP25, tied to their nets by labels."""
    add_text("Test Points (D1.5mm)", 355.60, 114.30)
    vals = ("TP_GND", "TP_3V3", "TP_SDA", "TP_SCL", "TP_OLED_VCC", "TP_OLED_RST")
    for i, val in enumerate(vals):
        ref = "TP%d" % (20 + i)
        x, y = 332.74 + 22.86 * (i % 3), 127.00 + 20.32 * (i // 3)
        add_testpoint(ref, val, x, y)
        add_wire(PIN_NETS[ref]["1"], (x, y), (x, y + 2.54))
        add_label(PIN_NETS[ref]["1"], x, y + 2.54)


def build_layout():
    layout_oled()
    layout_oled_passives()
    layout_mcp()
    add_text("EC11 Encoders + RC Debounce", 172.72, 177.80)
    layout_encoder("SW20", "EC11_FREQ", 40.64)
    layout_encoder("SW21", "EC11_AMP", 203.20)
    layout_connector()
    layout_testpoints()


# ---------------------------------------------------------------- wires -----
def strictly_inside(k, w):
    x1, y1, x2, y2 = w[:4]
    if abs(x1 - x2) < 1e-6:
        return abs(k[0] - x1) < 1e-6 and min(y1, y2) + 1e-6 < k[1] < max(y1, y2) - 1e-6
    return abs(k[1] - y1) < 1e-6 and min(x1, x2) + 1e-6 < k[0] < max(x1, x2) - 1e-6


def finalize_wires():
    """Merge nothing, guess nothing: a wire end or pin that lands on a wire is a
    connection. Points where >= 3 branches meet get a junction and split the
    wires there, as eeschema does. Plain crossings stay unconnected."""
    pins = [rkey(p[2], p[3]) for p in E["pins"]]
    ends = [rkey(*e) for w in E["wires"] for e in (w[:2], w[2:4])]
    juncs = []
    for k in sorted(set(pins) | set(ends)):
        degree = (pins.count(k) + ends.count(k) +
                  2 * sum(strictly_inside(k, w) for w in E["wires"]))
        if degree >= 3:
            juncs.append(k)
    out = []
    for w in E["wires"]:
        x1, y1, x2, y2, net = w
        cuts = [k for k in juncs if strictly_inside(k, w)]
        cuts.sort(key=lambda k: abs(k[0] - x1) + abs(k[1] - y1))
        pts = [rkey(x1, y1)] + cuts + [rkey(x2, y2)]
        out.extend((a[0], a[1], b[0], b[1], net) for a, b in zip(pts, pts[1:]))
    E["wires"] = out
    E["junctions"] = juncs


# ---------------------------------------------------------------- validate --
def validate():
    errors = []
    err = errors.append

    # grid + sheet bounds
    pts = [("text " + t, x, y) for t, x, y in E["texts"]]
    pts += [("label " + n, x, y) for n, x, y, _ in E["labels"]]
    pts += [("no_connect", x, y) for x, y in E["no_connects"]]
    pts += [("junction", x, y) for x, y in E["junctions"]]
    pts += [("pin %s.%s" % p[:2], p[2], p[3]) for p in E["pins"] + E["hidden_nc"]]
    for s in E["symbols"]:
        pts += [("symbol " + s["ref"], s["x"], s["y"]),
                ("ref of " + s["ref"],) + s["ref_at"], ("value of " + s["ref"],) + s["val_at"]]
    for w in E["wires"]:
        pts += [("wire " + w[4], w[0], w[1]), ("wire " + w[4], w[2], w[3])]
    for what, x, y in pts:
        if not (on_grid(x) and on_grid(y)):
            err("%s off grid at %s %s" % (what, x, y))
        if not (0 < x < 420 and 0 < y < 297):
            err("%s outside A3 at %s %s" % (what, x, y))

    # every symbol pin of PIN_NETS placed exactly once
    placed = sorted((p[0], p[1]) for p in E["pins"])
    wanted = sorted((r, p) for r, d in PIN_NETS.items() for p in d)
    if placed != wanted:
        err("placed pins differ from PIN_NETS: %s" % sorted(set(placed) ^ set(wanted)))
    pin_at = {}
    for ref, pn, x, y, net in E["pins"]:
        if rkey(x, y) in pin_at:
            err("pin collision at %s %s" % (x, y))
        pin_at[rkey(x, y)] = ("%s.%s" % (ref, pn), net)

    # wires: orthogonal, non-empty, no collinear overlap
    wires = E["wires"]
    for i, w in enumerate(wires):
        vert, horiz = abs(w[0] - w[2]) < 1e-6, abs(w[1] - w[3]) < 1e-6
        if vert == horiz:
            err("wire not orthogonal or empty: %s" % (w,))
        for v in wires[i + 1:]:
            for c, o in ((0, 1), (1, 0)):
                if abs(w[c] - w[c + 2]) + abs(v[c] - v[c + 2]) + abs(w[c] - v[c]) < 1e-6:
                    lo = max(min(w[o], w[o + 2]), min(v[o], v[o + 2]))
                    hi = min(max(w[o], w[o + 2]), max(v[o], v[o + 2]))
                    if hi - lo > 1e-6:
                        err("overlapping wires: %s / %s" % (w, v))

    # geometric connectivity (independent of the declared wire nets)
    parent = {}

    def find(k):
        parent.setdefault(k, k)
        while parent[k] != k:
            k = parent[k]
        return k

    ends = {}
    for w in wires:
        a, b = rkey(*w[:2]), rkey(*w[2:4])
        ends[a] = ends.get(a, 0) + 1
        ends[b] = ends.get(b, 0) + 1
        parent[find(a)] = find(b)
    label_at = {}
    for net, x, y, _ in E["labels"]:
        k = rkey(x, y)
        if k in label_at:
            err("two labels at %s" % (k,))
        label_at[k] = net
    for k in set(ends) | set(pin_at) | set(label_at):
        for w in wires:
            if strictly_inside(k, w):
                if k not in label_at or k in ends or k in pin_at:
                    err("point %s touches the middle of wire %s" % (k, w))
                parent[find(k)] = find(rkey(*w[:2]))
    for k, n in ends.items():
        if n == 1 and k not in pin_at and k not in label_at:
            err("dangling wire end at %s" % (k,))

    groups = {}
    for k, (name, net) in pin_at.items():
        if net is None:
            if k in ends or k in label_at:
                err("NC pin %s is wired" % name)
        else:
            if k not in ends:
                err("pin %s (%s) is not wired" % (name, net))
            groups.setdefault(find(k), {"nets": set(), "labels": 0})["nets"].add(net)
    for k, net in label_at.items():
        g = groups.setdefault(find(k), {"nets": set(), "labels": 0})
        g["nets"].add(net)
        g["labels"] += 1
    for w in wires:
        groups.setdefault(find(rkey(*w[:2])), {"nets": set(), "labels": 0})["nets"].add(w[4])
    by_net = {}
    for g in groups.values():
        if len(g["nets"]) != 1:
            err("short between nets: %s" % sorted(g["nets"]))
        for net in g["nets"]:
            by_net.setdefault(net, []).append(g["labels"])
    for net, counts in by_net.items():
        if len(counts) > 1 and 0 in counts:
            err("net %s is split into %d parts, some without a label" % (net, len(counts)))

    nc = set(rkey(*k) for k in E["no_connects"])
    if nc != set(k for k, v in pin_at.items() if v[1] is None):
        err("no_connect flags do not match the NC pins")
    for ref, pn, x, y in E["hidden_nc"]:
        k = rkey(x, y)
        if (k in pin_at or k in nc or k in label_at or k in ends or
                any(strictly_inside(k, w) for w in wires)):
            err("hidden NC pin %s.%s is touched at %s" % (ref, pn, k))
    return errors


# ---------------------------------------------------------------- render ----
def render_label(net, x, y, angle):
    just = "left bottom" if angle == 0 else "right bottom"
    return [
        '\t(label "%s"' % net,
        '\t\t(at %s %s %d)' % (fmt(x), fmt(y), angle),
        '\t\t(effects',
        '\t\t\t(font',
        '\t\t\t\t(size 1.27 1.27)',
        '\t\t\t)',
        '\t\t\t(justify %s)' % just,
        '\t\t)',
        '\t\t(uuid "%s")' % new_uuid(),
        '\t)',
    ]


def render_wire(x1, y1, x2, y2):
    return [
        '\t(wire',
        '\t\t(pts',
        '\t\t\t(xy %s %s) (xy %s %s)' % (fmt(x1), fmt(y1), fmt(x2), fmt(y2)),
        '\t\t)',
        '\t\t(stroke',
        '\t\t\t(width 0)',
        '\t\t\t(type default)',
        '\t\t)',
        '\t\t(uuid "%s")' % new_uuid(),
        '\t)',
    ]


def render_junction(x, y):
    return [
        '\t(junction',
        '\t\t(at %s %s)' % (fmt(x), fmt(y)),
        '\t\t(diameter 0)',
        '\t\t(color 0 0 0 0)',
        '\t\t(uuid "%s")' % new_uuid(),
        '\t)',
    ]


def render_no_connect(x, y):
    return [
        '\t(no_connect',
        '\t\t(at %s %s)' % (fmt(x), fmt(y)),
        '\t\t(uuid "%s")' % new_uuid(),
        '\t)',
    ]


def render_text(txt, x, y):
    return [
        '\t(text "%s"' % txt,
        '\t\t(exclude_from_sim no)',
        '\t\t(at %s %s 0)' % (fmt(x), fmt(y)),
        '\t\t(effects',
        '\t\t\t(font',
        '\t\t\t\t(size 2.54 2.54)',
        '\t\t\t\t(bold yes)',
        '\t\t\t)',
        '\t\t)',
        '\t\t(uuid "%s")' % new_uuid(),
        '\t)',
    ]


def render_symbol(sym):
    x = sym["x"]
    y = sym["y"]
    L = [
        '\t(symbol',
        '\t\t(lib_id "%s")' % sym["lib"],
        '\t\t(at %s %s %d)' % (fmt(x), fmt(y), sym["rot"]),
    ]
    if sym["mirror"]:
        L.append('\t\t(mirror y)')
    L += [
        '\t\t(unit 1)',
        '\t\t(exclude_from_sim no)',
        '\t\t(in_bom no)',
        '\t\t(on_board no)',
        '\t\t(dnp yes)',
        '\t\t(uuid "%s")' % new_uuid(),
    ]
    # field angles are relative to the symbol: 90 reads horizontal on a 90 deg part
    ang = 90 if sym["rot"] == 90 else 0

    def prop(name, value, px, py, hide=False, justify=None):
        P = [
            '\t\t(property "%s" "%s"' % (name, value),
            '\t\t\t(at %s %s %d)' % (fmt(px), fmt(py), ang),
            '\t\t\t(effects',
            '\t\t\t\t(font',
            '\t\t\t\t\t(size 1.27 1.27)',
            '\t\t\t\t)',
        ]
        if justify:
            P.append('\t\t\t\t(justify %s)' % justify)
        if hide:
            P.append('\t\t\t\t(hide yes)')
        P.append('\t\t\t)')
        P.append('\t\t)')
        return P

    rx, ry = sym["ref_at"]
    vx, vy = sym["val_at"]
    L.extend(prop("Reference", sym["ref"], rx, ry,
                  hide=sym.get("ref_hide", False), justify=sym["ref_justify"]))
    L.extend(prop("Value", sym["val"], vx, vy, justify=sym["val_justify"]))
    L.extend(prop("Footprint", sym["fp"], x, y, hide=True))
    L.extend(prop("Datasheet", sym.get("datasheet", "~"), x, y, hide=True))
    L.extend(prop("Description", sym["desc"], x, y, hide=True))

    for pn in sym["pins"]:
        L.append('\t\t(pin "%s"' % pn)
        L.append('\t\t\t(uuid "%s")' % new_uuid())
        L.append('\t\t)')

    L.extend([
        '\t\t(instances',
        '\t\t\t(project "sound_sensor"',
        '\t\t\t\t(path "%s"' % INST_PATH,
        '\t\t\t\t\t(reference "%s")' % sym["ref"],
        '\t\t\t\t\t(unit 1)',
        '\t\t\t\t)',
        '\t\t\t)',
        '\t\t)',
        '\t)',
    ])
    return L


KEEP_UUIDS = {}        # ref (or "" for the sheet itself) -> existing uuid


def load_existing_uuids(path):
    if not os.path.exists(path):
        return
    text = open(path, "rb").read().decode("utf-8").replace("\r\n", "\n")
    KEEP_UUIDS[""] = re.search(r'\n\t\(uuid "([^"]+)"\)', text).group(1)
    for block in re.split(r"\n(?=\t\()", text):
        if block.startswith("\t(symbol\n"):
            ref = re.search(r'\(property "Reference" "([^"]+)"', block).group(1)
            KEEP_UUIDS[ref] = re.search(r'\n\t\t\(uuid "([^"]+)"\)', block).group(1)
    _used_uuids.update(KEEP_UUIDS.values())


def render_sch(lib_blocks):
    lines = []
    lines.append("(kicad_sch")
    lines.append("\t(version 20250114)")
    lines.append('\t(generator "eeschema")')
    lines.append('\t(generator_version "9.0")')
    lines.append('\t(uuid "%s")' % (KEEP_UUIDS.get("") or new_uuid()))
    lines.append('\t(paper "A3")')
    lines.append("\t(lib_symbols")
    for name in LIB_ORDER:
        for ln in lib_blocks[name]:
            lines.append("\t" + ln)
    lines.append("\t)")

    for txt, x, y in E["texts"]:
        lines.extend(render_text(txt, x, y))
    for x, y in E["junctions"]:
        lines.extend(render_junction(x, y))
    for x, y in E["no_connects"]:
        lines.extend(render_no_connect(x, y))
    for x1, y1, x2, y2, net in E["wires"]:
        lines.extend(render_wire(x1, y1, x2, y2))
    for net, x, y, ang in E["labels"]:
        lines.extend(render_label(net, x, y, ang))
    for sym in E["symbols"]:
        lines.extend(render_symbol(sym))

    lines.append(")")
    return "\r\n".join(lines) + "\r\n"


# ---------------------------------------------------------------- root -----
def patch_root_sheet():
    raw = open(ROOT_SCH, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    txt = (raw[3:] if bom else raw).decode("utf-8")
    lf_only = txt.count("\n") - txt.count("\r\n")
    print("root pre-patch: LF_ONLY=%d" % lf_only)
    if SHEET_UUID in txt:
        print("root: sheet %s already present, skipping patch" % SHEET_UUID)
        return False
    raise RuntimeError("ui_board sheet missing from root; not modifying root here")


# ---------------------------------------------------------------- checks ----
def check_file(path, check_power=False):
    raw = open(path, "rb").read()
    txt = raw.decode("utf-8-sig")
    lf = txt.count("\n")
    crlf = txt.count("\r\n")
    lf_only = lf - crlf
    op = txt.count("(")
    cl = txt.count(")")
    uuids = re.findall(r'\(uuid "([0-9a-f\-]+)"\)', txt)
    print("file: %s" % path)
    print("  bytes=%d lines=%d parens(=%d, )=%d balanced=%s" % (len(raw), lf, op, cl, op == cl))
    print("  LF=%d CRLF=%d LF_ONLY=%d" % (lf, crlf, lf_only))
    print("  uuid strings=%d unique=%d" % (len(uuids), len(set(uuids))))
    ok = (op == cl) and (lf_only == 0) and (len(uuids) == len(set(uuids)))
    if check_power:
        power_ids = re.findall(r'"(power:[^"]*)"', txt)
        foreign = sorted(set(p for p in power_ids if p != LIB_FLAG))
        lib_ids = re.findall(r'\(lib_id "([^"]+)"\)', txt)
        foreign_inst = sorted(set(l for l in lib_ids if l.startswith("power:") and l != LIB_FLAG))
        npwr = len(re.findall(r'\(power\)', txt))
        print("  power:PWR_FLAG strings=%d, (power) markers=%d, foreign power=%s" %
              (txt.count(LIB_FLAG), npwr, foreign + foreign_inst))
        bad_globals = []
        for bad in ("power:GND", "power:+3V3", "power:VCC", "power:+5V",
                    "power:3V3", "power:VBUS"):
            if bad in txt:
                bad_globals.append(bad)
        print("  named global power symbols found=%s" % bad_globals)
        ok = ok and (not foreign) and (not foreign_inst) and (npwr == 1) and (not bad_globals)
    return ok


def main():
    lib_blocks = load_symbols(SYMS_FILE)
    need = list(LIB_ORDER)
    for n in need:
        if n not in lib_blocks:
            raise RuntimeError("missing symbol block in %s: %s" % (SYMS_FILE, n))
    print("loaded symbol blocks: %s" % ", ".join(need))

    load_lib_pins(lib_blocks)
    build_layout()
    finalize_wires()
    errs = validate()
    if errs:
        print("VALIDATION ERRORS (%d):" % len(errs))
        for e in errs[:50]:
            print("  -", e)
        raise SystemExit(1)
    print("geometry/connectivity validation: OK")

    load_existing_uuids(OUT_SCH)
    content = render_sch(lib_blocks)
    with open(OUT_SCH, "wb") as f:
        f.write(content.encode("utf-8"))
    print("wrote %s (%d bytes)" % (OUT_SCH, len(content)))

    patch_root_sheet()

    # stats
    refs = [s["ref"] for s in E["symbols"]]
    nets = {}
    for net, x, y, ang in E["labels"]:
        nets[net] = nets.get(net, 0) + 1
    print("symbols=%d pins=%d wires=%d junctions=%d labels=%d no_connects=%d texts=%d hidden_nc=%d" % (
        len(E["symbols"]), len(E["pins"]), len(E["wires"]), len(E["junctions"]), len(E["labels"]),
        len(E["no_connects"]), len(E["texts"]), len(E["hidden_nc"])))
    print("refs: %s" % ", ".join(refs))
    print("nets (%d):" % len(nets))
    for k in sorted(nets):
        print("  %-12s %d" % (k, nets[k]))

    ok1 = check_file(OUT_SCH, check_power=True)
    ok2 = check_file(ROOT_SCH, check_power=False)
    print("RESULT: %s" % ("OK" if (ok1 and ok2) else "FAIL"))
    if not (ok1 and ok2):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
