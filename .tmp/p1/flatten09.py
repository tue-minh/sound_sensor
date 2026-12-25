import re
import sys
sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import parse, block

SYM = 'D:/Kicad/share/kicad/symbols/'


def get(libfile, name):
    t = open(SYM + libfile, encoding='utf8').read()
    i = t.index('\n\t(symbol "%s"\n' % name) + 1
    return block(t, i)


def props_of(b):
    """top-level property blocks of a symbol block (text), by name"""
    out = {}
    tree = parse(b)
    # locate each top-level (property "NAME" ... ) text in b at depth 2
    for m in re.finditer(r'\n\t\t\(property "([^"]+)"', b):
        s = m.start() + 1
        out[m.group(1)] = block(b, s)
    return out


def flatten(libfile, child, libprefix):
    cb = get(libfile, child)
    m = re.search(r'\(extends "([^"]+)"\)', cb)
    if not m:
        return cb.replace('(symbol "%s"' % child, '(symbol "%s:%s"' % (libprefix, child), 1)
    parent = m.group(1)
    pb = get(libfile, parent)
    assert 'extends' not in pb
    cp = props_of(cb)
    pp = props_of(pb)
    out = pb
    for k, v in cp.items():
        if k in pp:
            out = out.replace(pp[k], v, 1)
    for k, v in cp.items():
        if k not in pp:
            # insert after the last property currently in the output
            last = list(props_of(out).values())[-1]
            out = out.replace(last, last + '\n\t\t' + v, 1)
    out = out.replace('(symbol "%s"' % parent, '(symbol "%s:%s"' % (libprefix, child), 1)
    out = re.sub(r'\(symbol "%s_(\d+_\d+)"' % re.escape(parent), r'(symbol "%s_\1"' % child, out)
    return out


if __name__ == '__main__':
    for lf, nm, pre in (('Transistor_FET.kicad_sym', 'DMG2301L', 'Transistor_FET'),
                        ('Transistor_BJT.kicad_sym', 'SS8550', 'Transistor_BJT')):
        f = flatten(lf, nm, pre)
        open('D:/Project_Kicad/sound_sensor/.tmp/p1/flat_%s.txt' % nm, 'w', encoding='utf8').write(f)
        print(nm, len(f), 'extends' in f)
        tr = parse(f)

        def walk(x):
            if isinstance(x, list):
                if x and x[0] == 'pin':
                    d = {y[0]: y for y in x[3:] if isinstance(y, list)}
                    print('  pin', d['number'][1], d['name'][1], d['at'][1:], x[1])
                if x and x[0] == 'property' and x[1] in ('"Value"', '"Reference"', '"Footprint"', '"Description"'):
                    print('  prop', x[1], x[2], [y for y in x if isinstance(y, list) and y[0] == 'at'])
                for y in x:
                    walk(y)
        walk(tr)
        print([x[1] for x in tr if isinstance(x, list) and x[0] == 'symbol'])
        # rectangle / body extents
