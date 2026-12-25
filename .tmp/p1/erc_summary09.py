import json
import collections

import sys
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'D:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/erc_09_p1.json'))
c = collections.Counter()
for s in d['sheets']:
    for v in s['violations']:
        c[(s['path'], v['type'], v['severity'])] += 1
for k, v in sorted(c.items()):
    print(k, v)
for s in d['sheets']:
    for v in s['violations']:
        if v['type'] != 'endpoint_off_grid':
            print(s['path'], v['type'], v['severity'], [i['description'] for i in v['items']])
# off-grid items in new area (x/y in mm; erc json pos is in mm/100?)
for s in d['sheets']:
    for v in s['violations']:
        if v['type'] == 'endpoint_off_grid':
            for i in v['items']:
                p = i['pos']
                if s['path'] == '/mcu/' or p['x'] > 1.9:
                    print('OFFGRID', s['path'], i['description'], p)
