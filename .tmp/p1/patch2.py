p = 'D:/Project_Kicad/sound_sensor/.tmp/p1/build_codec.py'
s = open(p, encoding='utf8').read()


def rep(a, b):
    global s
    assert s.count(a) >= 1, a
    s = s.replace(a, b, 1)


# jack texts higher (J3/J4 default)
rep("    s.fields['ref'] = ref_at or (x, y - 8.89, 0, None)\n    s.fields['val'] = val_at or (x, y - 6.35, 0, None)",
    "    s.fields['ref'] = ref_at or (x, y - 12.7, 0, None)\n    s.fields['val'] = val_at or (x, y - 10.16, 0, None)")
# FB1 texts centred inside the loop
rep("fb.fields['ref'] = (143.51, 62.23, 90, 'left')\nfb.fields['val'] = (143.51, 64.77, 90, 'left')",
    "fb.fields['ref'] = (146.05, 62.23, 90, None)\nfb.fields['val'] = (150.0, 64.77, 90, None)")
# GND rot 270 value justify
rep("s.fields['val'] = (x - 3.81, y, 90, 'left')", "s.fields['val'] = (x - 3.81, y, 90, 'right')")
# I2S resistor texts
rep("    r.fields['ref'] = (255.27, yt - 3.2, 90, None)\n    r.fields['val'] = (255.27, yt + 3.2, 90, None)",
    "    r.fields['ref'] = (255.27, yt - 2.54, 90, None)\n    r.fields['val'] = (255.27, yt + 2.54, 90, None)")
# J7 texts right of body
rep("j7 = pad('J7', 'LINE_IN_PAD', 116.84, 134.62, ref_at=(116.84, 129.54, 0, None), val_at=(116.84, 142.24, 0, None))",
    "j7 = pad('J7', 'LINE_IN_PAD', 116.84, 134.62, ref_at=(120.65, 132.08, 0, 'left'), val_at=(120.65, 134.62, 0, 'left'))")
# J5 / J8
rep("j5 = jack('J5', 'LINE_OUT', 299.72, 142.24, 'J5', mirror=True,\n          ref_at=(299.72, 133.35, 0, None), val_at=(299.72, 135.89, 0, None))",
    "j5 = jack('J5', 'LINE_OUT', 299.72, 142.24, 'J5', mirror=True,\n          ref_at=(307.34, 139.7, 0, 'left'), val_at=(307.34, 142.24, 0, 'left'))")
rep("j8 = pad('J8', 'LINE_OUT_PAD', 299.72, 157.48, mirror=True,\n         ref_at=(299.72, 152.4, 0, None), val_at=(299.72, 165.1, 0, None))",
    "j8 = pad('J8', 'LINE_OUT_PAD', 299.72, 157.48,\n         ref_at=(302.26, 154.94, 0, 'left'), val_at=(302.26, 157.48, 0, 'left'))")
open(p, 'w', encoding='utf8').write(s)
print('ok')
