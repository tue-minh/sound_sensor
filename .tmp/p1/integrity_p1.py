import re
import collections
import sys
sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
from sx import block

for f in ('mcu.kicad_sch', 'sound_sensor.kicad_sch'):
    t = open('D:/Project_Kicad/sound_sensor/sound_sensor/' + f, encoding='utf8', newline='').read()
    # paren balance ignoring strings
    s = re.sub(r'"(?:\\.|[^"\\])*"', '""', t)
    print(f, 'parens', s.count('(') - s.count(')'), 'CRLF', t.count('\r\n'), 'bare LF', t.count('\n') - t.count('\r\n'))
    u = re.findall(r'\(uuid "([0-9a-f-]{36})"\)', t)
    d = [k for k, c in collections.Counter(u).items() if c > 1]
    print('  uuids', len(u), 'dups', d)
    block(t, 0)
