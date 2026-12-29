"""Plan 11 - patch sound_sensor/mcu.kicad_sch (always from the pre-11 backup)."""
import re
import uuid

ROOT = "c:/Users/nguye/OneDrive/Desktop/sound_sensor/"
SRC = ROOT + ".tmp/p1/mcu_pre_11.kicad_sch"
DST = ROOT + "sound_sensor/mcu.kicad_sch"
SYM_LIB = ("C:/Users/nguye/AppData/Local/Programs/KiCad/9.0/share/kicad/symbols/"
           "Connector_Generic_MountingPin.kicad_sym")
SHEETS = ["sound_sensor", "mcu", "codec", "power"]
PATH = "/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712"
LIBPFX = "Connector_Generic_MountingPin:"
FP = "Connector_JST:JST_SH_SM0{n}B-SRSS-TB_1x0{n}-1MP_P1.00mm_Horizontal"
STUB = 5.08

# ref, value, pins, X, Y
CONNS = [
    ("J9", "LCD_SPI", 7, 228.6, 38.1,
     ["3v3_sys", "GND", "PA5", "PA7", "PA4", "PA3", "PB0"]),
    ("J10", "COMM_UART", 5, 228.6, 88.9,
     ["3v3_sys", "GND", "PA9", "PA10", "PA8"]),
    ("J11", "I2C1_EXT", 4, 266.7, 38.1,
     ["GND", "3v3_sys", "PB9", "PB8"]),
    ("J12", "GPIO_TIM", 5, 266.7, 88.9,
     ["3v3_sys", "GND", "PA15", "PB10", "PC13"]),
]


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        return f.read()


def num(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def uid():
    return str(uuid.uuid4())


def effects(hide=False, justify=None):
    s = "(effects\n\t(font\n\t\t(size 1.27 1.27)\n\t)\n"
    if justify:
        s += "\t(justify %s)\n" % justify
    if hide:
        s += "\t(hide yes)\n"
    return s + ")"


def indent(text, n):
    pad = "\t" * n
    return "\n".join(pad + l if l else l for l in text.split("\n"))


def prop(name, value, x, y, ang=0, hide=False):
    return ('(property "%s" "%s"\n\t(at %s %s %s)\n%s\n)'
            % (name, value, num(x), num(y), ang, indent(effects(hide), 1)))


text = read(SRC)
assert "\r\n" in text
text = text.replace("\r\n", "\n")

# 1. paper
assert text.count('(paper "A5")') == 1
text = text.replace('(paper "A5")', '(paper "A4")')

# 2. J3 / J4 -> not in BOM, not on board, DNP
for u in ["8fef2c61-1b28-491e-9f32-6c1e724effb4", "cb043b32-d478-4e22-8937-e2f31f5d3861"]:
    i = text.index('(uuid "%s")' % u)
    start = text.rindex("\n\t(symbol\n", 0, i)
    end = text.index("\n\t)\n", i)
    blk = text[start:end]
    for a, b in [("(in_bom yes)", "(in_bom no)"), ("(on_board yes)", "(on_board no)"),
                 ("(dnp no)", "(dnp yes)")]:
        assert blk.count(a) == 1, (u, a)
        blk = blk.replace(a, b)
    text = text[:start] + blk + text[end:]

# 3. embed lib symbols
lib = read(SYM_LIB).replace("\r\n", "\n")
embed = ""
pins_of = {}
props_of = {}
for n in (4, 5, 7):
    name = "Conn_01x0%d_MountingPin" % n
    s = lib.index('\n\t(symbol "%s"\n' % name) + 1
    e = lib.index("\n\t)\n", s) + 3
    blk = lib[s:e]
    assert "(extends" not in blk, name
    pins = re.findall(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)'
                      r'.*?\(number "([^"]*)"', blk, re.S)
    pins_of[n] = {p[3]: (float(p[0]), float(p[1]), float(p[2])) for p in pins}
    assert set(pins_of[n]) == {str(i) for i in range(1, n + 1)} | {"MP"}, pins_of[n]
    ref = re.search(r'\(property "Reference" "J"\s*\(at ([-\d.]+) ([-\d.]+)', blk)
    val = re.search(r'\(property "Value" "[^"]*"\s*\(at ([-\d.]+) ([-\d.]+)', blk)
    props_of[n] = (float(ref[1]), float(ref[2]), float(val[1]), float(val[2]))
    blk = blk.replace('(symbol "%s"\n' % name, '(symbol "%s%s"\n' % (LIBPFX, name), 1)
    embed += indent(blk, 1) + "\n"
anchor = '\n\t\t(symbol "Device:C"\n'
assert text.count(anchor) == 1
text = text.replace(anchor, "\n" + embed.rstrip("\n") + anchor, 1)

# 4. next free #PWR number across all sheets
pwr = [int(m) for s in SHEETS
       for m in re.findall(r'"#PWR0*(\d+)"', read(ROOT + "sound_sensor/%s.kicad_sch" % s))]
pwr_next = max(pwr) + 1
print("max #PWR =", max(pwr), "-> first new =", pwr_next)


def gnd(x, y, rot):
    global pwr_next
    r = "#PWR%03d" % pwr_next
    pwr_next += 1
    if rot == 270:
        vx, vy, va = x - 5.08, y, 90
    else:
        vx, vy, va = x, y + 5.08, 0
    return ('(symbol\n\t(lib_id "power:GND")\n\t(at %s %s %d)\n\t(unit 1)\n'
            '\t(exclude_from_sim no)\n\t(in_bom yes)\n\t(on_board yes)\n\t(dnp no)\n'
            '\t(fields_autoplaced yes)\n\t(uuid "%s")\n%s\n%s\n%s\n%s\n%s\n'
            '\t(pin "1"\n\t\t(uuid "%s")\n\t)\n'
            '\t(instances\n\t\t(project "sound_sensor"\n\t\t\t(path "%s"\n'
            '\t\t\t\t(reference "%s")\n\t\t\t\t(unit 1)\n\t\t\t)\n\t\t)\n\t)\n)'
            % (num(x), num(y), rot, uid(),
               indent(prop("Reference", r, vx, vy + 1.27, va, True), 1),
               indent(prop("Value", "GND", vx, vy, va), 1),
               indent(prop("Footprint", "", x, y, 0, True), 1),
               indent(prop("Datasheet", "", x, y, 0, True), 1),
               indent(prop("Description", 'Power symbol creates a global label with name \\"GND\\" , ground',
                           x, y, 0, True), 1),
               uid(), PATH, r))


def wire(x1, y1, x2, y2):
    return ('(wire\n\t(pts\n\t\t(xy %s %s) (xy %s %s)\n\t)\n\t(stroke\n\t\t(width 0)\n'
            '\t\t(type default)\n\t)\n\t(uuid "%s")\n)'
            % (num(x1), num(y1), num(x2), num(y2), uid()))


def net_item(net, x, y):
    if net == "GND":
        return gnd(x, y, 270)
    if net == "3v3_sys":
        return ('(hierarchical_label "3v3_sys"\n\t(shape input)\n\t(at %s %s 180)\n%s\n'
                '\t(uuid "%s")\n)' % (num(x), num(y), indent(effects(False, "right"), 1), uid()))
    return ('(label "%s"\n\t(at %s %s 180)\n%s\n\t(uuid "%s")\n)'
            % (net, num(x), num(y), indent(effects(False, "right bottom"), 1), uid()))


# 5. place the four connectors
new = []
for ref, value, n, X, Y, nets in CONNS:
    lib_id = LIBPFX + "Conn_01x0%d_MountingPin" % n
    rx, ry, vx, vy = props_of[n]
    desc = "Generic connector, single row, 01x0%d, script generated (kicad-library-utils/schlib/autogen/connector/)" % n
    pin_uuids = "".join('\t(pin "%s"\n\t\t(uuid "%s")\n\t)\n' % (p, uid())
                        for p in [str(i) for i in range(1, n + 1)] + ["MP"])
    new.append('(symbol\n\t(lib_id "%s")\n\t(at %s %s 0)\n\t(unit 1)\n\t(exclude_from_sim no)\n'
               '\t(in_bom yes)\n\t(on_board yes)\n\t(dnp no)\n\t(fields_autoplaced yes)\n'
               '\t(uuid "%s")\n%s\n%s\n%s\n%s\n%s\n%s'
               '\t(instances\n\t\t(project "sound_sensor"\n\t\t\t(path "%s"\n'
               '\t\t\t\t(reference "%s")\n\t\t\t\t(unit 1)\n\t\t\t)\n\t\t)\n\t)\n)'
               % (lib_id, num(X), num(Y), uid(),
                  indent(prop("Reference", ref, X + rx, Y - ry), 1),
                  indent(prop("Value", value, X + vx, Y - vy), 1),
                  indent(prop("Footprint", FP.format(n=n), X, Y, 0, True), 1),
                  indent(prop("Datasheet", "~", X, Y, 0, True), 1),
                  indent(prop("Description", desc, X, Y, 0, True), 1),
                  pin_uuids, PATH, ref))
    for i, net in enumerate(nets, start=1):
        px, py, _ = pins_of[n][str(i)]
        x0, y = X + px, Y - py
        x1 = x0 - STUB
        new.append(wire(x0, y, x1, y))
        new.append(net_item(net, x1, y))
    px, py, _ = pins_of[n]["MP"]
    x, y0 = X + px, Y - py
    new.append(wire(x, y0, x, y0 + STUB))
    new.append(gnd(x, y0 + STUB, 0))
    print(ref, "at", X, Y, "pin1 end", X + pins_of[n]["1"][0], Y - pins_of[n]["1"][1],
          "MP end", x, y0)

assert text.endswith("\n)\n") or text.endswith("\n)")
tail = "\n)\n" if text.endswith("\n)\n") else "\n)"
text = text[:-len(tail)] + "\n" + indent("\n".join(new), 1) + tail

with open(DST, "w", encoding="utf-8", newline="") as f:
    f.write(text.replace("\n", "\r\n"))
print("written", DST)
