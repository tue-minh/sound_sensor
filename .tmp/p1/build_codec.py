"""Rebuild the body of codec.kicad_sch (P1 task). Run: python build_codec.py <src> <dst>"""
import re
import sys
import uuid

sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import block

SRC = sys.argv[1]
DST = sys.argv[2]
SYMDIR = 'D:/Kicad/share/kicad/symbols/'
PATH = '/92a3d6fa-5518-4ec1-881a-e49db38cf71d/9f968dbb-035b-4515-9c38-77d77b53f72f'

src = open(SRC, encoding='utf8').read()

used_uuids = set(re.findall(r'\(uuid "([0-9a-f-]{36})"\)', src))


def newid():
    while True:
        u = str(uuid.uuid4())
        if u not in used_uuids:
            used_uuids.add(u)
            return u


def f(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def pt(p):
    return (round(p[0], 4), round(p[1], 4))


# ---------------------------------------------------------------- library symbols
def lib_from(fname, name, prefix):
    t = open(SYMDIR + fname, encoding='utf8').read()
    i = t.index('\t(symbol "%s"' % name)
    b = block(t, i + 1)
    b = b.replace('(symbol "%s"' % name, '(symbol "%s:%s"' % (prefix, name), 1)
    lines = b.split('\n')
    return '\t\t' + lines[0] + '\n' + '\n'.join('\t' + l for l in lines[1:]) + '\n'


def lib_existing(name):
    i = src.index('\t\t(symbol "%s"' % name)
    return block(src, i + 2) and ('\t\t' + block(src, i + 2) + '\n')


lib_text = '\t(lib_symbols\n'
lib_text += lib_from('Connector_Audio.kicad_sym', 'AudioJack4', 'Connector_Audio')
lib_text += lib_from('Connector_Generic.kicad_sym', 'Conn_01x03', 'Connector_Generic')
lib_text += lib_existing('Device:C')
lib_text += lib_from('Device.kicad_sym', 'C_Polarized', 'Device')
lib_text += lib_from('Device.kicad_sym', 'FerriteBead', 'Device')
lib_text += lib_existing('Device:R')
lib_text += lib_existing('TLV320AIC3204IRHBR:TLV320AIC3204IRHBR')
lib_text += lib_existing('power:GND')
lib_text += lib_from('power.kicad_sym', 'PWR_FLAG', 'power')
lib_text += '\t)\n'

# ---------------------------------------------------------------- existing instances
sym_blocks = {}
for m in re.finditer(r'\n\t\(symbol\n\t\t\(lib_id "([^"]+)"\)', src):
    start = m.start() + 1
    b = block(src, start)
    ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1)
    sym_blocks[ref] = b


def old_info(ref):
    b = sym_blocks[ref]
    d = {}
    d['uuid'] = re.search(r'\(dnp no\)(?:\n\t\t\(fields_autoplaced yes\))?\n\t\t\(uuid "([^"]+)"', b).group(1)
    d['pins'] = dict(re.findall(r'\(pin "([^"]+)"\n\t\t\t\(uuid "([^"]+)"\)', b))
    d['value'] = re.search(r'\(property "Value" "([^"]*)"', b).group(1)
    return d


# existing hierarchical labels pool
hl_pool = []
for m in re.finditer(r'\n\t\(hierarchical_label "([^"]+)"', src):
    b = block(src, m.start() + 1)
    hl_pool.append((m.group(1), re.search(r'\(uuid "([^"]+)"\)', b).group(1)))


def hl_uuid(name):
    for i, (n, u) in enumerate(hl_pool):
        if n == name:
            hl_pool.pop(i)
            return u
    return newid()


# ---------------------------------------------------------------- geometry
PINS = {
    'Device:R': {'1': (0, 3.81), '2': (0, -3.81)},
    'Device:C': {'1': (0, 3.81), '2': (0, -3.81)},
    'Device:C_Polarized': {'1': (0, 3.81), '2': (0, -3.81)},
    'Device:FerriteBead': {'1': (0, 3.81), '2': (0, -3.81)},
    'power:GND': {'1': (0, 0)},
    'power:PWR_FLAG': {'1': (0, 0)},
    'Connector_Audio:AudioJack4': {'S': (5.08, 2.54), 'R2': (5.08, 0), 'R1': (5.08, -2.54), 'T': (5.08, -5.08)},
    'Connector_Generic:Conn_01x03': {'1': (-5.08, 2.54), '2': (-5.08, 0), '3': (-5.08, -2.54)},
}
# U1 pins (lib coords) parsed from the embedded symbol
u1 = {}
ub = lib_existing('TLV320AIC3204IRHBR:TLV320AIC3204IRHBR')
for m in re.finditer(r'\(pin \w+ \w+\s+\(at ([-\d.]+) ([-\d.]+) \d+\)(.*?)\(number "([^"]+)"', ub, re.S):
    u1[m.group(4)] = (float(m.group(1)), float(m.group(2)))
PINS['TLV'] = u1
U1_AT = (182.88, 87.63)


def U1P(n):
    px, py = u1[str(n)]
    return pt((U1_AT[0] + px, U1_AT[1] - py))


def rotp(px, py, rot, mirror):
    if mirror:
        px = -px
    th = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[rot]
    c, s = th
    rx = px * c - py * s
    ry = px * s + py * c
    return rx, ry


wires = []       # (p1, p2)
pinpts = []      # points where a symbol pin sits
labels_out = []  # emitted text for labels / hier labels / no_connect
symbols_out = []
nc_out = []
stroke = '\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n'


def W(*pts):
    for a, b in zip(pts, pts[1:]):
        wires.append((pt(a), pt(b)))


class Sym:
    def __init__(self, lib, ref, value, x, y, rot=0, mirror=False, footprint='',
                 uuid_=None, pins=None, datasheet='~', descr='', libkey=None):
        self.lib, self.ref, self.value = lib, ref, value
        self.x, self.y, self.rot, self.mirror = x, y, rot, mirror
        self.footprint, self.datasheet, self.descr = footprint, datasheet, descr
        self.uuid = uuid_ or newid()
        names = list(PINS[libkey or lib].keys())
        self.pinuuids = pins or {n: newid() for n in names}
        self.libkey = libkey or lib
        self.fields = {}
        for n in names:
            pinpts.append(self.pin(n))

    def pin(self, n):
        px, py = PINS[self.libkey][n]
        rx, ry = rotp(px, py, self.rot, self.mirror)
        return pt((self.x + rx, self.y - ry))

    def prop(self, name, val, at, hide=False, justify=None):
        x, y, a = at
        s = '\t\t(property "%s" "%s"\n\t\t\t(at %s %s %s)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n' % (
            name, val, f(x), f(y), f(a))
        if justify:
            s += '\t\t\t\t(justify %s)\n' % justify
        if hide:
            s += '\t\t\t\t(hide yes)\n'
        s += '\t\t\t)\n\t\t)\n'
        return s

    def text(self):
        s = '\t(symbol\n\t\t(lib_id "%s")\n\t\t(at %s %s %s)\n' % (self.lib, f(self.x), f(self.y), f(self.rot))
        if self.mirror:
            s += '\t\t(mirror y)\n'
        s += '\t\t(unit 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(dnp no)\n'
        s += '\t\t(uuid "%s")\n' % self.uuid
        fr = self.fields['ref']
        fv = self.fields['val']
        s += self.prop('Reference', self.ref, fr[:3], hide=fr[4] if len(fr) > 4 else False, justify=fr[3])
        s += self.prop('Value', self.value, fv[:3], hide=fv[4] if len(fv) > 4 else False, justify=fv[3])
        s += self.prop('Footprint', self.footprint, (self.x, self.y, 0), hide=True)
        s += self.prop('Datasheet', self.datasheet, (self.x, self.y, 0), hide=True)
        s += self.prop('Description', self.descr, (self.x, self.y, 0), hide=True)
        for n, u in self.pinuuids.items():
            s += '\t\t(pin "%s"\n\t\t\t(uuid "%s")\n\t\t)\n' % (n, u)
        s += '\t\t(instances\n\t\t\t(project "sound_sensor"\n\t\t\t\t(path "%s"\n\t\t\t\t\t(reference "%s")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n' % (PATH, self.ref)
        return s


FP_R = 'Resistor_SMD:R_0603_1608Metric'
FP_C = 'Capacitor_SMD:C_0603_1608Metric'
FP_FB = 'Inductor_SMD:L_0603_1608Metric'
FP_CP = 'Capacitor_SMD:CP_Elec_6.3x5.4'
FP_J = 'Connector_Audio:Jack_3.5mm_PJ320D_Horizontal'
FP_P = 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical'


def passive(kind, ref, value, x, y, rot=0, side='R', pos='above', keep=True):
    """kind 'R'/'C'. rot 0 vertical: side R/L puts texts right/left. rot 90 horizontal: pos above/below."""
    lib = 'Device:' + {'R': 'R', 'C': 'C', 'CP': 'C_Polarized'}[kind]
    fp = {'R': FP_R, 'C': FP_C, 'CP': FP_CP}[kind]
    descr = {'R': 'Resistor', 'C': 'Unpolarized capacitor', 'CP': 'Polarized capacitor'}[kind]
    kw = {}
    if keep and ref in sym_blocks:
        o = old_info(ref)
        kw = dict(uuid_=o['uuid'], pins=o['pins'])
        if value is None:
            value = o['value']
    s = Sym(lib, ref, value, x, y, rot, footprint=fp, descr=descr, **kw)
    if rot in (0, 180):
        if side == 'R':
            s.fields['ref'] = (x + 3.175, y - 1.27, 0, 'left')
            s.fields['val'] = (x + 3.175, y + 1.27, 0, 'left')
        else:
            s.fields['ref'] = (x - 3.175, y - 1.27, 0, 'right')
            s.fields['val'] = (x - 3.175, y + 1.27, 0, 'right')
    else:
        if pos == 'above':
            s.fields['ref'] = (x, y - 5.588, 90, None)
            s.fields['val'] = (x, y - 3.048, 90, None)
        else:
            s.fields['ref'] = (x, y + 3.048, 90, None)
            s.fields['val'] = (x, y + 5.588, 90, None)
    symbols_out.append(s)
    return s


_pwr = [16]


def gnd(x, y, rot=0, ref=None):
    if ref is None:
        ref = '#PWR0%d' % _pwr[0]
        _pwr[0] += 1
    kw = {}
    if ref in sym_blocks:
        o = old_info(ref)
        kw = dict(uuid_=o['uuid'], pins=o['pins'])
    s = Sym('power:GND', ref, 'GND', x, y, rot, datasheet='',
            descr='Power symbol creates a global label with name \\"GND\\" , ground', **kw)
    if rot == 0:
        s.fields['ref'] = (x, y + 6.35, 0, None, True)
        s.fields['val'] = (x, y + 3.81, 0, None)
    elif rot == 180:
        s.fields['ref'] = (x, y - 6.35, 0, None, True)
        s.fields['val'] = (x, y - 3.81, 0, None)
    elif rot == 90:
        s.fields['ref'] = (x + 6.35, y, 0, None, True)
        s.fields['val'] = (x + 3.81, y, 90, 'right')
    else:
        s.fields['ref'] = (x - 6.35, y, 0, None, True)
        s.fields['val'] = (x - 3.81, y, 90, 'right')
    symbols_out.append(s)
    return s


def label(name, x, y, ang=0):
    j = {0: 'left bottom', 90: 'left bottom', 180: 'right bottom', 270: 'right bottom'}[ang]
    labels_out.append('\t(label "%s"\n\t\t(at %s %s %s)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n\t\t(uuid "%s")\n\t)\n' % (
        name, f(x), f(y), ang, j, newid()))


def hlabel(name, x, y, ang=0, shape='input'):
    j = {0: 'left', 90: 'left', 180: 'right', 270: 'right'}[ang]
    labels_out.append('\t(hierarchical_label "%s"\n\t\t(shape %s)\n\t\t(at %s %s %s)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s)\n\t\t)\n\t\t(uuid "%s")\n\t)\n' % (
        name, shape, f(x), f(y), ang, j, hl_uuid(name)))


def noconn(p):
    nc_out.append('\t(no_connect\n\t\t(at %s %s)\n\t\t(uuid "%s")\n\t)\n' % (f(p[0]), f(p[1]), newid()))


# ================================================================ BUILD
# ---- power decoupling block --------------------------------------------------
RAIL = 40.64
CY = 46.99
cap_cols = [('C5', 82.55), ('C4', 93.98), ('C3', 105.41), ('C27', 116.84),
            ('C1', 128.27), ('C26', 139.7), ('C2', 151.13)]
newvals = {'C26': '100nF', 'C27': '100nF'}
for ref, x in cap_cols:
    passive('C', ref, newvals.get(ref), x, CY, 0, 'R')
    W((x, CY - 3.81), (x, RAIL))
rail_x = [c[1] for c in cap_cols]
rail_x.insert(rail_x.index(151.13), 144.78)
W(*[(x, RAIL) for x in rail_x])
gnd(144.78, 38.1, 180, '#PWR01')
W((144.78, 38.1), (144.78, RAIL))

# AVDD (U1.24): C2 + C26
W((151.13, CY + 3.81), (151.13, 52.07))
W((139.7, CY + 3.81), (139.7, 52.07), (157.48, 52.07))
# DVDD (U1.29): C1 + C27
W((128.27, CY + 3.81), (128.27, 54.61))
W((116.84, CY + 3.81), (116.84, 54.61), (157.48, 54.61))
# 3v3_analog rail (U1.26) with C3/C4/C5, loop to LDO_SELECT (U1.30)
for x in (105.41, 93.98, 82.55):
    W((x, CY + 3.81), (x, 57.15))
W((76.2, 57.15), (157.48, 57.15))
hlabel('3v3_analog', 76.2, 57.15, 180)
W((142.24, 57.15), (142.24, 67.31), (157.48, 67.31))
# FB1 between 3v3_analog and IOVDD
fb = Sym('Device:FerriteBead', 'FB1', '600R@100MHz', 146.05, 59.69, 90, footprint=FP_FB, descr='Ferrite bead')
fb.fields['ref'] = (146.05, 62.23, 90, None)
fb.fields['val'] = (150.0, 64.77, 90, None)
symbols_out.append(fb)
W((149.86, 59.69), (157.48, 59.69))
label('IOVDD', 152.4, 59.69, 0)

# ---- control: RESET / SPI_SELECT / SCL / SDA ---------------------------------
# RESET pull-up R12
W((157.48, 69.85), (127.0, 69.85))
hlabel('u1_reset', 127.0, 69.85, 180)
passive('R', 'R12', '10k', 132.08, 66.04, 0, 'L')
label('IOVDD', 132.08, 62.23, 180)
# SPI_SELECT -> R9 -> GND (I2C mode)
W((157.48, 74.93), (149.86, 74.93))
r9 = passive('R', 'R9', '10k', 146.05, 74.93, 90, pos='above')
r9.fields['ref'] = (146.05, 70.866, 90, None)
r9.fields['val'] = (146.05, 72.39, 90, None)
gnd(142.24, 74.93, 270)
# SCL pull-up R10
W((157.48, 77.47), (104.14, 77.47))
hlabel('u1_scl{slash}ss', 104.14, 77.47, 180)
passive('R', 'R10', '4.7k', 109.22, 73.66, 0, 'L')
label('IOVDD', 109.22, 69.85, 180)
# SDA pull-up R11
W((157.48, 80.01), (81.28, 80.01))
hlabel('u1_sda{slash}mosi', 81.28, 80.01, 180)
passive('R', 'R11', '4.7k', 86.36, 76.2, 0, 'L')
label('IOVDD', 86.36, 72.39, 180)
# IOVDD bulk/bypass C6
passive('C', 'C6', None, 60.96, 66.04, 0, 'R')
label('IOVDD', 60.96, 62.23, 180)
gnd(60.96, 69.85, 0, '#PWR02')
flg = Sym('power:PWR_FLAG', '#FLG01', 'PWR_FLAG', 60.96, 62.23, 0, datasheet='~',
          descr='Special symbol for telling ERC where power comes from')
flg.fields['ref'] = (60.96, 62.23 + 2.54, 0, None, True)
flg.fields['val'] = (60.96, 62.23 - 3.81, 0, None)
symbols_out.append(flg)

# ---- unused U1 pins -> no_connect ------------------------------------------------
for pin_no in (8, 11, 15, 16, 20, 21, 22, 23, 32):
    noconn(U1P(pin_no))


def jack(ref, value, x, y, uuid_ref=None, mirror=False, ref_at=None, val_at=None):
    kw = {}
    if uuid_ref and uuid_ref in sym_blocks:
        kw = dict(uuid_=old_info(uuid_ref)['uuid'])
    s = Sym('Connector_Audio:AudioJack4', ref, value, x, y, 0, mirror, footprint=FP_J,
            descr='Audio Jack, 4 Poles (TRRS)', **kw)
    s.fields['ref'] = ref_at or (x, y - 12.7, 0, None)
    s.fields['val'] = val_at or (x, y - 10.16, 0, None)
    symbols_out.append(s)
    return s


def pad(ref, value, x, y, mirror=False, ref_at=None, val_at=None):
    s = Sym('Connector_Generic:Conn_01x03', ref, value, x, y, 0, mirror, footprint=FP_P,
            descr='Generic connector, single row, 01x03, script generated (kicad-library-utils/schlib/autogen/connector/)')
    s.fields['ref'] = ref_at or (x, y - 5.08, 0, None)
    s.fields['val'] = val_at or (x, y + 5.08, 0, None)
    symbols_out.append(s)
    return s


# ---- MIC_IN block -------------------------------------------------------------
# J3: T -> MIC_IN, R -> no_connect (never tied to T), S -> GND
j3 = jack('J3', 'MIC_IN', 38.1, 101.6, 'J3')
# S and R2 share a GND stub, R1 is no_connect, T -> MIC_IN
ps, pr2 = j3.pin('S'), j3.pin('R2')
W(ps, (ps[0] + 2.54, ps[1]), (pr2[0] + 2.54, pr2[1]), pr2)
gnd(ps[0] + 2.54, ps[1], 180)
noconn(j3.pin('R1'))
W(j3.pin('T'), (95.25, 106.68))
label('MIC_IN', 66.04, 106.68, 0)
# J6 backup pads: 1 -> MIC_IN, 2 -> MICBIAS_FILT, 3 -> GND
j6 = pad('J6', 'MIC_IN_PAD', 66.04, 91.44, val_at=(69.85, 96.52, 0, 'left'))
for n, nm in (('1', 'MIC_IN'), ('2', 'MICBIAS_FILT')):
    p = j6.pin(n)
    W(p, (p[0] - 2.54, p[1]))
    label(nm, p[0] - 2.54, p[1], 180)
gnd(*j6.pin('3'), 0)
# R4: MICBIAS_FILT -> MIC_IN
passive('R', 'R4', None, 91.44, 99.06, 0, 'L')
label('MICBIAS_FILT', 91.44, 95.25, 180)
W((91.44, 102.87), (91.44, 106.68))
# C24 (2.2uF) -> U1.13 IN1_L
passive('C', 'C24', None, 99.06, 106.68, 90, pos='above')
W((102.87, 106.68), (110.49, 106.68), (110.49, 95.25), U1P(13))
# C23 (2.2uF): U1.14 IN1_R -> GND  (pin1 faces U1 -> rot 270)
passive('C', 'C23', None, 148.59, 102.87, 270, pos='above')
W((152.4, 102.87), U1P(14))
gnd(144.78, 102.87, 270, '#PWR014')

# ---- U1 right side -----------------------------------------------------------
# MICBIAS (U1.19) -> R1 -> MICBIAS_FILT (C25 to GND)
p = U1P(19)
r1 = passive('R', 'R1', None, 212.09, 53.34, 180, 'L')
W(p, (212.09, p[1]), (212.09, 57.15))
W((212.09, 49.53), (212.09, 46.99))
label('MICBIAS_FILT', 212.09, 46.99, 90)
W((212.09, 49.53), (217.17, 49.53))
passive('C', 'C25', None, 220.98, 49.53, 90, pos='above')
gnd(224.79, 49.53, 90, '#PWR015')
# REF + C13
W(U1P(18), (218.44, 69.85))
passive('C', 'C13', None, 222.25, 69.85, 90, pos='above')
gnd(226.06, 69.85, 90, '#PWR04')
# exposed pad + grounds bus
W(U1P(33), (210.82, 115.57), (210.82, 128.27))
W(U1P(17), (210.82, 120.65))
W(U1P(28), (210.82, 123.19))
W(U1P(7), (210.82, 125.73))
gnd(210.82, 128.27, 0, '#PWR05')

# I2S / clocks with 27R series damping (fan-out upward, resistors in one column)
i2s = [(5, 'R17', 'u1_dout', 233.68, 33.02), (4, 'R16', 'u1_din', 236.22, 40.64),
       (1, 'R13', 'u1_mclk', 238.76, 48.26), (2, 'R14', 'u1_bclk', 241.3, 55.88),
       (3, 'R15', 'u1_wclk', 243.84, 63.5)]
for pin_no, ref, name, xk, yt in i2s:
    p = U1P(pin_no)
    W(p, (xk, p[1]), (xk, yt), (251.46, yt))
    r = passive('R', ref, '27R', 255.27, yt, 90)
    r.fields['ref'] = (255.27, yt - 2.54, 90, None)
    r.fields['val'] = (255.27, yt + 2.54, 90, None)
    W((259.08, yt), (261.62, yt))
    hlabel(name, 261.62, yt, 0)


# ---- SPEAKER_OUT (HPL/HPR) -----------------------------------------------------
def spk_row(pin_no, xv, yr, c_ref, rb_ref, lname):
    p = U1P(pin_no)
    W(p, (xv, p[1]), (xv, yr), (220.98, yr))
    passive('CP', c_ref, '220uF', 224.79, yr, 90, pos='above')   # pin1 (+) faces the HP driver
    P = (236.22, yr)
    W((228.6, yr), (241.3, yr))
    passive('R', rb_ref, '10k', P[0], yr - 3.81, 0, 'R')
    gnd(P[0], yr - 7.62, 180)
    label(lname, 241.3, yr, 0)


spk_row(25, 217.17, 137.16, 'C11', 'R5', 'SPEAKER_L')
spk_row(27, 214.63, 167.64, 'C12', 'R7', 'SPEAKER_R')

J5X = 274.32
j5 = jack('J5', 'SPEAKER_OUT', J5X, 142.24, 'J5', mirror=True,
          ref_at=(J5X + 11.43, 139.7, 0, 'right'), val_at=(J5X + 11.43, 142.24, 0, 'right'))  # mirrored: justify flips
# S and R2 share a GND stub
ps, pr2 = j5.pin('S'), j5.pin('R2')
W(ps, (ps[0] - 2.54, ps[1]), (pr2[0] - 2.54, pr2[1]), pr2)
gnd(ps[0] - 2.54, ps[1], 180)
for n, nm in (('R1', 'SPEAKER_R'), ('T', 'SPEAKER_L')):
    p = j5.pin(n)
    W(p, (p[0] - 2.54, p[1]))
    label(nm, p[0] - 2.54, p[1], 180)
j8 = pad('J8', 'SPEAKER_OUT_PAD', J5X, 157.48,
         ref_at=(J5X + 2.54, 154.94, 0, 'left'), val_at=(J5X + 2.54, 157.48, 0, 'left'))
for n, nm in (('1', 'SPEAKER_L'), ('2', 'SPEAKER_R')):
    p = j8.pin(n)
    W(p, (p[0] - 2.54, p[1]))
    label(nm, p[0] - 2.54, p[1], 180)
gnd(*j8.pin('3'), 0)

# ---- junctions ---------------------------------------------------------------
def on_seg(p, a, b):
    if a[0] == b[0] == p[0]:
        return min(a[1], b[1]) < p[1] < max(a[1], b[1])
    if a[1] == b[1] == p[1]:
        return min(a[0], b[0]) < p[0] < max(a[0], b[0])
    return False


cands = set()
for a, b in wires:
    cands.add(a)
    cands.add(b)
cands.update(pinpts)
junctions = []
for p in sorted(cands):
    deg = 0
    for a, b in wires:
        if p == a or p == b:
            deg += 1
        elif on_seg(p, a, b):
            deg += 2
    deg += pinpts.count(p)
    if deg >= 3:
        junctions.append(p)

# ---- split wires at every point (endpoint/pin/junction) lying on their interior --------
split_pts = set(cands) | set(junctions)
new_wires = []
for a, b in wires:
    pts_on = [p for p in split_pts if on_seg(p, a, b)]
    if a[0] == b[0]:
        pts_on.sort(key=lambda p: p[1], reverse=a[1] > b[1])
    else:
        pts_on.sort(key=lambda p: p[0], reverse=a[0] > b[0])
    chain = [a] + pts_on + [b]
    for u, v in zip(chain, chain[1:]):
        new_wires.append((u, v))
seen = set()
wires = []
for u, v in new_wires:
    k = frozenset((u, v))
    if k not in seen:
        seen.add(k)
        wires.append((u, v))

# ---------------------------------------------------------------- assemble
head = src[:src.index('\t(lib_symbols')]
head = head.replace('(paper "A4")', '(paper "A3")')
out = head + lib_text
for p in junctions:
    out += '\t(junction\n\t\t(at %s %s)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "%s")\n\t)\n' % (f(p[0]), f(p[1]), newid())
out += ''.join(nc_out)
for a, b in wires:
    out += '\t(wire\n\t\t(pts\n\t\t\t(xy %s %s) (xy %s %s)\n\t\t)\n%s\t\t(uuid "%s")\n\t)\n' % (f(a[0]), f(a[1]), f(b[0]), f(b[1]), stroke, newid())
out += ''.join(labels_out)
out += ''.join(s.text() for s in symbols_out)
# U1 verbatim
out += '\t' + sym_blocks['U1'] + '\n'
out += ')\n'
open(DST, 'w', encoding='utf8', newline='\n').write(out)
print('symbols', len(symbols_out) + 1, 'wires', len(wires), 'junctions', len(junctions), 'unused old hier labels', hl_pool)
