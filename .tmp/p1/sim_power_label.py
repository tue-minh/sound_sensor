import os
import shutil
import subprocess
import json

SRC = 'D:/Project_Kicad/sound_sensor/sound_sensor/'
DST = 'D:/Project_Kicad/sound_sensor/.tmp/p1/tmp09/'
os.makedirs(DST, exist_ok=True)
for f in ('sound_sensor.kicad_sch', 'mcu.kicad_sch', 'codec.kicad_sch', 'power.kicad_sch', 'sound_sensor.kicad_pro',
          'sym-lib-table', 'fp-lib-table'):
    shutil.copy(SRC + f, DST + f)
t = open(DST + 'power.kicad_sch', encoding='utf8', newline='').read()
add = ('\t(hierarchical_label "3v3_swd"\r\n\t\t(shape input)\r\n\t\t(at 20.32 20.32 180)\r\n\t\t(effects\r\n'
       '\t\t\t(font\r\n\t\t\t\t(size 1.27 1.27)\r\n\t\t\t)\r\n\t\t\t(justify right)\r\n\t\t)\r\n'
       '\t\t(uuid "11111111-2222-4333-8444-555555555555")\r\n\t)\r\n')
assert t.endswith('\r\n)\r\n')
t = t[:-3] + add + ')\r\n'
open(DST + 'power.kicad_sch', 'w', encoding='utf8', newline='').write(t)
subprocess.run(['D:/Kicad/bin/kicad-cli.exe', 'sch', 'erc', '--severity-all', '--format', 'json', '--output',
                DST + 'erc.json', DST + 'sound_sensor.kicad_sch'])
d = json.load(open(DST + 'erc.json'))
for s in d['sheets']:
    for v in s['violations']:
        if v['type'] in ('label_dangling', 'hier_label_mismatch'):
            print(s['path'], v['type'], [i['description'] for i in v['items']])
print('done')
