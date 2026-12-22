import json
import sys
from collections import Counter

d = json.load(open(sys.argv[1], encoding='utf8'))
for sh in d['sheets']:
    c = Counter((v['severity'], v['type']) for v in sh['violations'])
    print(sh['path'], dict(c))
for sh in d['sheets']:
    if sh['path'] == '/codec/':
        for v in sh['violations']:
            if v['type'] != 'hier_label_mismatch':
                print(v['severity'], v['type'], [(j['description'][:60], round(j['pos']['x'] * 100, 2), round(j['pos']['y'] * 100, 2)) for j in v['items']])
            else:
                print('  mismatch:', v['items'][0]['description'])
