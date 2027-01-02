import pathlib, re

def find_block(text, marker, start=0):
    i = text.find(marker, start)
    if i == -1:
        return None
    depth, j, in_str = 0, i, False
    while j < len(text):
        c = text[j]
        if c == '"' and (j == 0 or text[j - 1] != '\\'):
            in_str = not in_str
        elif not in_str:
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    return (i, j + 1, text[i:j + 1])
        j += 1
    return None

# 1. Line endings of root schematic
p_root = pathlib.Path(r"d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch")
raw = p_root.read_bytes()
crlf = raw.count(b"\r\n")
lf_only = raw.count(b"\n") - crlf
print(f"ROOT: bytes={len(raw)}, CRLF={crlf}, LF_ONLY={lf_only}")

# 2. Extract SRV05-4 from Power_Protection.kicad_sym
p_pp = pathlib.Path(r"D:\Kicad\share\kicad\symbols\Power_Protection.kicad_sym")
t_pp = p_pp.read_text(encoding="utf-8")
_, _, srv = find_block(t_pp, '\t(symbol "SRV05-4"\n')
print("=== SRV05-4 SYMBOL ===")
print(srv)

# 3. Verify footprint Package_TO_SOT_SMD:SOT-23-6 pads
p_fp = pathlib.Path(r"D:\Kicad\share\kicad\footprints\Package_TO_SOT_SMD.pretty\SOT-23-6.kicad_mod")
t_fp = p_fp.read_text(encoding="utf-8")
pads = sorted(set(re.findall(r'\(pad "([^"]+)"', t_fp)))
print("SOT-23-6 pads:", pads)

# 4. Check Library:GND and root sheet symbol pins for J1, R1, R2
sch = p_root.read_text(encoding="utf-8")
# Check exact lines for R1, R2
for ref in ("R1", "R2", "TP1", "#PWR03"):
    pos = 0
    while True:
        blk = find_block(sch, "(symbol\n", pos)
        if not blk:
            blk = find_block(sch, "(symbol ", pos)
        if not blk:
            break
        _, pos, body = blk
        if f'(property "Reference" "{ref}"' in body:
            at = re.search(r'\(at ([\d.-]+) ([\d.-]+) ([\d.-]+)\)', body)
            print(f"PLACED {ref}: at {at.groups()}")
            break

# 5. Check pin lengths of Library:R and Library:GND
for sym_name in ("Library:R", "Library:GND"):
    blk = find_block(sch, f'(symbol "{sym_name}"')
    if blk:
        lens = re.findall(r'\(pin [^\n]+\n\s*\(at ([^)]+)\)\n\s*\(length ([^)]+)\)', blk[2])
        print(f"{sym_name} pins:", lens)

# 6. Check sheet box 'ui_board' and 'power' and 'mcu' and 'codec' bounds + text/title
for m in re.finditer(r'\(sheet\s+\(at ([\d.-]+) ([\d.-]+)\)\s+\(size ([\d.-]+) ([\d.-]+)\)', sch):
    x, y, w, h = map(float, m.groups())
    print(f"SHEET box: x={x}..{x+w:.3f}, y={y}..{y+h:.3f}")

# 7. Check existing UUID count and check all paper/bbox
print("A5 size is 210 x 148 mm")
m_sheet_pins = re.findall(r'\(pin "([^"]+)" (\w+)\s+\(at ([\d.-]+) ([\d.-]+) ([\d.-]+)\)', sch)
print("ROOT sheet pins:", m_sheet_pins)
