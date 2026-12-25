import sys
import collections
sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import parse

t = open('D:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/net_p1.net', encoding='utf8').read()
tree = parse(t)


def find(n, k):
    return [x for x in n if isinstance(x, list) and x and x[0] == k]


comps = find(find(tree, 'components')[0], 'comp')
refs = [find(c, 'ref')[0][1].strip('"') for c in comps]
dup = [r for r, c in collections.Counter(refs).items() if c > 1]
print('components', len(refs), 'duplicate refs', dup)
nets = find(find(tree, 'nets')[0], 'net')
pinmap = {}
byref = {}
for n in nets:
    name = find(n, 'name')[0][1].strip('"')
    nodes = [(find(x, 'ref')[0][1].strip('"'), find(x, 'pin')[0][1].strip('"')) for x in find(n, 'node')]
    pinmap[name] = nodes
    for r, p in nodes:
        byref[(r, p)] = name

U1 = {'1': 'mclk', '2': 'bclk', '3': 'wclk', '4': 'din', '5': 'dout', '9': 'scl', '10': 'sda', '31': 'reset'}
U2 = {'16': 'mclk', '26': 'bclk', '25': 'wclk', '28': 'din', '27': 'dout', '42': 'scl', '43': 'sda', '19': 'reset'}
ok = True
for sig in ['mclk', 'bclk', 'wclk', 'din', 'dout', 'scl', 'sda', 'reset']:
    u2p = [p for p, s in U2.items() if s == sig][0]
    u1p = [p for p, s in U1.items() if s == sig][0]
    n2 = byref.get(('U2', u2p))
    n1 = byref.get(('U1', u1p))
    print('%-6s U2.%-2s net=%s' % (sig, u2p, n2))
    print('       members:', pinmap[n2])
    print('       U1.%-2s net=%s' % (u1p, n1))
    print('       members:', pinmap[n1])
# shorts: each U2 net must hold only that U2 pin among U2 signal pins, same for U1
nets_used = {}
for p, s in U2.items():
    nets_used.setdefault(byref[('U2', p)], []).append('U2.' + p)
for p, s in U1.items():
    nets_used.setdefault(byref[('U1', p)], []).append('U1.' + p)
print('net -> signal pins:')
for k, v in nets_used.items():
    print('  ', k, v)
print('distinct nets for 16 pins:', len(nets_used))
