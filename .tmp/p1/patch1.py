p = 'D:/Project_Kicad/sound_sensor/.tmp/p1/build_codec.py'
s = open(p, encoding='utf8').read()


def rep(a, b):
    global s
    assert s.count(a) >= 1, a
    s = s.replace(a, b, 1)


a = s.index("# ---- power decoupling block")
b = s.index("# ---- control: RESET")
new = '''# ---- power decoupling block --------------------------------------------------
RAIL = 40.64
CY = 46.99
cap_cols = [('C5', 82.55), ('C4', 93.98), ('C3', 105.41), ('C27', 116.84),
            ('C1', 128.27), ('C26', 139.7), ('C2', 151.13)]
newvals = {'C26': '100nF', 'C27': '100nF'}
for ref, x in cap_cols:
    passive('C', ref, newvals.get(ref), x, CY, 0, 'R')
    W((x, CY - 3.81), (x, RAIL))
rail_x = [c[1] for c in cap_cols]
rail_x.insert(rail_x.index(151.13), 144.78)
W(*[(x, RAIL) for x in rail_x])
gnd(144.78, 38.1, 180, '#PWR01')
W((144.78, 38.1), (144.78, RAIL))

# AVDD (U1.24): C2 + C26
W((151.13, CY + 3.81), (151.13, 52.07))
W((139.7, CY + 3.81), (139.7, 52.07), (157.48, 52.07))
# DVDD (U1.29): C1 + C27
W((128.27, CY + 3.81), (128.27, 54.61))
W((116.84, CY + 3.81), (116.84, 54.61), (157.48, 54.61))
# 3v3_analog rail (U1.26) with C3/C4/C5, loop to LDO_SELECT (U1.30)
for x in (105.41, 93.98, 82.55):
    W((x, CY + 3.81), (x, 57.15))
W((76.2, 57.15), (157.48, 57.15))
hlabel('3v3_analog', 76.2, 57.15, 180)
W((142.24, 57.15), (142.24, 67.31), (157.48, 67.31))
# FB1 between 3v3_analog and IOVDD
fb = Sym('Device:FerriteBead', 'FB1', '600R@100MHz', 146.05, 59.69, 90, footprint=FP_FB, descr='Ferrite bead')
fb.fields['ref'] = (143.51, 62.23, 90, 'left')
fb.fields['val'] = (143.51, 64.77, 90, 'left')
symbols_out.append(fb)
W((149.86, 59.69), (157.48, 59.69))
label('IOVDD', 152.4, 59.69, 0)

'''
s = s[:a] + new + s[b:]
rep("gnd(60.96, 69.85, 0, '#PWR02')", """gnd(60.96, 69.85, 0, '#PWR02')
flg = Sym('power:PWR_FLAG', '#FLG01', 'PWR_FLAG', 60.96, 62.23, 0, datasheet='~',
          descr='Special symbol for telling ERC where power comes from')
flg.fields['ref'] = (60.96, 62.23 + 2.54, 0, None, True)
flg.fields['val'] = (60.96, 62.23 - 3.81, 0, None)
symbols_out.append(flg)""")
rep("'power:GND': {'1': (0, 0)},", "'power:GND': {'1': (0, 0)},\n    'power:PWR_FLAG': {'1': (0, 0)},")
rep("lib_text += lib_existing('power:GND')", "lib_text += lib_existing('power:GND')\nlib_text += lib_from('power.kicad_sym', 'PWR_FLAG', 'power')")
rep("W(U1P(18), (219.075, 69.85))", "W(U1P(18), (218.44, 69.85))")
rep("passive('C', 'C13', None, 222.885, 69.85, 90, pos='above')", "passive('C', 'C13', None, 222.25, 69.85, 90, pos='above')")
rep("gnd(226.695, 69.85, 90, '#PWR04')", "gnd(226.06, 69.85, 90, '#PWR04')")
rep("    hlabel(name, 259.08, yt, 0)", "    W((259.08, yt), (261.62, yt))\n    hlabel(name, 261.62, yt, 0)")
open(p, 'w', encoding='utf8').write(s)
print('patched')
