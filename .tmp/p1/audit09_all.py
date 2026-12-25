import sys
import collections
sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import parse

path = sys.argv[1] if len(sys.argv) > 1 else 'D:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/net_09_all.net'
tree = parse(open(path, encoding='utf8').read())


def find(n, k):
    return [x for x in n if isinstance(x, list) and x and x[0] == k]


comps = find(find(tree, 'components')[0], 'comp')
refs = [find(c, 'ref')[0][1].strip('"') for c in comps]
print('components', len(refs), 'dup refs', [r for r, c in collections.Counter(refs).items() if c > 1])
info = {}
for c in comps:
    r = find(c, 'ref')[0][1].strip('"')
    info[r] = (find(c, 'value')[0][1].strip('"'), (find(c, 'footprint') or [[0, '']])[0][1].strip('"'))
nets = {}
byref = {}
for n in find(find(tree, 'nets')[0], 'net'):
    name = find(n, 'name')[0][1].strip('"')
    nodes = [(find(x, 'ref')[0][1].strip('"'), find(x, 'pin')[0][1].strip('"')) for x in find(n, 'node')]
    nets[name] = nodes
    for r, p in nodes:
        byref[(r, p)] = name


def show(ref, pins):
    print('%s (%s, %s)' % (ref, *info.get(ref, ('?', '?'))))
    for p in pins:
        n = byref.get((ref, str(p)))
        oth = [x for x in nets.get(n, []) if x != (ref, str(p))]
        s = ', '.join('%s.%s' % x for x in oth)
        if len(s) > 150:
            s = s[:150] + '... (%d pins)' % len(oth)
        print('   pin %s -> %s | %s' % (p, n, s))


for r in sys.argv[2:] if len(sys.argv) > 2 else ['Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6', 'R26', 'R27', 'R28', 'R29', 'C30',
                                                  'U3', 'C24', 'C10', 'U4', 'C7', 'C8']:
    npins = {'Q': 3, 'R': 2, 'C': 2, 'U': 3}[r[0]]
    show(r, range(1, npins + 1))
for k, v in nets.items():
    if any(s in k for s in ('3v3_ldo', '3v3_swd', '3v3_sys', '3v3_analog', 'AVDD', 'DVDD', '5v')):
        print('NET', k, len(v), v if len(v) < 14 else v[:14])
