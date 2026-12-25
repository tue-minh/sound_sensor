import sys
import collections
sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import parse

path = sys.argv[1] if len(sys.argv) > 1 else 'D:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/net_09_p1.net'
tree = parse(open(path, encoding='utf8').read())


def find(n, k):
    return [x for x in n if isinstance(x, list) and x and x[0] == k]


comps = find(find(tree, 'components')[0], 'comp')
refs = [find(c, 'ref')[0][1].strip('"') for c in comps]
print('components', len(refs), 'dup refs', [r for r, c in collections.Counter(refs).items() if c > 1])
for c in comps:
    r = find(c, 'ref')[0][1].strip('"')
    if r in ('J2', 'J5', 'J6', 'J7'):
        fp = find(c, 'footprint')
        val = find(c, 'value')[0][1]
        print(r, val, fp[0][1] if fp else None)
byref = {}
nets = {}
for n in find(find(tree, 'nets')[0], 'net'):
    name = find(n, 'name')[0][1].strip('"')
    nodes = [(find(x, 'ref')[0][1].strip('"'), find(x, 'pin')[0][1].strip('"')) for x in find(n, 'node')]
    nets[name] = nodes
    for r, p in nodes:
        byref[(r, p)] = name
for ref, npins in (('J2', 2), ('J5', 4), ('J6', 12), ('J7', 12)):
    print('==', ref)
    for p in range(1, npins + 1):
        n = byref.get((ref, str(p)))
        others = [x for x in nets.get(n, []) if x != (ref, str(p))]
        print('  %s.%d -> %s | %s' % (ref, p, n, others))
print('== U2 pins')
for p in (2, 3, 4, 10, 11, 12, 13, 14, 15, 17, 18, 29, 30, 31, 38, 39, 40, 41, 45, 46, 21, 34, 37, 44, 16, 26, 25, 28, 27, 42, 43, 19):
    n = byref.get(('U2', str(p)))
    print('  U2.%d -> %s | %s' % (p, n, [x for x in nets.get(n, []) if x != ('U2', str(p))]))
for k in nets:
    if '3v3_swd' in k:
        print('NET', k, nets[k])
