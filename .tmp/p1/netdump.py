import sys
sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import parse

t = parse(open(sys.argv[1], encoding='utf8').read())
flt = sys.argv[2] if len(sys.argv) > 2 else ''
nets = [x for x in t if isinstance(x, list) and x[0] == 'nets'][0]
for n in nets[1:]:
    name = [x for x in n if isinstance(x, list) and x[0] == 'name'][0][1].strip('"')
    nodes = sorted(x[1][1].strip('"') + '.' + x[2][1].strip('"') for x in n if isinstance(x, list) and x[0] == 'node')
    if flt in name or any(flt and flt in nd for nd in nodes):
        print(name, nodes)
