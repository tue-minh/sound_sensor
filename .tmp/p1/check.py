import re
import sys
from collections import Counter

t = open(sys.argv[1], encoding='utf8').read()
u = re.findall(r'\(uuid "([^"]+)"\)', t)
dup = [k for k, v in Counter(u).items() if v > 1]
print('uuids', len(u), 'duplicates', dup)
print('uuid v4 format ok:', all(re.fullmatch(r'[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}', x) for x in u if x != '502e972e-b7e7-429f-b32b-1507964607e8') or 'some non-v4 (pre-existing)')
bad = [x for x in set(u) if not re.fullmatch(r'[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}', x)]
print('non-v4 uuids:', bad)
# placed symbols (outside lib_symbols)
body = t[t.index('\n\t(junction'):]
syms = re.findall(r'(?:^|\n)\t\(symbol\n\t\t\(lib_id "([^"]+)"\)(.*?)\n\t\)(?=\n)', body, re.S)
rows = []
for lib, b in syms:
    ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1)
    val = re.search(r'\(property "Value" "([^"]*)"', b).group(1)
    fp = re.search(r'\(property "Footprint" "([^"]*)"', b).group(1)
    inst = re.search(r'\(path "([^"]+)"\s+\(reference "([^"]+)"\)\s+\(unit 1\)', b)
    rows.append((ref, lib, val, fp, inst.group(1) if inst else None, inst.group(2) if inst else None))
refs = [r[0] for r in rows]
print('placed symbols', len(rows), 'dup refs', [k for k, v in Counter(refs).items() if v > 1])
for r in sorted(rows, key=lambda r: (re.sub(r'\d+', '', r[0]), int(re.sub(r'\D', '', r[0]) or 0))):
    ok = 'OK ' if r[5] == r[0] and r[4] == '/92a3d6fa-5518-4ec1-881a-e49db38cf71d/9f968dbb-035b-4515-9c38-77d77b53f72f' else 'BAD'
    print(ok, r[0], r[1], r[2], '|', r[3])
print('paren balance', t.count('(') - t.count(')'))
