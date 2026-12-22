import sys
sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import parse, block

path = sys.argv[1]
name = sys.argv[2]
t = open(path, encoding='utf8').read()
i = t.index('(symbol "%s"' % name)
sym = parse(block(t, i))


def walk(n):
    if isinstance(n, list):
        if n and n[0] == 'pin':
            d = {x[0]: x for x in n[3:] if isinstance(x, list)}
            print(n[1], n[2], d['at'][1:], 'len', d['length'][1], d['name'][1], d['number'][1])
        for x in n:
            walk(x)


walk(sym)
