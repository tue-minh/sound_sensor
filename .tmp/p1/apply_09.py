import re
import sys
import uuid

sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import block

ROOT = 'D:/Project_Kicad/sound_sensor/sound_sensor/'
LIB = 'D:/Kicad/share/kicad/symbols/Connector_Generic.kicad_sym'
NL = '\r\n'
MCU_PATH = '/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712'


def u():
    return str(uuid.uuid4())


def fmt(v):
    return ('%.4f' % v).rstrip('0').rstrip('.')


def crlf(s):
    return s.replace('\r\n', '\n').replace('\n', NL)


mcu = open(ROOT + 'mcu.kicad_sch', encoding='utf8', newline='').read()
assert '"J5"' not in mcu and 'Conn_02x06' not in mcu

# 1. paper
assert mcu.count('(paper "A5")') == 1
mcu = mcu.replace('(paper "A5")', '(paper "A4")')

# 2. embed lib symbols (flattened, standalone in KiCad 9.0.9 lib - verified no extends)
lib = open(LIB, encoding='utf8').read()
libs = {}
libprops = {}
for n in ('Conn_01x04', 'Conn_02x06_Odd_Even'):
    i = lib.index('\n\t(symbol "%s"\n' % n) + 1
    b = block(lib, i)
    assert 'extends' not in b
    b = b.replace('(symbol "%s"' % n, '(symbol "Connector_Generic:%s"' % n, 1)
    # indent one more tab (lib_symbols nesting)
    b = '\n'.join(('\t' + l if l.strip() else l) for l in ('\t' + b).split('\n'))
    libs[n] = crlf(b + '\n')
    full = block(lib, i)
    libprops[n] = {
        'Reference': re.search(r'\(property "Reference" "J"\s+\(at ([-\d.]+) ([-\d.]+) 0\)', full).groups(),
        'Value': re.search(r'\(property "Value" "[^"]+"\s+\(at ([-\d.]+) ([-\d.]+) 0\)', full).groups(),
        'Description': re.search(r'\(property "Description" "([^"]+)"', full).group(1),
    }
anchor = '\t\t(symbol "Device:C"' + NL
k = mcu.index(anchor)
mcu = mcu[:k] + libs['Conn_01x04'] + libs['Conn_02x06_Odd_Even'] + mcu[k:]

# 3. J2 footprint
j = mcu.index('(uuid "f15d63c3-a4e6-41a0-815a-ab74d35ad3b2")')
old = '(property "Footprint" ""'
k = mcu.index(old, j)
mcu = mcu[:k] + '(property "Footprint" "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"' + mcu[k + len(old):]

# 4. remove no_connect blocks
n_nc = len(re.findall(r'\t\(no_connect\r\n\t\t\(at [-\d. ]+\)\r\n\t\t\(uuid "[0-9a-f-]+"\)\r\n\t\)\r\n', mcu))
mcu = re.sub(r'\t\(no_connect\r\n\t\t\(at [-\d. ]+\)\r\n\t\t\(uuid "[0-9a-f-]+"\)\r\n\t\)\r\n', '', mcu)
assert n_nc == 21 and '(no_connect' not in mcu, n_nc

new = ''


def label(name, x, y, ang):
    just = 'right bottom' if ang == 180 else 'left bottom'
    return '''\t(label "%s"
\t\t(at %s %s %d)
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1.27 1.27)
\t\t\t)
\t\t\t(justify %s)
\t\t)
\t\t(uuid "%s")
\t)
''' % (name, fmt(x), fmt(y), ang, just, u())


def hlabel(name, shape, x, y, ang):
    just = 'right' if ang == 180 else 'left'
    return '''\t(hierarchical_label "%s"
\t\t(shape %s)
\t\t(at %s %s %d)
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1.27 1.27)
\t\t\t)
\t\t\t(justify %s)
\t\t)
\t\t(uuid "%s")
\t)
''' % (name, shape, fmt(x), fmt(y), ang, just, u())


def glabel(name, shape, x, y, ang):
    just = 'right' if ang == 180 else 'left'
    return '''\t(global_label "%s"
\t\t(shape %s)
\t\t(at %s %s %d)
\t\t(fields_autoplaced yes)
\t\t(effects
\t\t\t(font
\t\t\t\t(size 1.27 1.27)
\t\t\t)
\t\t\t(justify %s)
\t\t)
\t\t(uuid "%s")
\t\t(property "Intersheetrefs" "${INTERSHEET_REFS}"
\t\t\t(at %s %s %d)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(justify %s)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t)
''' % (name, shape, fmt(x), fmt(y), ang, just, u(), fmt(x), fmt(y), ang, just)


def wire(a, b):
    return '''\t(wire
\t\t(pts
\t\t\t(xy %s %s) (xy %s %s)
\t\t)
\t\t(stroke
\t\t\t(width 0)
\t\t\t(type default)
\t\t)
\t\t(uuid "%s")
\t)
''' % (fmt(a[0]), fmt(a[1]), fmt(b[0]), fmt(b[1]), u())


# BOOT0 fix
new += wire((142.875, 42.545), (144.145, 42.545))
new += '''\t(junction
\t\t(at 142.875 42.545)
\t\t(diameter 0)
\t\t(color 0 0 0 0)
\t\t(uuid "%s")
\t)
''' % u()

# U2 pin labels
LEFTX, RIGHTX = 38.1, 73.66
left = [('PC13', 55.88), ('PC14', 58.42), ('PC15', 60.96), ('PB0', 66.04), ('PB3', 73.66), ('PB4', 76.2),
        ('PB5', 78.74), ('PB8', 86.36), ('PB9', 88.9), ('PB10', 91.44)]
right = [('PA0', 38.1), ('PA1', 40.64), ('PA2', 43.18), ('PA3', 45.72), ('PA4', 48.26), ('PA5', 50.8),
         ('PA7', 55.88), ('PA8', 58.42), ('PA9', 60.96), ('PA10', 63.5), ('PA15', 76.2)]
for nm, y in left:
    new += label(nm, LEFTX, y, 180)
for nm, y in right:
    new += label(nm, RIGHTX, y, 0)

# header pin nets
J5X, J5Y = 228.6, 45.72   # pins x=223.52, y=43.18,45.72,48.26,50.8
J6X, J6Y = 228.6, 88.9
J7X, J7Y = 228.6, 127.0
LX, RX = J5X - 5.08, J5X + 7.62
new += hlabel('3v3_swd', 'bidirectional', LX, J5Y - 2.54, 180)
new += glabel('SWD_IO', 'bidirectional', LX, J5Y, 180)
new += glabel('SWD_CLK', 'bidirectional', LX, J5Y + 2.54, 180)
# GND handled with symbols below

rows = [5.08, 2.54, 0, -2.54, -5.08, -7.62]
j6_odd = ['PC13', 'PC14', 'PC15', 'PA0', 'PA1', 'PA2']
j6_even = ['PA3', 'PA4', 'PA5', 'PA7', 'PB0', 'GND']
j7_odd = ['PB10', 'PA8', 'PA9', 'PA10', 'PA15', '3v3_sys']
j7_even = ['PB3', 'PB4', 'PB5', 'PB8', 'PB9', 'GND']
gnds = [(LX, J5Y + 5.08)]
for cy, odd, even in ((J6Y, j6_odd, j6_even), (J7Y, j7_odd, j7_even)):
    for r, o, e in zip(rows, odd, even):
        y = cy - r
        if o == '3v3_sys':
            new += hlabel(o, 'input', LX, y, 180)
        else:
            new += label(o, LX, y, 180)
        if e == 'GND':
            gnds.append((RX, y))
        else:
            new += label(e, RX, y, 0)

# symbols
syms = ''


def prop(name, val, x, y, hide=False, ang=0):
    return '''\t\t(property "%s" "%s"
\t\t\t(at %s %s %d)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
%s\t\t\t)
\t\t)
''' % (name, val, fmt(x), fmt(y), ang, '\t\t\t\t(hide yes)\n' if hide else '')


def conn(libname, ref, value, fp, x, y, pins):
    lp = libprops[libname]
    s = '''\t(symbol
\t\t(lib_id "Connector_Generic:%s")
\t\t(at %s %s 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(fields_autoplaced yes)
\t\t(uuid "%s")
''' % (libname, fmt(x), fmt(y), u())
    s += prop('Reference', ref, x + float(lp['Reference'][0]), y - float(lp['Reference'][1]))
    s += prop('Value', value, x + float(lp['Value'][0]), y - float(lp['Value'][1]))
    s += prop('Footprint', fp, x, y, True)
    s += prop('Datasheet', '~', x, y, True)
    s += prop('Description', lp['Description'], x, y, True)
    for p in pins:
        s += '\t\t(pin "%s"\n\t\t\t(uuid "%s")\n\t\t)\n' % (p, u())
    s += '''\t\t(instances
\t\t\t(project "sound_sensor"
\t\t\t\t(path "%s"
\t\t\t\t\t(reference "%s")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)
''' % (MCU_PATH, ref)
    return s


FP = 'Connector_PinHeader_2.54mm:'
syms += conn('Conn_01x04', 'J5', 'SWD', FP + 'PinHeader_1x04_P2.54mm_Vertical', J5X, J5Y, ['1', '2', '3', '4'])
syms += conn('Conn_02x06_Odd_Even', 'J6', 'MCU_LEFT', FP + 'PinHeader_2x06_P2.54mm_Vertical', J6X, J6Y,
             [str(i) for i in range(1, 13)])
syms += conn('Conn_02x06_Odd_Even', 'J7', 'MCU_RIGHT', FP + 'PinHeader_2x06_P2.54mm_Vertical', J7X, J7Y,
             [str(i) for i in range(1, 13)])
for n, (gx, gy) in enumerate(gnds):
    ref = '#PWR%03d' % (40 + n)
    syms += '''\t(symbol
\t\t(lib_id "power:GND")
\t\t(at %s %s 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(fields_autoplaced yes)
\t\t(uuid "%s")
''' % (fmt(gx), fmt(gy), u())
    syms += prop('Reference', ref, gx, gy + 6.35, True)
    syms += prop('Value', 'GND', gx, gy + 5.08)
    syms += prop('Footprint', '', gx, gy, True)
    syms += prop('Datasheet', '', gx, gy, True)
    syms += prop('Description', 'Power symbol creates a global label with name \\"GND\\" , ground', gx, gy, True)
    syms += '\t\t(pin "1"\n\t\t\t(uuid "%s")\n\t\t)\n' % u()
    syms += '''\t\t(instances
\t\t\t(project "sound_sensor"
\t\t\t\t(path "%s"
\t\t\t\t\t(reference "%s")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)
''' % (MCU_PATH, ref)

# insert new schematic items where no_connects used to be (after PA12_D+ label), symbols before final ')'
a = mcu.index('(uuid "c544494f-64b0-496c-a9d1-1fd70e8e8bba")')
a = mcu.index(NL + '\t)' + NL, a) + len(NL + '\t)' + NL)
mcu = mcu[:a] + crlf(new) + mcu[a:]
assert mcu.endswith(NL + ')' + NL)
mcu = mcu[:-len(')' + NL)] + crlf(syms) + ')' + NL
open(ROOT + 'mcu.kicad_sch', 'w', encoding='utf8', newline='').write(mcu)

# ---- root sheet ----
root = open(ROOT + 'sound_sensor.kicad_sch', encoding='utf8', newline='').read()
assert '3v3_swd' not in root


def spin(name, x, y, ang):
    just = 'left' if ang == 180 else 'right'
    return crlf('''\t\t(pin "%s" bidirectional
\t\t\t(at %s %s %d)
\t\t\t(uuid "%s")
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(justify %s)
\t\t\t)
\t\t)
''' % (name, fmt(x), fmt(y), ang, u(), just))


def insert_after_pin(root, pin_uuid, text):
    k = root.index('(uuid "%s")' % pin_uuid)
    k = root.index(NL + '\t\t)' + NL, k) + len(NL + '\t\t)' + NL)
    return root[:k] + text + root[k:]


root = insert_after_pin(root, 'fd9e843d-eb68-4d25-8044-05008fec3f1a', spin('3v3_swd', 101.6, 48.26, 180))
root = insert_after_pin(root, '1a35c882-ca01-4cea-83bb-4dd06dd909be', spin('3v3_swd', 81.915, 48.26, 0))
m = root.index('\t(image' + NL)
root = root[:m] + crlf(wire((81.915, 48.26), (101.6, 48.26))) + root[m:]
open(ROOT + 'sound_sensor.kicad_sch', 'w', encoding='utf8', newline='').write(root)
print('done')
