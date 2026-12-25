import re
import uuid

mcu_path = r'd:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch'
fp_ec11 = 'Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm'
inst_path = '/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712'
targets = {
    '5d809297-81dd-46e2-aceb-601132e98c8d': 'SW2',
    '39003bf6-5211-4459-9105-ee736a980881': 'SW3',
}

def find_block_end(s, start_idx):
    d = 0
    i = start_idx
    while i < len(s):
        c = s[i]
        if c == '"':
            i += 1
            while i < len(s):
                if s[i] == '\\':
                    i += 2
                    continue
                if s[i] == '"':
                    break
                i += 1
        elif c == '(':
            d += 1
        elif c == ')':
            d -= 1
            if d == 0:
                return i + 1
        i += 1
    raise RuntimeError(f'Unclosed block at {start_idx}')

def make_wire(x1, y1, x2, y2):
    return (
        f'\n\t(wire\n'
        f'\t\t(pts\n'
        f'\t\t\t(xy {x1:g} {y1:g}) (xy {x2:g} {y2:g})\n'
        f'\t\t)\n'
        f'\t\t(stroke\n'
        f'\t\t\t(width 0)\n'
        f'\t\t\t(type default)\n'
        f'\t\t)\n'
        f'\t\t(uuid "{uuid.uuid4()}")\n'
        f'\t)'
    )

def make_label(name, x, y, ang, justify):
    return (
        f'\n\t(label "{name}"\n'
        f'\t\t(at {x:g} {y:g} {ang})\n'
        f'\t\t(effects\n'
        f'\t\t\t(font\n'
        f'\t\t\t\t(size 1.27 1.27)\n'
        f'\t\t\t)\n'
        f'\t\t\t(justify {justify})\n'
        f'\t\t)\n'
        f'\t\t(uuid "{uuid.uuid4()}")\n'
        f'\t)'
    )

def make_gnd(ref, x, y, rot):
    vx, vy = (x - 3.81, y) if rot == 270 else (x, y + 6.35)
    return (
        f'\n\t(symbol\n'
        f'\t\t(lib_id "power:GND")\n'
        f'\t\t(at {x:g} {y:g} {rot})\n'
        f'\t\t(unit 1)\n'
        f'\t\t(exclude_from_sim no)\n'
        f'\t\t(in_bom yes)\n'
        f'\t\t(on_board yes)\n'
        f'\t\t(dnp no)\n'
        f'\t\t(fields_autoplaced yes)\n'
        f'\t\t(uuid "{uuid.uuid4()}")\n'
        f'\t\t(property "Reference" "{ref}"\n'
        f'\t\t\t(at {x:g} {y + 6.35:g} 0)\n'
        f'\t\t\t(effects\n'
        f'\t\t\t\t(font\n'
        f'\t\t\t\t\t(size 1.27 1.27)\n'
        f'\t\t\t\t)\n'
        f'\t\t\t\t(hide yes)\n'
        f'\t\t\t)\n'
        f'\t\t)\n'
        f'\t\t(property "Value" "GND"\n'
        f'\t\t\t(at {vx:g} {vy:g} 0)\n'
        f'\t\t\t(effects\n'
        f'\t\t\t\t(font\n'
        f'\t\t\t\t\t(size 1.27 1.27)\n'
        f'\t\t\t\t)\n'
        f'\t\t\t)\n'
        f'\t\t)\n'
        f'\t\t(property "Footprint" ""\n'
        f'\t\t\t(at {x:g} {y:g} 0)\n'
        f'\t\t\t(effects\n'
        f'\t\t\t\t(font\n'
        f'\t\t\t\t\t(size 1.27 1.27)\n'
        f'\t\t\t\t)\n'
        f'\t\t\t\t(hide yes)\n'
        f'\t\t\t)\n'
        f'\t\t)\n'
        f'\t\t(property "Datasheet" ""\n'
        f'\t\t\t(at {x:g} {y:g} 0)\n'
        f'\t\t\t(effects\n'
        f'\t\t\t\t(font\n'
        f'\t\t\t\t\t(size 1.27 1.27)\n'
        f'\t\t\t\t)\n'
        f'\t\t\t\t(hide yes)\n'
        f'\t\t\t)\n'
        f'\t\t)\n'
        f'\t\t(property "Description" "Power symbol creates a global label with name \\"GND\\" , ground"\n'
        f'\t\t\t(at {x:g} {y:g} 0)\n'
        f'\t\t\t(effects\n'
        f'\t\t\t\t(font\n'
        f'\t\t\t\t\t(size 1.27 1.27)\n'
        f'\t\t\t\t)\n'
        f'\t\t\t\t(hide yes)\n'
        f'\t\t\t)\n'
        f'\t\t)\n'
        f'\t\t(pin "1"\n'
        f'\t\t\t(uuid "{uuid.uuid4()}")\n'
        f'\t\t)\n'
        f'\t\t(instances\n'
        f'\t\t\t(project "sound_sensor"\n'
        f'\t\t\t\t(path "{inst_path}"\n'
        f'\t\t\t\t\t(reference "{ref}")\n'
        f'\t\t\t\t\t(unit 1)\n'
        f'\t\t\t\t)\n'
        f'\t\t\t)\n'
        f'\t\t)\n'
        f'\t)'
    )

with open(mcu_path, 'rb') as f:
    raw = f.read()
crlf = b'\r\n' in raw
text = raw.decode('utf-8').replace('\r\n', '\n')

# Ensure #PWR090..#PWR093 are not used in mcu.kicad_sch
for r in ('#PWR090', '#PWR091', '#PWR092', '#PWR093'):
    assert f'"{r}"' not in text, f'{r} already exists!'

ls = text.find('(lib_symbols')
le = find_block_end(text, ls)
head = text[:le]
body = text[le:]

out = []
pos = 0
updated = []
while pos < len(body):
    m = re.search(r'\n\t\(symbol\b', body[pos:])
    if not m:
        out.append(body[pos:])
        break
    start = pos + m.start()
    out.append(body[pos:start])
    end = find_block_end(body, start + 2)
    blk = body[start:end]
    um = re.search(r'\(uuid "([^"]+)"\)', blk)
    if um and um.group(1) in targets:
        ref = targets[um.group(1)]
        fm = re.search(r'(\(property "Footprint" )"([^"]*)"', blk)
        assert fm is not None, f'No Footprint property in {ref}'
        blk = blk[:fm.start()] + f'{fm.group(1)}"{fp_ec11}"' + blk[fm.end():]
        updated.append((ref, fm.group(2), fp_ec11))
    out.append(blk)
    pos = end

assert len(updated) == 2, f'Expected 2 updated encoders, got {updated}'
new_body = ''.join(out)

additions = [
    # SW2 (at 135.255, 57.785)
    make_wire(127.635, 55.245, 125.095, 55.245),
    make_label('PA0', 125.095, 55.245, 180, 'right bottom'),
    make_wire(127.635, 57.785, 125.095, 57.785),
    make_gnd('#PWR090', 125.095, 57.785, 270),
    make_wire(127.635, 60.325, 125.095, 60.325),
    make_label('PA1', 125.095, 60.325, 180, 'right bottom'),
    make_wire(142.875, 55.245, 145.415, 55.245),
    make_label('PA2', 145.415, 55.245, 0, 'left bottom'),
    make_wire(142.875, 60.325, 145.415, 60.325),
    make_wire(145.415, 60.325, 145.415, 62.865),
    make_gnd('#PWR091', 145.415, 62.865, 0),
    # SW3 (at 135.255, 76.835)
    make_wire(127.635, 74.295, 125.095, 74.295),
    make_label('PB4', 125.095, 74.295, 180, 'right bottom'),
    make_wire(127.635, 76.835, 125.095, 76.835),
    make_gnd('#PWR092', 125.095, 76.835, 270),
    make_wire(127.635, 79.375, 125.095, 79.375),
    make_label('PB5', 125.095, 79.375, 180, 'right bottom'),
    make_wire(142.875, 74.295, 145.415, 74.295),
    make_label('PB3', 145.415, 74.295, 0, 'left bottom'),
    make_wire(142.875, 79.375, 145.415, 79.375),
    make_wire(145.415, 79.375, 145.415, 81.915),
    make_gnd('#PWR093', 145.415, 81.915, 0),
]

ins = new_body.rfind('\n\t(sheet_instances')
if ins == -1:
    ins = new_body.rfind('\n)')
new_body = new_body[:ins] + ''.join(additions) + new_body[ins:]
new_text = head + new_body

# Verify balanced parens
d = 0
k = 0
while k < len(new_text):
    c = new_text[k]
    if c == '"':
        k += 1
        while k < len(new_text):
            if new_text[k] == '\\':
                k += 2
                continue
            if new_text[k] == '"':
                break
            k += 1
    elif c == '(':
        d += 1
    elif c == ')':
        d -= 1
    k += 1
assert d == 0, f'Unbalanced parens: {d}'

with open(mcu_path, 'wb') as f:
    f.write((new_text.replace('\n', '\r\n') if crlf else new_text).encode('utf-8'))

print('Updated footprints:', updated)
print('Inserted elements:', len(additions))
