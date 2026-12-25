import uuid

ROOT = 'D:/Project_Kicad/sound_sensor/sound_sensor/'
NL = '\r\n'


def u():
    return str(uuid.uuid4())


def fmt(v):
    return ('%.3f' % v).rstrip('0').rstrip('.')


def lines(s):
    return s.replace('\n', NL)


LEFT = 38.1
RIGHT = 73.66
labels = [
    ('u1_mclk', RIGHT, 53.34, 0, 'left'),
    ('u1_bclk', LEFT, 96.52, 180, 'right'),
    ('u1_wclk', LEFT, 93.98, 180, 'right'),
    ('u1_din', LEFT, 101.6, 180, 'right'),
    ('u1_dout', LEFT, 99.06, 180, 'right'),
    ('u1_scl{slash}ss', LEFT, 81.28, 180, 'right'),
    ('u1_sda{slash}mosi', LEFT, 83.82, 180, 'right'),
    ('u1_reset', LEFT, 68.58, 180, 'right'),
]
ncs = []
for rel in (17.78, 15.24, 12.7, 7.62, 0, -2.54, -5.08, -12.7, -15.24, -17.78):
    ncs.append((LEFT, round(73.66 - rel, 3)))
for rel in (35.56, 33.02, 30.48, 27.94, 25.4, 22.86, 17.78, 15.24, 12.7, 10.16, -2.54):
    ncs.append((RIGHT, round(73.66 - rel, 3)))

mcu = open(ROOT + 'mcu.kicad_sch', encoding='utf8', newline='').read()
assert mcu.count('"u1_mclk"') == 0
out = ''
for name, x, y, ang, just in labels:
    out += lines('''\t(hierarchical_label "%s"
\t\t(shape bidirectional)
\t\t(at %s %s %d)
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1.27 1.27)
\t\t\t)
\t\t\t(justify %s)
\t\t)
\t\t(uuid "%s")
\t)
''' % (name, fmt(x), fmt(y), ang, just, u()))
for x, y in ncs:
    out += lines('''\t(no_connect
\t\t(at %s %s)
\t\t(uuid "%s")
\t)
''' % (fmt(x), fmt(y), u()))
anchor = 'c544494f-64b0-496c-a9d1-1fd70e8e8bba'
i = mcu.index('(uuid "%s")' % anchor)
j = mcu.index(NL + '\t)' + NL, i) + len(NL + '\t)' + NL)
mcu = mcu[:j] + out + mcu[j:]
open(ROOT + 'mcu.kicad_sch', 'w', encoding='utf8', newline='').write(mcu)

root = open(ROOT + 'sound_sensor.kicad_sch', encoding='utf8', newline='').read()
# name, codec pin y, mcu pin y, trunk x  (nested C-shapes -> no crossings)
codec = [
    ('u1_bclk', 22.225, 73.66, 177.8),
    ('u1_din', 24.13, 71.12, 175.26),
    ('u1_dout', 26.035, 68.58, 172.72),
    ('u1_mclk', 27.94, 66.04, 170.18),
    ('u1_reset', 29.845, 63.5, 167.64),
    ('u1_scl{slash}ss', 31.75, 60.96, 165.1),
    ('u1_sda{slash}mosi', 33.655, 58.42, 162.56),
    ('u1_wclk', 35.56, 55.88, 160.02),
]


def wire(a, b):
    return lines('''\t(wire
\t\t(pts
\t\t\t(xy %s %s) (xy %s %s)
\t\t)
\t\t(stroke
\t\t\t(width 0)
\t\t\t(type default)
\t\t)
\t\t(uuid "%s")
\t)
''' % (fmt(a[0]), fmt(a[1]), fmt(b[0]), fmt(b[1]), u()))


pins = ''
wires = ''
for name, yc, ym, tx in sorted(codec, key=lambda c: c[2]):
    pins += lines('''\t\t(pin "%s" bidirectional
\t\t\t(at 141.605 %s 0)
\t\t\t(uuid "%s")
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(justify right)
\t\t\t)
\t\t)
''' % (name, fmt(ym), u()))
    wires += wire((135.89, yc), (tx, yc)) + wire((tx, yc), (tx, ym)) + wire((tx, ym), (141.605, ym))

k = root.index('(uuid "62ec7a1d-d890-4620-8b41-d6ae36eb1827")')
k = root.index(NL + '\t\t)' + NL, k) + len(NL + '\t\t)' + NL)
root = root[:k] + pins + root[k:]
old = '\t\t(size 40.005 25.4)'
assert root.count(old) == 1
root = root.replace(old, '\t\t(size 40.005 31.115)')
old = '(at 101.6 71.0696 0)'
assert root.count(old) == 1
root = root.replace(old, '(at 101.6 76.7846 0)')
m = root.index('\t(image' + NL)
root = root[:m] + wires + root[m:]
open(ROOT + 'sound_sensor.kicad_sch', 'w', encoding='utf8', newline='').write(root)
print('ok', len(ncs), 'nc')
