import sys
from collections import Counter
sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import parse

t = parse(open(sys.argv[1], encoding='utf8').read())
comps = [x for x in t if isinstance(x, list) and x[0] == 'components'][0]
refs = []
rows = {}
for c in comps[1:]:
    d = {x[0]: x[1] for x in c if isinstance(x, list) and len(x) > 1}
    ref = d['ref'].strip('"')
    refs.append(ref)
    rows[ref] = (d.get('value', '').strip('"'), d.get('footprint', '').strip('"'))
print('duplicate refs:', [k for k, v in Counter(refs).items() if v > 1])
for r in ['J3', 'J4', 'J5', 'J6', 'J7', 'J8', 'C9', 'C10', 'C11', 'C12', 'C23', 'C24', 'C25', 'R1', 'R4', 'R5', 'R6', 'R7', 'R8', 'R9', 'R12', 'FB1', 'Y1', 'C17', 'R2', 'R3']:
    print(r, rows.get(r, 'ABSENT'))
nets = [x for x in t if isinstance(x, list) and x[0] == 'nets'][0]
for n in nets[1:]:
    name = [x for x in n if isinstance(x, list) and x[0] == 'name'][0][1].strip('"')
    if name == 'GND':
        nodes = sorted(x[1][1].strip('"') + '.' + x[2][1].strip('"') for x in n if isinstance(x, list) and x[0] == 'node')
        print('GND codec pins:', [q for q in nodes if q.split('.')[0] in ('J3', 'J5', 'J6', 'J8', 'R5', 'R7', 'R9', 'C11', 'C12', 'C23', 'C25')])
