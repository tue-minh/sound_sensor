import re
import subprocess
import json

DST = 'D:/Project_Kicad/sound_sensor/.tmp/p1/tmp09/'
# power copy: add a second pin on the 3v3_swd net by placing a test symbol? use mcu copy instead:
t = open(DST + 'mcu.kicad_sch', encoding='utf8', newline='').read()
i = t.index('(uuid "f15d63c3-a4e6-41a0-815a-ab74d35ad3b2")')
s = t.rindex('\t(symbol\r\n', 0, i)
e = t.index('\r\n\t)\r\n', i) + len('\r\n\t)\r\n')
blk = t[s:e]
blk = blk.replace('(at 130.81 42.545 180)', '(at 228.6 43.18 0)')
blk = re.sub(r'\(uuid "[0-9a-f-]{36}"\)', lambda m: '(uuid "%s")' % __import__('uuid').uuid4(), blk)
blk = blk.replace('(reference "J2")', '(reference "J99")').replace('(property "Reference" "J2"', '(property "Reference" "J99"')
t = t[:-3] + blk + ')\r\n'
open(DST + 'mcu.kicad_sch', 'w', encoding='utf8', newline='').write(t)
subprocess.run(['D:/Kicad/bin/kicad-cli.exe', 'sch', 'erc', '--severity-all', '--format', 'json', '--output',
                DST + 'erc2.json', DST + 'sound_sensor.kicad_sch'])
d = json.load(open(DST + 'erc2.json'))
for s in d['sheets']:
    for v in s['violations']:
        if v['type'] in ('label_dangling', 'hier_label_mismatch'):
            print(s['path'], v['type'], [(i['description'], i['pos']) for i in v['items']])
print('done')
