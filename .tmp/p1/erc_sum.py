import json
import sys
from collections import Counter

d = json.load(open(sys.argv[1], encoding='utf8'))
for sh in d['sheets']:
    c = Counter((v['severity'], v['type']) for v in sh['violations'])
    print(sh['path'], dict(c))
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 80
n = 0
for sh in d['sheets']:
    for v in sh['violations']:
        n += 1
        if n > limit:
            break
        print(v['severity'], v['type'], '|', v['description'], '|',
              [(i['description'], i['pos']['x'], i['pos']['y']) for i in v['items']][:3])
