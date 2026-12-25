import re

B = 'D:/Kicad/share/kicad/footprints/'
for p in ('Package_TO_SOT_SMD.pretty/SOT-23', 'Resistor_SMD.pretty/R_0603_1608Metric',
          'Capacitor_SMD.pretty/C_0603_1608Metric'):
    s = open(B + p + '.kicad_mod', encoding='utf8').read()
    print(p, sorted(set(re.findall(r'\(pad "(\d+)"', s)), key=int))
