import re
import collections
import json

B = 'D:/Project_Kicad/sound_sensor/sound_sensor/'
alluu = []
for f in ('mcu.kicad_sch', 'sound_sensor.kicad_sch', 'power.kicad_sch', 'codec.kicad_sch'):
    t = open(B + f, encoding='utf8', newline='').read()
    s = re.sub(r'"(?:\\.|[^"\\])*"', '""', t)
    u = re.findall(r'\(uuid "([0-9a-f-]{36})"\)', t)
    alluu += u
    d = [k for k, c in collections.Counter(u).items() if c > 1]
    print('%-24s parens=%d CRLF=%d bareLF=%d uuids=%d dup=%s extends=%d' % (
        f, s.count('(') - s.count(')'), t.count('\r\n'), t.count('\n') - t.count('\r\n'), len(u), d,
        t.count('(extends')))
    v4 = all(re.fullmatch(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', x) for x in u)
print('cross-file duplicate uuids', [k for k, c in collections.Counter(alluu).items() if c > 1])
d = json.load(open('D:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/erc_09_all.json'))
c = collections.Counter()
for s in d['sheets']:
    for v in s['violations']:
        c[v['type']] += 1
for k in ('power_pin_not_driven', 'hier_label_mismatch', 'label_dangling', 'pin_not_connected', 'wire_dangling',
          'multiple_net_names', 'global_label_dangling', 'pin_not_driven', 'pin_to_pin'):
    print(k, c.get(k, 0))
print('error-severity count', sum(1 for s in d['sheets'] for v in s['violations'] if v['severity'] == 'error'))
