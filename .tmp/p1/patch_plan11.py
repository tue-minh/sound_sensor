import uuid, os

path = r"d:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch"
with open(path, "r", newline="") as f:
    raw = f.read()

# Normalize CRLF -> LF for processing
assert "\r\n" in raw
content = raw.replace("\r\n", "\n")

def rep(old, new, label):
    global content
    c = content.count(old)
    assert c == 1, f"{label}: expected 1 match, got {c}"
    content = content.replace(old, new, 1)

# 1. J5 lib_id
rep('lib_id "Connector_Generic:Conn_01x04"',
    'lib_id "Connector_Generic_MountingPin:Conn_01x04_MountingPin"',
    "J5 lib_id")

# J5 Footprint
rep('property "Footprint" "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"',
    'property "Footprint" "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"',
    "J5 footprint")

# J5 add pin MP after pin "4"
old_pin4 = '\t\t(pin "4"\n\t\t\t(uuid "74a63c64-2925-40eb-a1f5-38b727e2cf8e")\n\t\t)\n'
mp_uuid = str(uuid.uuid4())
new_pin4 = old_pin4 + '\t\t(pin "MP"\n\t\t\t(uuid "%s")\n\t\t)\n' % mp_uuid
rep(old_pin4, new_pin4, "J5 pin MP")

# J11 Value
old_val = '\t\t(property "Value" "I2C1_EXT"\n'
new_val = '\t\t(property "Value" "I2C2_EXT"\n'
rep(old_val, new_val, "J11 value")

# local labels
rep('(label "PB9"\n\t\t(at 256.54 40.64 180)', '(label "PB3"\n\t\t(at 256.54 40.64 180)', "PB9->PB3")
rep('(label "PB8"\n\t\t(at 256.54 43.18 180)', '(label "PB10"\n\t\t(at 256.54 43.18 180)', "PB8->PB10")
rep('(label "PA15"\n\t\t(at 256.54 88.9 180)', '(label "PA0"\n\t\t(at 256.54 88.9 180)', "PA15->PA0")
rep('(label "PB10"\n\t\t(at 256.54 91.44 180)', '(label "PA1"\n\t\t(at 256.54 91.44 180)', "PB10->PA1")
rep('(label "PC13"\n\t\t(at 256.54 93.98 180)', '(label "PA2"\n\t\t(at 256.54 93.98 180)', "PC13->PA2")

# Append power:GND #PWR102 block before final closing paren
# Build from template with coords 179.07 34.29 0
pwr_uuid = str(uuid.uuid4())
pin_uuid = str(uuid.uuid4())
block = '''\t(symbol
\t\t(lib_id "power:GND")
\t\t(at 179.07 34.29 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(fields_autoplaced yes)
\t\t(uuid "%s")
\t\t(property "Reference" "#PWR102"
\t\t\t(at 179.07 40.64 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t\t(property "Value" "GND"
\t\t\t(at 179.07 39.37 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t)
\t\t)
\t\t(property "Footprint" ""
\t\t\t(at 179.07 34.29 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t\t(property "Datasheet" ""
\t\t\t(at 179.07 34.29 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t\t(property "Description" "Power symbol creates a global label with name \\"GND\\" , ground"
\t\t\t(at 179.07 34.29 0)
\t\t\t(effects
\t\t\t\t(font
\t\t\t\t\t(size 1.27 1.27)
\t\t\t\t)
\t\t\t\t(hide yes)
\t\t\t)
\t\t)
\t\t(pin "1"
\t\t\t(uuid "%s")
\t\t)
\t\t(instances
\t\t\t(project "sound_sensor"
\t\t\t\t(path "/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712"
\t\t\t\t\t(reference "#PWR102")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)
''' % (pwr_uuid, pin_uuid)

# Insert before final closing paren
assert content.rstrip().endswith(")")
# remove trailing newline(s) then add
stripped = content.rstrip("\n")
assert stripped.endswith(")")
content = stripped[:-1] + "\n" + block + ")\n"

# Write back with CRLF
with open(path, "w", newline="") as f:
    f.write(content.replace("\n", "\r\n"))

print("done")
print("mp_uuid", mp_uuid)
print("pwr_uuid", pwr_uuid)
