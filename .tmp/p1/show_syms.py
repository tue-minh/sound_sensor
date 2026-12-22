import sys
sys.path.insert(0, 'D:/Project_Kicad/sound_sensor/.tmp/p1')
import sx

for f, n in [('Connector_Audio', 'AudioJack3'), ('Connector_Generic', 'Conn_01x03'), ('Device', 'FerriteBead')]:
    t = open('D:/Kicad/share/kicad/symbols/%s.kicad_sym' % f, encoding='utf8').read()
    i = t.index('\t(symbol "%s"' % n)
    b = sx.block(t, i + 1)
    print('=====', n, len(b.splitlines()), 'lines')
    lines = b.splitlines()
    print('\n'.join(lines[:60]))
    print('...')
    print('\n'.join(lines[-6:]))
