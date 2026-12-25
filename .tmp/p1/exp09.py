import os
import re
import shutil
import subprocess
import json
import sys

SRC = 'D:/Project_Kicad/sound_sensor/sound_sensor/'
DST = 'D:/Project_Kicad/sound_sensor/.tmp/p1/tmp09b/'
os.makedirs(DST, exist_ok=True)
for f in ('sound_sensor.kicad_sch', 'mcu.kicad_sch', 'codec.kicad_sch', 'power.kicad_sch', 'sound_sensor.kicad_pro',
          'sym-lib-table', 'fp-lib-table'):
    shutil.copy(SRC + f, DST + f)
t = open(DST + 'power.kicad_sch', encoding='utf8', newline='').read()
mode = sys.argv[1]
if mode == 'nojunc':
    for p in ('259.08 76.2', '261.62 88.9'):
        t = re.sub(r'\t\(junction\r\n\t\t\(at %s\)\r\n(?:.*\r\n){3}\t\)\r\n' % re.escape(p), '', t)
elif mode == 'noflags':
    pass
open(DST + 'power.kicad_sch', 'w', encoding='utf8', newline='').write(t)
subprocess.run(['D:/Kicad/bin/kicad-cli.exe', 'sch', 'erc', '--severity-all', '--format', 'json', '--output',
                DST + 'erc.json', DST + 'sound_sensor.kicad_sch'], capture_output=True)
d = json.load(open(DST + 'erc.json'))
for s in d['sheets']:
    for v in s['violations']:
        if v['type'] in ('label_dangling', 'pin_not_connected', 'power_pin_not_driven', 'wire_dangling'):
            print(s['path'], v['type'], [i['description'] for i in v['items']])
