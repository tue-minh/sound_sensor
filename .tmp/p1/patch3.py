p = 'D:/Project_Kicad/sound_sensor/.tmp/p1/build_codec.py'
s = open(p, encoding='utf8').read()


def rep(a, b):
    global s
    assert s.count(a) >= 1, a
    s = s.replace(a, b, 1)


# --- C_Polarized support -------------------------------------------------------
rep("    'Device:C': {'1': (0, 3.81), '2': (0, -3.81)},",
    "    'Device:C': {'1': (0, 3.81), '2': (0, -3.81)},\n    'Device:C_Polarized': {'1': (0, 3.81), '2': (0, -3.81)},")
rep("lib_text += lib_from('Device.kicad_sym', 'FerriteBead', 'Device')",
    "lib_text += lib_from('Device.kicad_sym', 'C_Polarized', 'Device')\nlib_text += lib_from('Device.kicad_sym', 'FerriteBead', 'Device')")
rep("""    lib = 'Device:' + kind
    fp = FP_R if kind == 'R' else FP_C
    descr = 'Resistor' if kind == 'R' else 'Unpolarized capacitor'""",
    """    lib = 'Device:' + {'R': 'R', 'C': 'C', 'CP': 'C_Polarized'}[kind]
    fp = {'R': FP_R, 'C': FP_C, 'CP': FP_CP}[kind]
    descr = {'R': 'Resistor', 'C': 'Unpolarized capacitor', 'CP': 'Polarized capacitor'}[kind]""")
rep("FP_FB = 'Inductor_SMD:L_0603_1608Metric'", "FP_FB = 'Inductor_SMD:L_0603_1608Metric'\nFP_CP = 'Capacitor_SMD:CP_Elec_6.3x5.4'")

# --- rewrite everything from the U1-left labels to the junction section -------------
a = s.index("# existing direct labels on U1 left pins")
b = s.index("# ---- junctions")
new = '''# ---- unused U1 pins -> no_connect ------------------------------------------------
for pin_no in (8, 11, 15, 16, 20, 21, 22, 23, 32):
    noconn(U1P(pin_no))


def jack(ref, value, x, y, uuid_ref=None, mirror=False, ref_at=None, val_at=None):
    kw = {}
    if uuid_ref and uuid_ref in sym_blocks:
        kw = dict(uuid_=old_info(uuid_ref)['uuid'])
    s = Sym('Connector_Audio:AudioJack3', ref, value, x, y, 0, mirror, footprint=FP_J,
            descr='Audio Jack, 3 Poles (Stereo / TRS)', **kw)
    s.fields['ref'] = ref_at or (x, y - 12.7, 0, None)
    s.fields['val'] = val_at or (x, y - 10.16, 0, None)
    symbols_out.append(s)
    return s


def pad(ref, value, x, y, mirror=False, ref_at=None, val_at=None):
    s = Sym('Connector_Generic:Conn_01x03', ref, value, x, y, 0, mirror, footprint=FP_P,
            descr='Generic connector, single row, 01x03, script generated (kicad-library-utils/schlib/autogen/connector/)')
    s.fields['ref'] = ref_at or (x, y - 5.08, 0, None)
    s.fields['val'] = val_at or (x, y + 5.08, 0, None)
    symbols_out.append(s)
    return s


# ---- MIC_IN block -------------------------------------------------------------
# J3: T -> MIC_IN, R -> no_connect (never tied to T), S -> GND
j3 = jack('J3', 'MIC_IN', 38.1, 101.6, 'J3')
gnd(*j3.pin('S'), 180)
noconn(j3.pin('R'))
W(j3.pin('T'), (48.26, 104.14), (48.26, 106.68), (95.25, 106.68))
label('MIC_IN', 66.04, 106.68, 0)
# J6 backup pads: 1 -> MIC_IN, 2 -> MICBIAS_FILT, 3 -> GND
j6 = pad('J6', 'MIC_IN_PAD', 66.04, 91.44, val_at=(69.85, 96.52, 0, 'left'))
for n, nm in (('1', 'MIC_IN'), ('2', 'MICBIAS_FILT')):
    p = j6.pin(n)
    W(p, (p[0] - 2.54, p[1]))
    label(nm, p[0] - 2.54, p[1], 180)
gnd(*j6.pin('3'), 0)
# R4: MICBIAS_FILT -> MIC_IN
passive('R', 'R4', None, 91.44, 99.06, 0, 'L')
label('MICBIAS_FILT', 91.44, 95.25, 180)
W((91.44, 102.87), (91.44, 106.68))
# C24 (2.2uF) -> U1.13 IN1_L
passive('C', 'C24', None, 99.06, 106.68, 90, pos='above')
W((102.87, 106.68), (110.49, 106.68), (110.49, 95.25), U1P(13))
# C23 (2.2uF): U1.14 IN1_R -> GND  (pin1 faces U1 -> rot 270)
passive('C', 'C23', None, 148.59, 102.87, 270, pos='above')
W((152.4, 102.87), U1P(14))
gnd(144.78, 102.87, 270, '#PWR014')

# ---- U1 right side -----------------------------------------------------------
# MICBIAS (U1.19) -> R1 -> MICBIAS_FILT (C25 to GND)
p = U1P(19)
r1 = passive('R', 'R1', None, 212.09, 53.34, 180, 'L')
W(p, (212.09, p[1]), (212.09, 57.15))
W((212.09, 49.53), (212.09, 46.99))
label('MICBIAS_FILT', 212.09, 46.99, 90)
W((212.09, 49.53), (217.17, 49.53))
passive('C', 'C25', None, 220.98, 49.53, 90, pos='above')
gnd(224.79, 49.53, 90, '#PWR015')
# REF + C13
W(U1P(18), (218.44, 69.85))
passive('C', 'C13', None, 222.25, 69.85, 90, pos='above')
gnd(226.06, 69.85, 90, '#PWR04')
# exposed pad + grounds bus
W(U1P(33), (210.82, 115.57), (210.82, 128.27))
W(U1P(17), (210.82, 120.65))
W(U1P(28), (210.82, 123.19))
W(U1P(7), (210.82, 125.73))
gnd(210.82, 128.27, 0, '#PWR05')

# I2S / clocks with 27R series damping (fan-out upward, resistors in one column)
i2s = [(5, 'R17', 'u1_dout', 233.68, 33.02), (4, 'R16', 'u1_din', 236.22, 40.64),
       (1, 'R13', 'u1_mclk', 238.76, 48.26), (2, 'R14', 'u1_bclk', 241.3, 55.88),
       (3, 'R15', 'u1_wclk', 243.84, 63.5)]
for pin_no, ref, name, xk, yt in i2s:
    p = U1P(pin_no)
    W(p, (xk, p[1]), (xk, yt), (251.46, yt))
    r = passive('R', ref, '27R', 255.27, yt, 90)
    r.fields['ref'] = (255.27, yt - 2.54, 90, None)
    r.fields['val'] = (255.27, yt + 2.54, 90, None)
    W((259.08, yt), (261.62, yt))
    hlabel(name, 261.62, yt, 0)


# ---- SPEAKER_OUT (HPL/HPR) -----------------------------------------------------
def spk_row(pin_no, xv, yr, c_ref, rb_ref, lname):
    p = U1P(pin_no)
    W(p, (xv, p[1]), (xv, yr), (220.98, yr))
    passive('CP', c_ref, '220uF', 224.79, yr, 90, pos='above')   # pin1 (+) faces the HP driver
    P = (236.22, yr)
    W((228.6, yr), (241.3, yr))
    passive('R', rb_ref, '10k', P[0], yr - 3.81, 0, 'R')
    gnd(P[0], yr - 7.62, 180)
    label(lname, 241.3, yr, 0)


spk_row(25, 217.17, 137.16, 'C11', 'R5', 'SPEAKER_L')
spk_row(27, 214.63, 167.64, 'C12', 'R7', 'SPEAKER_R')

J5X = 274.32
j5 = jack('J5', 'SPEAKER_OUT', J5X, 142.24, 'J5', mirror=True,
          ref_at=(J5X + 8.89, 139.7, 0, 'left'), val_at=(J5X + 8.89, 142.24, 0, 'left'))
gnd(*j5.pin('S'), 180)
for n, nm in (('R', 'SPEAKER_R'), ('T', 'SPEAKER_L')):
    p = j5.pin(n)
    W(p, (p[0] - 2.54, p[1]))
    label(nm, p[0] - 2.54, p[1], 180)
j8 = pad('J8', 'SPEAKER_OUT_PAD', J5X, 157.48,
         ref_at=(J5X + 2.54, 154.94, 0, 'left'), val_at=(J5X + 2.54, 157.48, 0, 'left'))
for n, nm in (('1', 'SPEAKER_L'), ('2', 'SPEAKER_R')):
    p = j8.pin(n)
    W(p, (p[0] - 2.54, p[1]))
    label(nm, p[0] - 2.54, p[1], 180)
gnd(*j8.pin('3'), 0)

'''
s = s[:a] + new + s[b:]
open(p, 'w', encoding='utf8').write(s)
print('ok')
