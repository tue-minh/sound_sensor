import re
import uuid

PRE = r"d:\Project_Kicad\sound_sensor\.tmp\p1\mcu_pre_15.kicad_sch"
OUT = r"d:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch"
SYM = r"d:\Project_Kicad\sound_sensor\.tmp\p1\r_pack04_sym.txt"
INSTANCE_PATH = "/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712"


def U():
    return str(uuid.uuid4())


with open(PRE, "r", encoding="utf-8", newline="") as fh:
    txt = fh.read()
assert "\r\n" in txt
txt = txt.replace("\r\n", "\n")

with open(SYM, "r", encoding="utf-8", newline="") as fh:
    sym = fh.read().replace("\r\n", "\n").rstrip("\n") + "\n"


def block_end(s, start):
    depth = 0
    i = start
    in_str = False
    while i < len(s):
        c = s[i]
        if in_str:
            if c == "\\":
                i += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError("unbalanced")


def top_blocks(s, head):
    """Yield (start, end) of top-level (one-tab) blocks starting with head."""
    pat = re.compile(r"^\t\(" + re.escape(head) + r"\b", re.M)
    for m in pat.finditer(s):
        st = m.start()
        en = block_end(s, st + 1)
        # include trailing newline
        if en < len(s) and s[en] == "\n":
            en += 1
        yield st, en


removals = []
# 1) R30/R31/R32 symbols
for st, en in top_blocks(txt, "symbol"):
    b = txt[st:en]
    if re.search(r'\(property "Reference" "R3[012]"', b):
        removals.append((st, en, "sym"))
# 2) wires
old_wires = set()
for y in ("25.4", "33.02", "40.64"):
    old_wires.add(f"(xy 142.24 {y}) (xy 144.78 {y})")
    old_wires.add(f"(xy 152.4 {y}) (xy 154.94 {y})")
for st, en in top_blocks(txt, "wire"):
    b = txt[st:en]
    for w in list(old_wires):
        if w in b:
            removals.append((st, en, "wire"))
            old_wires.discard(w)
assert not old_wires, old_wires
# 3) labels
for st, en in top_blocks(txt, "hierarchical_label"):
    b = txt[st:en]
    if '"3v3_sys"' in b and re.search(r"\(at 154\.94 (25\.4|33\.02|40\.64) 0\)", b):
        removals.append((st, en, "label"))

kinds = [k for _, _, k in removals]
assert kinds.count("sym") == 3 and kinds.count("wire") == 6 and kinds.count("label") == 3, kinds
for st, en, _ in sorted(removals, reverse=True):
    txt = txt[:st] + txt[en:]

# lib symbol embed
assert '(symbol "Device:R_Pack04"' not in txt
m = re.search(r"^\t\(lib_symbols\n", txt, re.M)
ls_end = block_end(txt, m.start() + 1)
# insert before closing "\t)" of lib_symbols
close = txt.rfind("\n\t)", m.start(), ls_end) + 1
txt = txt[:close] + sym + txt[close:]


def prop(name, val, at, hide=False, extra=""):
    h = "\n\t\t\t\t(hide yes)" if hide else ""
    return (f'\t\t(property "{name}" "{val}"\n\t\t\t(at {at})\n\t\t\t(effects\n'
            f'\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t){h}\n\t\t\t)\n\t\t)\n')


pins = "".join(f'\t\t(pin "{n}"\n\t\t\t(uuid "{U()}")\n\t\t)\n' for n in range(1, 9))
rn1 = (
    "\t(symbol\n\t\t(lib_id \"Device:R_Pack04\")\n\t\t(at 152.4 33.02 270)\n\t\t(unit 1)\n"
    "\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(dnp no)\n"
    f"\t\t(uuid \"{U()}\")\n"
    + prop("Reference", "RN1", "152.4 24.13 0")
    + prop("Value", "1.5k", "152.4 38.1 0")
    + prop("Footprint", "Resistor_SMD:R_Array_Convex_4x0603", "152.4 33.02 0", hide=True)
    + prop("Datasheet", "~", "152.4 33.02 0", hide=True)
    + prop("Description", "4 resistor network, parallel topology", "152.4 33.02 0", hide=True)
    + pins
    + "\t\t(instances\n\t\t\t(project \"sound_sensor\"\n"
    f"\t\t\t\t(path \"{INSTANCE_PATH}\"\n\t\t\t\t\t(reference \"RN1\")\n\t\t\t\t\t(unit 1)\n"
    "\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n"
)


def wire(x1, y1, x2, y2):
    return (f"\t(wire\n\t\t(pts\n\t\t\t(xy {x1} {y1}) (xy {x2} {y2})\n\t\t)\n"
            f"\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid \"{U()}\")\n\t)\n")


W = [
    (142.24, 25.4, 144.78, 25.4), (144.78, 25.4, 144.78, 27.94), (144.78, 27.94, 147.32, 27.94),
    (142.24, 33.02, 143.51, 33.02), (143.51, 33.02, 143.51, 30.48), (143.51, 30.48, 147.32, 30.48),
    (142.24, 40.64, 144.78, 40.64), (144.78, 40.64, 144.78, 33.02), (144.78, 33.02, 147.32, 33.02),
    (157.48, 27.94, 160.02, 27.94), (157.48, 30.48, 160.02, 30.48), (157.48, 33.02, 160.02, 33.02),
    (160.02, 27.94, 160.02, 30.48), (160.02, 30.48, 160.02, 33.02), (160.02, 30.48, 162.56, 30.48),
]
new = rn1 + "".join(wire(*w) for w in W)
new += (f"\t(junction\n\t\t(at 160.02 30.48)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n"
        f"\t\t(uuid \"{U()}\")\n\t)\n")
new += (f"\t(hierarchical_label \"3v3_sys\"\n\t\t(shape input)\n\t\t(at 162.56 30.48 0)\n"
        f"\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify left)\n\t\t)\n"
        f"\t\t(uuid \"{U()}\")\n\t)\n")
for x, y in ((147.32, 35.56), (157.48, 35.56)):
    new += f"\t(no_connect\n\t\t(at {x} {y})\n\t\t(uuid \"{U()}\")\n\t)\n"

# insert before sheet_instances / embedded_fonts at top level
m = re.search(r"^\t\(sheet_instances\b", txt, re.M) or re.search(r"^\t\(embedded_fonts\b", txt, re.M)
pos = m.start() if m else txt.rstrip("\n").rfind("\n)") + 1
txt = txt[:pos] + new + txt[pos:]

assert block_end(txt, txt.index("(")) == len(txt.rstrip("\n"))
txt = txt.replace("\n", "\r\n")
with open(OUT, "w", encoding="utf-8", newline="") as fh:
    fh.write(txt)
print("OK", kinds)
