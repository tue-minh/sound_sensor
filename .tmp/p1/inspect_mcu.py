import sys
sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import parse, block

f = sys.argv[1] if len(sys.argv) > 1 else 'mcu.kicad_sch'
t = open('D:/Project_Kicad/sound_sensor/sound_sensor/' + f, encoding='utf8', newline='').read()
tree = parse(t)


def find(n, k):
    return [x for x in n if isinstance(x, list) and x and x[0] == k]


print('paper', find(tree, 'paper'))
for s in find(tree, 'symbol'):
    props = {p[1]: p[2] for p in find(s, 'property')}
    print('SYM', find(s, 'lib_id')[0][1], props.get('Reference'), props.get('Value'), repr(props.get('Footprint')), find(s, 'at')[0][1:])
for k in ('label', 'global_label', 'hierarchical_label', 'junction', 'no_connect'):
    for s in find(tree, k):
        print(k.upper(), s[1] if k.endswith('label') else '', find(s, 'at')[0][1:], find(s, 'shape')[0][1] if find(s, 'shape') else '')
ws = find(tree, 'wire')
print('wires', len(ws))
for w in ws:
    p = find(w, 'pts')[0]
    print('W', [x[1:] for x in p[1:]])
print('sheet_instances', find(tree, 'sheet_instances'))
