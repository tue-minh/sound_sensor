import os
import re
import uuid

SRC = r"d:\Project_Kicad\sound_sensor\.tmp\p1\mcu_pre_12.kicad_sch"
DST = r"d:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch"
CHECK_DIR = r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan"

EOL = "\r\n"
INSTANCE_PATH = "/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712"
JST4 = "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"
CONN4_LIB = "Connector_Generic_MountingPin:Conn_01x04_MountingPin"


def find_block_end(s, open_idx):
    depth = 0
    in_str = False
    esc = False
    i = open_idx
    while i < len(s):
        c = s[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    return i + 1
        i += 1
    raise RuntimeError("unbalanced parentheses in block")


def find_top_blocks(text, prefix_regex):
    res = []
    pat = re.compile(r"(?m)^\t" + prefix_regex + r"\r?\n")
    for m in pat.finditer(text):
        start = m.start()
        end = find_block_end(text, start + 1)
        res.append((start, end, text[start:end]))
    return res


def edit_top_block(text, prefix_regex, pred, transform, desc):
    matches = [b for b in find_top_blocks(text, prefix_regex) if pred(b[2])]
    if len(matches) != 1:
        raise RuntimeError(f"{desc}: expected 1 match, got {len(matches)}")
    start, end, block = matches[0]
    new_block = transform(block)
    return text[:start] + new_block + text[end:]


def delete_top_block(text, prefix_regex, pred, desc):
    matches = [b for b in find_top_blocks(text, prefix_regex) if pred(b[2])]
    if len(matches) != 1:
        raise RuntimeError(f"{desc}: expected 1 match, got {len(matches)}")
    start, end, block = matches[0]
    end2 = end + len(EOL) if text[end:end + len(EOL)] == EOL else end
    return text[:start] + text[end2:]


def insert_after_block(text, prefix_regex, pred, new_blocks, desc):
    matches = [b for b in find_top_blocks(text, prefix_regex) if pred(b[2])]
    if len(matches) != 1:
        raise RuntimeError(f"{desc}: expected 1 match, got {len(matches)}")
    start, end, block = matches[0]
    joined = EOL.join(new_blocks)
    return text[:end] + EOL + joined + text[end:]


def edit_symbol(text, sym_uuid, transform, desc):
    target = f'(uuid "{sym_uuid}")'
    return edit_top_block(
        text,
        r"\(symbol",
        lambda b: target in b,
        transform,
        desc,
    )


def remove_pin(block, num):
    pat = re.compile(
        r'\t\t\(pin "' + re.escape(str(num)) + r'"\r\n'
        r'\t\t\t\(uuid "[^"]+"\)\r\n'
        r"\t\t\)\r\n"
    )
    matches = list(pat.finditer(block))
    if len(matches) != 1:
        raise RuntimeError(f"pin {num}: expected 1 match, got {len(matches)}")
    m = matches[0]
    return block[:m.start()] + block[m.end():]


def wire_pts(x1, y1, x2, y2):
    return f"(xy {x1} {y1}) (xy {x2} {y2})"


def update_wire(text, old_pts, new_pts, desc):
    def pred(b):
        return old_pts in b

    def tr(b):
        if b.count(old_pts) != 1:
            raise RuntimeError(f"{desc}: old pts count != 1")
        return b.replace(old_pts, new_pts)

    return edit_top_block(text, r"\(wire", pred, tr, desc)


def delete_wire(text, pts, desc):
    return delete_top_block(text, r"\(wire", lambda b: pts in b, desc)


def delete_label(text, name, x, y, desc):
    at = f"(at {x} {y} 180)"
    return delete_top_block(
        text,
        r'\(label "' + re.escape(name) + r'"',
        lambda b: at in b,
        desc,
    )


def wire_block(x1, y1, x2, y2):
    u = str(uuid.uuid4())
    return (
        "\t(wire" + EOL +
        "\t\t(pts" + EOL +
        f"\t\t\t(xy {x1} {y1}) (xy {x2} {y2})" + EOL +
        "\t\t)" + EOL +
        "\t\t(stroke" + EOL +
        "\t\t\t(width 0)" + EOL +
        "\t\t\t(type default)" + EOL +
        "\t\t)" + EOL +
        f'\t\t(uuid "{u}")' + EOL +
        "\t)"
    )


def label_block(name, x, y):
    u = str(uuid.uuid4())
    return (
        f'\t(label "{name}"' + EOL +
        f"\t\t(at {x} {y} 180)" + EOL +
        "\t\t(effects" + EOL +
        "\t\t\t(font" + EOL +
        "\t\t\t\t(size 1.27 1.27)" + EOL +
        "\t\t\t)" + EOL +
        "\t\t\t(justify right bottom)" + EOL +
        "\t\t)" + EOL +
        f'\t\t(uuid "{u}")' + EOL +
        "\t)"
    )


def fresh_uuids(block):
    return re.sub(
        r'\(uuid "[0-9a-fA-F-]+"\)',
        lambda m: f'(uuid "{uuid.uuid4()}")',
        block,
    )


with open(SRC, "r", encoding="utf-8", newline="") as f:
    text = f.read()

if "\r\n" not in text:
    raise RuntimeError("source does not use CRLF")

# ---------------------------------------------------------------------------
# 1. J2 BOOT0 footprint -> 1.27 mm THT
# ---------------------------------------------------------------------------
def t_j2(b):
    old = '(property "Footprint" "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"'
    new = '(property "Footprint" "Connector_PinHeader_1.27mm:PinHeader_1x02_P1.27mm_Vertical"'
    if b.count(old) != 1:
        raise RuntimeError("J2 footprint property not found exactly once")
    return b.replace(old, new)


text = edit_symbol(text, "f15d63c3-a4e6-41a0-815a-ab74d35ad3b2", t_j2, "J2 footprint")

# ---------------------------------------------------------------------------
# 2. J9 LCD_SPI -> LCD_SPI_1, 01x04, move to 228.6 33.02
# ---------------------------------------------------------------------------
def t_j9(b):
    b = b.replace(
        '(lib_id "Connector_Generic_MountingPin:Conn_01x07_MountingPin")',
        f'(lib_id "{CONN4_LIB}")',
    )
    b = b.replace('(property "Value" "LCD_SPI"', '(property "Value" "LCD_SPI_1"')
    b = b.replace(
        '"Connector_JST:JST_SH_SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal"',
        f'"{JST4}"',
    )
    b = b.replace("single row, 01x07,", "single row, 01x04,")
    if b.count("(at 228.6 38.1 0)") != 4:
        raise RuntimeError("J9 position occurrences != 4")
    b = b.replace("(at 228.6 38.1 0)", "(at 228.6 33.02 0)")
    if b.count("(at 228.6 27.94 0)") != 1:
        raise RuntimeError("J9 ref position not found")
    b = b.replace("(at 228.6 27.94 0)", "(at 228.6 22.86 0)")
    if b.count("(at 230.886 38.1 90)") != 1:
        raise RuntimeError("J9 value position not found")
    b = b.replace("(at 230.886 38.1 90)", "(at 230.886 33.02 90)")
    for pin in ("5", "6", "7"):
        b = remove_pin(b, pin)
    return b


text = edit_symbol(text, "0c0cf91e-8c2d-4e88-99d6-65b82ef1a821", t_j9, "J9")

# ---------------------------------------------------------------------------
# 4. J10 COMM_UART -> 01x04, move to 228.6 86.36
# ---------------------------------------------------------------------------
def t_j10(b):
    b = b.replace(
        '(lib_id "Connector_Generic_MountingPin:Conn_01x05_MountingPin")',
        f'(lib_id "{CONN4_LIB}")',
    )
    b = b.replace(
        '"Connector_JST:JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal"',
        f'"{JST4}"',
    )
    b = b.replace("single row, 01x05,", "single row, 01x04,")
    if b.count("(at 228.6 88.9 0)") != 4:
        raise RuntimeError("J10 position occurrences != 4")
    b = b.replace("(at 228.6 88.9 0)", "(at 228.6 86.36 0)")
    if b.count("(at 228.6 81.28 0)") != 1:
        raise RuntimeError("J10 ref position not found")
    b = b.replace("(at 228.6 81.28 0)", "(at 228.6 78.74 0)")
    if b.count("(at 230.886 88.9 90)") != 1:
        raise RuntimeError("J10 value position not found")
    b = b.replace("(at 230.886 88.9 90)", "(at 230.886 86.36 90)")
    b = remove_pin(b, "5")
    return b


text = edit_symbol(text, "8036b38e-1d8f-45ff-9a60-a4e6ade82650", t_j10, "J10")

# ---------------------------------------------------------------------------
# 5. J12 GPIO_TIM -> 01x04, move to 266.7 86.36
# ---------------------------------------------------------------------------
def t_j12(b):
    b = b.replace(
        '(lib_id "Connector_Generic_MountingPin:Conn_01x05_MountingPin")',
        f'(lib_id "{CONN4_LIB}")',
    )
    b = b.replace(
        '"Connector_JST:JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal"',
        f'"{JST4}"',
    )
    b = b.replace("single row, 01x05,", "single row, 01x04,")
    if b.count("(at 266.7 88.9 0)") != 4:
        raise RuntimeError("J12 position occurrences != 4")
    b = b.replace("(at 266.7 88.9 0)", "(at 266.7 86.36 0)")
    if b.count("(at 266.7 81.28 0)") != 1:
        raise RuntimeError("J12 ref position not found")
    b = b.replace("(at 266.7 81.28 0)", "(at 266.7 78.74 0)")
    if b.count("(at 268.986 88.9 90)") != 1:
        raise RuntimeError("J12 value position not found")
    b = b.replace("(at 268.986 88.9 90)", "(at 268.986 86.36 90)")
    b = remove_pin(b, "5")
    return b


text = edit_symbol(text, "3f291882-3f7f-47ae-a717-bb690baa0094", t_j12, "J12")

# ---------------------------------------------------------------------------
# Move #PWR095 from 228.6 55.88 -> 228.6 48.26 (J9 MP)
# ---------------------------------------------------------------------------
def t_pwr095(b):
    if b.count("(at 228.6 55.88 0)") != 4:
        raise RuntimeError("#PWR095 position occurrences != 4")
    b = b.replace("(at 228.6 55.88 0)", "(at 228.6 48.26 0)")
    if b.count("(at 228.6 62.23 0)") != 1:
        raise RuntimeError("#PWR095 ref position not found")
    b = b.replace("(at 228.6 62.23 0)", "(at 228.6 54.61 0)")
    if b.count("(at 228.6 60.96 0)") != 1:
        raise RuntimeError("#PWR095 value position not found")
    b = b.replace("(at 228.6 60.96 0)", "(at 228.6 53.34 0)")
    return b


text = edit_symbol(text, "443e0b55-1f78-4f3d-b5b3-a32100779853", t_pwr095, "#PWR095")

# ---------------------------------------------------------------------------
# Wires: move MP wires, delete stale pin wires
# ---------------------------------------------------------------------------
text = update_wire(
    text,
    wire_pts("228.6", "50.8", "228.6", "55.88"),
    wire_pts("228.6", "43.18", "228.6", "48.26"),
    "J9 MP wire",
)
text = update_wire(
    text,
    wire_pts("228.6", "99.06", "228.6", "104.14"),
    wire_pts("228.6", "96.52", "228.6", "104.14"),
    "J10 MP wire",
)
text = update_wire(
    text,
    wire_pts("266.7", "99.06", "266.7", "104.14"),
    wire_pts("266.7", "96.52", "266.7", "104.14"),
    "J12 MP wire",
)

for x1, y1, x2, y2, desc in [
    ("223.52", "40.64", "218.44", "40.64", "J9 PA4 wire"),
    ("223.52", "43.18", "218.44", "43.18", "J9 PA3 wire"),
    ("223.52", "45.72", "218.44", "45.72", "J9 PB0 wire"),
    ("223.52", "93.98", "218.44", "93.98", "J10 PA8 wire"),
    ("261.62", "93.98", "256.54", "93.98", "J12 PA2 wire"),
]:
    text = delete_wire(text, wire_pts(x1, y1, x2, y2), desc)

# ---------------------------------------------------------------------------
# Labels: delete stale pin labels
# ---------------------------------------------------------------------------
for name, x, y, desc in [
    ("PA4", "218.44", "40.64", "old PA4 label"),
    ("PA3", "218.44", "43.18", "old PA3 label"),
    ("PB0", "218.44", "45.72", "old PB0 label"),
    ("PA8", "218.44", "93.98", "old PA8 label"),
    ("PA2", "256.54", "93.98", "old PA2 label"),
]:
    text = delete_label(text, name, x, y, desc)

# ---------------------------------------------------------------------------
# 3. Add J13 from J11 template
# ---------------------------------------------------------------------------
j11_block = None
for start, end, block in find_top_blocks(text, r"\(symbol"):
    if '(property "Reference" "J11"' in block:
        j11_block = block
        break
if j11_block is None:
    raise RuntimeError("J11 symbol not found")


def t_j13(b):
    b = fresh_uuids(b)
    b = b.replace('(property "Reference" "J11"', '(property "Reference" "J13"')
    b = b.replace('(reference "J11")', '(reference "J13")')
    b = b.replace('(property "Value" "I2C2_EXT"', '(property "Value" "LCD_SPI_2"')
    if b.count("(at 266.7 38.1 0)") != 4:
        raise RuntimeError("J13 template position occurrences != 4")
    b = b.replace("(at 266.7 38.1 0)", "(at 228.6 60.96 0)")
    if b.count("(at 266.7 33.02 0)") != 1:
        raise RuntimeError("J13 template ref position not found")
    b = b.replace("(at 266.7 33.02 0)", "(at 228.6 55.88 0)")
    if b.count("(at 269.24 38.1 90)") != 1:
        raise RuntimeError("J13 template value position not found")
    b = b.replace("(at 269.24 38.1 90)", "(at 231.14 60.96 90)")
    return b


j13_block = t_j13(j11_block)
if INSTANCE_PATH not in j13_block:
    raise RuntimeError("J13 instance path mismatch")

# ---------------------------------------------------------------------------
# #PWR103 from #PWR100 (270 deg), #PWR104 from #PWR101 (0 deg)
# ---------------------------------------------------------------------------
pwr100_block = None
pwr101_block = None
for start, end, block in find_top_blocks(text, r"\(symbol"):
    if '(property "Reference" "#PWR100"' in block:
        pwr100_block = block
    if '(property "Reference" "#PWR101"' in block:
        pwr101_block = block
if pwr100_block is None or pwr101_block is None:
    raise RuntimeError("GND templates not found")


def t_pwr103(b):
    b = fresh_uuids(b)
    b = b.replace('"#PWR100"', '"#PWR103"')
    if b.count("(at 256.54 86.36 270)") != 1:
        raise RuntimeError("#PWR103 template position not found")
    b = b.replace("(at 256.54 86.36 270)", "(at 218.44 66.04 270)")
    if b.count("(at 251.46 87.63 90)") != 1:
        raise RuntimeError("#PWR103 template ref position not found")
    b = b.replace("(at 251.46 87.63 90)", "(at 213.36 67.31 90)")
    if b.count("(at 251.46 86.36 90)") != 1:
        raise RuntimeError("#PWR103 template value position not found")
    b = b.replace("(at 251.46 86.36 90)", "(at 213.36 66.04 90)")
    if b.count("(at 256.54 86.36 0)") != 3:
        raise RuntimeError("#PWR103 template field position occurrences != 3")
    b = b.replace("(at 256.54 86.36 0)", "(at 218.44 66.04 0)")
    return b


def t_pwr104(b):
    b = fresh_uuids(b)
    b = b.replace('"#PWR101"', '"#PWR104"')
    if b.count("(at 266.7 104.14 0)") != 4:
        raise RuntimeError("#PWR104 template position occurrences != 4")
    b = b.replace("(at 266.7 104.14 0)", "(at 228.6 76.2 0)")
    if b.count("(at 266.7 110.49 0)") != 1:
        raise RuntimeError("#PWR104 template ref position not found")
    b = b.replace("(at 266.7 110.49 0)", "(at 228.6 82.55 0)")
    if b.count("(at 266.7 109.22 0)") != 1:
        raise RuntimeError("#PWR104 template value position not found")
    b = b.replace("(at 266.7 109.22 0)", "(at 228.6 81.28 0)")
    return b


pwr103_block = t_pwr103(pwr100_block)
pwr104_block = t_pwr104(pwr101_block)

# Insert J13 + GND symbols right after J11
text = insert_after_block(
    text,
    r"\(symbol",
    lambda b: '(property "Reference" "J11"' in b,
    [j13_block, pwr103_block, pwr104_block],
    "insert J13 + GNDs after J11",
)

# ---------------------------------------------------------------------------
# Add J13 wires, labels
# ---------------------------------------------------------------------------
new_wires = [
    wire_block("223.52", "58.42", "218.44", "58.42"),
    wire_block("223.52", "60.96", "218.44", "60.96"),
    wire_block("223.52", "63.5", "218.44", "63.5"),
    wire_block("223.52", "66.04", "218.44", "66.04"),
    wire_block("228.6", "71.12", "228.6", "76.2"),
]
text = insert_after_block(
    text,
    r"\(wire",
    lambda b: wire_pts("228.6", "43.18", "228.6", "48.26") in b,
    new_wires,
    "insert J13 wires",
)

new_labels = [
    label_block("PA4", "218.44", "58.42"),
    label_block("PA3", "218.44", "60.96"),
    label_block("PB0", "218.44", "63.5"),
]
text = insert_after_block(
    text,
    r'\(label "PA7"',
    lambda b: "(at 218.44 38.1 180)" in b,
    new_labels,
    "insert J13 labels",
)

# ---------------------------------------------------------------------------
# Sanity checks
# ---------------------------------------------------------------------------
if text.count("(reference \"J13\")") != 1:
    raise RuntimeError("J13 reference count != 1")
if text.count("(reference \"#PWR103\")") != 1:
    raise RuntimeError("#PWR103 reference count != 1")
if text.count("(reference \"#PWR104\")") != 1:
    raise RuntimeError("#PWR104 reference count != 1")

depth = 0
in_str = False
esc = False
for ch in text:
    if in_str:
        if esc:
            esc = False
        elif ch == "\\":
            esc = True
        elif ch == '"':
            in_str = False
    else:
        if ch == '"':
            in_str = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                raise RuntimeError("negative paren depth")
if depth != 0:
    raise RuntimeError(f"unbalanced parentheses: depth={depth}")

for i, ch in enumerate(text):
    if ch == "\n" and (i == 0 or text[i - 1] != "\r"):
        raise RuntimeError("bare LF found in output")

os.makedirs(CHECK_DIR, exist_ok=True)

with open(DST, "w", encoding="utf-8", newline="") as f:
    f.write(text)

print("WROTE:", DST)
print("JST4 footprint occurrences:", text.count(f'"{JST4}"'))
print("J13 refs:", text.count('(reference "J13")'))
print("PWR103 refs:", text.count('(reference "#PWR103")'))
print("PWR104 refs:", text.count('(reference "#PWR104")'))
print("Paren depth:", depth)
