import re
import sys
import uuid

sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import block
from flatten09 import flatten

ROOT = 'D:/Project_Kicad/sound_sensor/sound_sensor/'
NL = '\r\n'
PWR_PATH = '/92a3d6fa-5518-4ec1-881a-e49db38cf71d/802301aa-b722-40aa-bd0d-a7dcaf1cdd58'
COD_PATH = '/92a3d6fa-5518-4ec1-881a-e49db38cf71d/9f968dbb-035b-4515-9c38-77d77b53f72f'


def u():
    return str(uuid.uuid4())


def fmt(v):
    return ('%.4f' % v).rstrip('0').rstrip('.')


def crlf(s):
    return s.replace('\r\n', '\n').replace('\n', NL)


def indent_lib(b):
    """lib file symbol block (1-tab nested) -> lib_symbols nesting (2 tabs), LF text"""
    return '\n'.join(('\t' + l if l.strip() else l) for l in ('\t' + b).split('\n')) + '\n'


def prop(name, val, x, y, hide=False, ang=0, just=None):
    return ('\t\t(property "%s" "%s"\n\t\t\t(at %s %s %d)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n'
            '\t\t\t\t)\n%s%s\t\t\t)\n\t\t)\n') % (
        name, val, fmt(x), fmt(y), ang,
        ('\t\t\t\t(justify %s)\n' % just) if just else '',
        '\t\t\t\t(hide yes)\n' if hide else '')


def sym(lib_id, ref, path, x, y, props_txt, pins, ang=0, autoplace=False):
    s = '\t(symbol\n\t\t(lib_id "%s")\n\t\t(at %s %s %d)\n\t\t(unit 1)\n\t\t(exclude_from_sim no)\n' \
        '\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(dnp no)\n%s\t\t(uuid "%s")\n' % (
            lib_id, fmt(x), fmt(y), ang, '\t\t(fields_autoplaced yes)\n' if autoplace else '', u())
    s += props_txt
    for p in pins:
        s += '\t\t(pin "%s"\n\t\t\t(uuid "%s")\n\t\t)\n' % (p, u())
    s += '\t\t(instances\n\t\t\t(project "sound_sensor"\n\t\t\t\t(path "%s"\n\t\t\t\t\t(reference "%s")\n' \
         '\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n' % (path, ref)
    return s


def wire(a, b):
    return ('\t(wire\n\t\t(pts\n\t\t\t(xy %s %s) (xy %s %s)\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n'
            '\t\t)\n\t\t(uuid "%s")\n\t)\n') % (fmt(a[0]), fmt(a[1]), fmt(b[0]), fmt(b[1]), u())


def junction(p):
    return '\t(junction\n\t\t(at %s %s)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "%s")\n\t)\n' % (
        fmt(p[0]), fmt(p[1]), u())


def label(name, x, y, ang=0):
    just = 'right bottom' if ang == 180 else 'left bottom'
    return ('\t(label "%s"\n\t\t(at %s %s %d)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n'
            '\t\t\t(justify %s)\n\t\t)\n\t\t(uuid "%s")\n\t)\n') % (name, fmt(x), fmt(y), ang, just, u())


def hlabel(name, shape, x, y, ang):
    just = 'right' if ang == 180 else 'left'
    return ('\t(hierarchical_label "%s"\n\t\t(shape %s)\n\t\t(at %s %s %d)\n\t\t(effects\n\t\t\t(font\n'
            '\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n\t\t(uuid "%s")\n\t)\n') % (
        name, shape, fmt(x), fmt(y), ang, just, u())


def flag(ref, path, x, y):
    p = prop('Reference', ref, x, y + 2.54, True)
    p += prop('Value', 'PWR_FLAG', x, y - 3.81, True)
    p += prop('Footprint', '', x, y, True)
    p += prop('Datasheet', '~', x, y, True)
    p += prop('Description', 'Special symbol for telling ERC where power comes from', x, y, True)
    return sym('power:PWR_FLAG', ref, path, x, y, p, ['1'])


def gnd(ref, path, x, y):
    p = prop('Reference', ref, x, y + 6.35, True)
    p += prop('Value', 'GND', x, y + 5.08)
    p += prop('Footprint', '', x, y, True)
    p += prop('Datasheet', '', x, y, True)
    p += prop('Description', 'Power symbol creates a global label with name \\"GND\\" , ground', x, y, True)
    return sym('power:GND', ref, path, x, y, p, ['1'], autoplace=True)


# ======================= codec =======================
cod = open(ROOT + 'codec.kicad_sch', encoding='utf8', newline='').read()
assert cod.count('"#FLG01"') == 2 and 'FLG04' not in cod
cod = cod.replace('"#FLG01"', '"#FLG06"')   # existing IOVDD flag: free #FLG01 for power sheet


def split_wire(t, a, b, mid):
    """split wire a->b (existing, exact text match of pts) at mid: keeps original uuid on first half"""
    pat = re.compile(r'(\t\(wire\r\n\t\t\(pts\r\n\t\t\t\(xy %s %s\) \(xy )%s %s(\)\r\n\t\t\)\r\n\t\t\(stroke\r\n(?:.*\r\n){2}\t\t\)\r\n\t\t\(uuid "[0-9a-f-]+"\)\r\n\t\)\r\n)' % (
        re.escape(a[0]), re.escape(a[1]), re.escape(b[0]), re.escape(b[1])))
    m = pat.search(t)
    assert m, (a, b)
    first = m.group(1) + '%s %s' % (mid[0], mid[1]) + m.group(2)
    second = crlf(wire((float(mid[0]), float(mid[1])), (float(b[0]), float(b[1]))))
    return t[:m.start()] + first + second + t[m.end():]


cod = split_wire(cod, ('139.7', '52.07'), ('151.13', '52.07'), ('146.05', '52.07'))
cod = split_wire(cod, ('116.84', '54.61'), ('128.27', '54.61'), ('121.92', '54.61'))
new = flag('#FLG04', COD_PATH, 146.05, 52.07) + junction((146.05, 52.07)) \
    + flag('#FLG05', COD_PATH, 121.92, 54.61) + junction((121.92, 54.61))
assert cod.endswith(NL + ')' + NL)
cod = cod[:-(len(')' + NL))] + crlf(new) + ')' + NL
open(ROOT + 'codec.kicad_sch', 'w', encoding='utf8', newline='').write(cod)

# lib blocks from codec for Device:R and power:PWR_FLAG
r_blk = block(cod, cod.index('\t\t(symbol "Device:R"' + NL) + 2)
f_blk = block(cod, cod.index('\t\t(symbol "power:PWR_FLAG"' + NL) + 2)
assert 'extends' not in r_blk and 'extends' not in f_blk

# ======================= power =======================
pw = open(ROOT + 'power.kicad_sch', encoding='utf8', newline='').read()
assert 'Q1' not in pw
assert pw.count('(paper "A5")') == 1
pw = pw.replace('(paper "A5")', '(paper "A4")')

dmg = crlf(indent_lib(flatten('Transistor_FET.kicad_sym', 'DMG2301L', 'Transistor_FET')))
bjt = crlf(indent_lib(flatten('Transistor_BJT.kicad_sym', 'SS8550', 'Transistor_BJT')))
assert 'extends' not in dmg and 'extends' not in bjt
add_lib = dmg + bjt + '\t\t' + r_blk + NL + '\t\t' + f_blk + NL
k = pw.index('\t\t(symbol "Regulator_Linear:AMS1117-3.3"' + NL)
pw = pw[:k] + add_lib + pw[k:]

# replace hierarchical_label 3v3_sys on U3 side with local label 3v3_ldo
i = pw.index('(uuid "24aa951a-ad01-4592-956e-c5298f5509b6")')
s = pw.rindex('\t(hierarchical_label "3v3_sys"', 0, i)
e = pw.index(NL + '\t)' + NL, i) + len(NL + '\t)' + NL)
assert 'at 116.84 41.91 0' in pw[s:e]
pw = pw[:s] + crlf(label('3v3_ldo', 116.84, 41.91, 0)) + pw[e:]

items = ''
syms = ''
FP_SOT = 'Package_TO_SOT_SMD:SOT-23'
FP_R = 'Resistor_SMD:R_0603_1608Metric'
FP_C = 'Capacitor_SMD:C_0603_1608Metric'
pwr_n = [43]


def next_pwr():
    r = '#PWR%03d' % pwr_n[0]
    pwr_n[0] += 1
    return r


def qsym(ref, lib, value, x, y):
    p = prop('Reference', ref, x + 5.08, y - 1.905, just='left')
    p += prop('Value', value, x + 5.08, y, just='left')
    p += prop('Footprint', FP_SOT, x + 5.08, y + 1.905, True, just='left')
    p += prop('Datasheet', '~', x, y, True)
    p += prop('Description', 'P-Channel MOSFET, SOT-23' if 'FET' in lib else
              'General Purpose PNP Transistor, SOT-23', x, y, True)
    return sym(lib, ref, PWR_PATH, x, y, p, ['1', '2', '3'])


def rsym(ref, x, y):
    p = prop('Reference', ref, x - 2.54, y - 1.27, just='right')
    p += prop('Value', '10k', x - 2.54, y + 1.27, just='right')
    p += prop('Footprint', FP_R, x, y, True)
    p += prop('Datasheet', '~', x, y, True)
    p += prop('Description', 'Resistor', x, y, True)
    return sym('Device:R', ref, PWR_PATH, x, y, p, ['1', '2'])


def rsym_r(ref, x, y):
    p = prop('Reference', ref, x + 2.54, y - 1.27, just='left')
    p += prop('Value', '10k', x + 2.54, y + 1.27, just='left')
    p += prop('Footprint', FP_R, x, y, True)
    p += prop('Datasheet', '~', x, y, True)
    p += prop('Description', 'Resistor', x, y, True)
    return sym('Device:R', ref, PWR_PATH, x, y, p, ['1', '2'])


def branch(dy, q_fet, q_pnp_in, q_pnp_out, r_a, r_b, in_net, in_hier):
    global items, syms
    y0 = 63.5 + dy
    # Q_in (diode-connected PNP, E -> input net)
    syms += qsym(q_pnp_in, 'Transistor_BJT:SS8550', 'SS8550', 160.02, y0)
    syms += qsym(q_pnp_out, 'Transistor_BJT:SS8550', 'SS8550', 187.96, y0)
    syms += qsym(q_fet, 'Transistor_FET:DMG2301L', 'SI2301', 226.06, 53.34 + dy)
    syms += rsym(r_a, 152.4, 71.12 + dy)
    syms += rsym_r(r_b, 208.28, 60.96 + dy)
    W = []
    # base/collector tie of the diode-connected PNP + Q_out base
    W += [((162.56, 58.42 + dy), (162.56, 55.88 + dy)), ((162.56, 55.88 + dy), (152.4, 55.88 + dy)),
          ((152.4, 55.88 + dy), (152.4, 63.5 + dy)), ((152.4, 63.5 + dy), (154.94, 63.5 + dy)),
          ((152.4, 63.5 + dy), (152.4, 67.31 + dy)),
          ((182.88, 63.5 + dy), (177.8, 63.5 + dy)), ((177.8, 63.5 + dy), (177.8, 55.88 + dy)),
          ((177.8, 55.88 + dy), (162.56, 55.88 + dy)),
          # Q_out collector -> FET gate + R_b
          ((190.5, 58.42 + dy), (190.5, 53.34 + dy)), ((190.5, 53.34 + dy), (208.28, 53.34 + dy)),
          ((208.28, 53.34 + dy), (220.98, 53.34 + dy)), ((208.28, 53.34 + dy), (208.28, 57.15 + dy)),
          # emitter stubs / FET stubs
          ((162.56, 68.58 + dy), (165.1, 68.58 + dy)), ((190.5, 68.58 + dy), (193.04, 68.58 + dy)),
          ((228.6, 48.26 + dy), (231.14, 48.26 + dy)), ((228.6, 58.42 + dy), (231.14, 58.42 + dy))]
    for a, b in W:
        items += wire(a, b)
    items += junction((162.56, 55.88 + dy)) + junction((152.4, 63.5 + dy)) + junction((208.28, 53.34 + dy))
    # nets
    if in_hier:
        items += hlabel(in_net, 'input', 165.1, 68.58 + dy, 0)
    else:
        items += label(in_net, 165.1, 68.58 + dy, 0)
    items += label('3v3_sys', 193.04, 68.58 + dy, 0)
    items += label(in_net, 231.14, 48.26 + dy, 0)
    items += label('3v3_sys', 231.14, 58.42 + dy, 0)
    # GND symbols
    syms += gnd(next_pwr(), PWR_PATH, 152.4, 74.93 + dy)
    syms += gnd(next_pwr(), PWR_PATH, 208.28, 64.77 + dy)


branch(0, 'Q1', 'Q2', 'Q3', 'R26', 'R27', '3v3_ldo', False)
branch(50.8, 'Q4', 'Q5', 'Q6', 'R28', 'R29', '3v3_swd', True)

# output block: C30 + 3v3_sys hier label + flags
p = prop('Reference', 'C30', 264.16, 82.55, just='left')
p += prop('Value', '10uF', 264.16, 85.09, just='left')
p += prop('Footprint', FP_C, 261.62, 83.82, True)
p += prop('Datasheet', '~', 261.62, 83.82, True)
p += prop('Description', 'Unpolarized capacitor', 261.62, 83.82, True)
syms += sym('Device:C', 'C30', PWR_PATH, 261.62, 83.82, p, ['1', '2'])
items += wire((261.62, 80.01), (261.62, 76.2)) + wire((261.62, 76.2), (256.54, 76.2))
items += hlabel('3v3_sys', 'input', 256.54, 76.2, 180)
items += junction((261.62, 76.2))
syms += flag('#FLG03', PWR_PATH, 261.62, 76.2)
items += wire((261.62, 87.63), (261.62, 88.9)) + wire((261.62, 88.9), (261.62, 90.17)) \
    + wire((261.62, 88.9), (266.7, 88.9)) + junction((261.62, 88.9))
syms += gnd(next_pwr(), PWR_PATH, 261.62, 90.17)
syms += flag('#FLG02', PWR_PATH, 266.7, 88.9)
# 5v flag on the existing 5v junction (U3.VI / C10.2 / 5v wire)
syms += flag('#FLG01', PWR_PATH, 87.63, 41.91)

a = pw.index('(uuid "fc8d9c20-57ae-43d2-9a58-df166a71e586")')   # 3v3_analog hier label
a = pw.index(NL + '\t)' + NL, a) + len(NL + '\t)' + NL)
pw = pw[:a] + crlf(items) + pw[a:]
assert pw.endswith(NL + ')' + NL)
pw = pw[:-(len(')' + NL))] + crlf(syms) + ')' + NL
open(ROOT + 'power.kicad_sch', 'w', encoding='utf8', newline='').write(pw)
print('done', pwr_n[0] - 1)
