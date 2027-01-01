import re
from collections import defaultdict

NET_PATH = r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_17_verify.net"
with open(NET_PATH, "r", encoding="utf-8") as f:
    text = f.read()

comps = {}
for m in re.finditer(r'\(comp \(ref "([^"]+)"\)\s*\(value "([^"]+)"\)\s*\(footprint "([^"]*)"\)', text):
    ref, val, fp = m.groups()
    comps.setdefault(ref, []).append((val, fp))

dup_refs = {r: v for r, v in comps.items() if len(v) > 1}
missing_fp = [r for r, v in comps.items() if not v[0][1]]

ui_refs = {
    "J20", "J21", "U20",
    "SW20", "SW21",
    "R30", "R31", "R32", "R33", "R34", "R35", "R36", "R37", "R38", "R39", "R40", "R41", "R42",
    "R43", "R44", "R45", "R46",
    "C40", "C41", "C42", "C43", "C44", "C45", "C46", "C47", "C48", "C49", "C50", "C51", "C52",
    "C53", "C54",
}
removed_refs = [r for r in ("J22", "J23", "J24", "J25") if r in comps]
missing_ui = sorted(ui_refs - set(comps.keys()))

pin_to_net = {}
mixed_nets = []
ui_nets = defaultdict(list)

for m in re.finditer(r'\(net \(code "[^"]+"\) \(name "([^"]+)"\)[^\n]*\n(.*?)\)\s*(?=\(net |\)\s*\))', text, re.S):
    nname, body = m.groups()
    nodes = re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', body)
    has_ui = any(r in ui_refs for r, _ in nodes)
    has_b1 = any(r not in ui_refs for r, _ in nodes)
    if has_ui and has_b1:
        mixed_nets.append((nname, nodes))
    for r, p in nodes:
        if r in ui_refs:
            pin_to_net[(r, p)] = nname
            ui_nets[nname].append(f"{r}.{p}")

expected = {
    # J21 (single JST-SH 4P to Board 1 J11)
    ("J21", "1"): "/ui_board/UI_SDA",
    ("J21", "2"): "/ui_board/UI_SCL",
    ("J21", "3"): "/ui_board/UI_3V3",
    ("J21", "4"): "/ui_board/UI_GND",
    ("J21", "MP"): "/ui_board/UI_GND",
    # U20 (MCP23008-xSO, addr 0x20)
    ("U20", "1"): "/ui_board/UI_SCL",
    ("U20", "2"): "/ui_board/UI_SDA",
    ("U20", "3"): "/ui_board/UI_GND",
    ("U20", "4"): "/ui_board/UI_GND",
    ("U20", "5"): "/ui_board/UI_GND",
    ("U20", "6"): "/ui_board/MCP_RST",
    ("U20", "9"): "/ui_board/UI_GND",
    ("U20", "10"): "/ui_board/ENC1_A",
    ("U20", "11"): "/ui_board/ENC1_B",
    ("U20", "12"): "/ui_board/ENC1_SW",
    ("U20", "13"): "/ui_board/ENC2_A",
    ("U20", "14"): "/ui_board/ENC2_B",
    ("U20", "15"): "/ui_board/ENC2_SW",
    ("U20", "16"): "/ui_board/OLED_RST",
    ("U20", "18"): "/ui_board/UI_3V3",
    # J20 (OLED 30P I2C mode addr 0x3C)
    **{("J20", str(p)): "/ui_board/UI_GND" for p in [1, 8, 10, 12, 13, 15, 16, 17, 21, 22, 23, 24, 25, 29, 30]},
    ("J20", "2"): "/ui_board/OLED_C2N", ("C40", "2"): "/ui_board/OLED_C2N",
    ("J20", "3"): "/ui_board/OLED_C2P", ("C40", "1"): "/ui_board/OLED_C2P",
    ("J20", "4"): "/ui_board/OLED_C1P", ("C41", "1"): "/ui_board/OLED_C1P",
    ("J20", "5"): "/ui_board/OLED_C1N", ("C41", "2"): "/ui_board/OLED_C1N",
    ("J20", "6"): "/ui_board/UI_3V3", ("C42", "1"): "/ui_board/UI_3V3", ("C42", "2"): "/ui_board/UI_GND",
    ("J20", "9"): "/ui_board/UI_3V3", ("C43", "1"): "/ui_board/UI_3V3", ("C43", "2"): "/ui_board/UI_GND",
    ("J20", "11"): "/ui_board/UI_3V3",
    ("J20", "14"): "/ui_board/OLED_RST",
    ("J20", "18"): "/ui_board/UI_SCL",
    ("J20", "19"): "/ui_board/UI_SDA",
    ("J20", "20"): "/ui_board/UI_SDA",
    ("J20", "26"): "/ui_board/OLED_IREF", ("R30", "1"): "/ui_board/OLED_IREF", ("R30", "2"): "/ui_board/UI_GND",
    ("J20", "27"): "/ui_board/OLED_VCOMH", ("C44", "1"): "/ui_board/OLED_VCOMH", ("C44", "2"): "/ui_board/UI_GND",
    ("J20", "28"): "/ui_board/OLED_VCC", ("C45", "1"): "/ui_board/OLED_VCC", ("C45", "2"): "/ui_board/UI_GND",
    # New passives
    ("R43", "1"): "/ui_board/UI_3V3", ("R43", "2"): "/ui_board/UI_SCL",
    ("R44", "1"): "/ui_board/UI_3V3", ("R44", "2"): "/ui_board/UI_SDA",
    ("R45", "1"): "/ui_board/UI_3V3", ("R45", "2"): "/ui_board/OLED_RST",
    ("R46", "1"): "/ui_board/UI_3V3", ("R46", "2"): "/ui_board/MCP_RST",
    ("C52", "1"): "/ui_board/UI_3V3", ("C52", "2"): "/ui_board/UI_GND",
    ("C53", "1"): "/ui_board/UI_3V3", ("C53", "2"): "/ui_board/UI_GND",
    ("C54", "1"): "/ui_board/OLED_RST", ("C54", "2"): "/ui_board/UI_GND",
    # SW20
    ("SW20", "C"): "/ui_board/UI_GND", ("SW20", "S2"): "/ui_board/UI_GND",
    ("SW20", "A"): "/ui_board/SW20_A", ("R31", "1"): "/ui_board/UI_3V3", ("R31", "2"): "/ui_board/SW20_A", ("R32", "1"): "/ui_board/SW20_A", ("R32", "2"): "/ui_board/ENC1_A", ("C46", "1"): "/ui_board/ENC1_A", ("C46", "2"): "/ui_board/UI_GND",
    ("SW20", "B"): "/ui_board/SW20_B", ("R33", "1"): "/ui_board/UI_3V3", ("R33", "2"): "/ui_board/SW20_B", ("R34", "1"): "/ui_board/SW20_B", ("R34", "2"): "/ui_board/ENC1_B", ("C47", "1"): "/ui_board/ENC1_B", ("C47", "2"): "/ui_board/UI_GND",
    ("SW20", "S1"): "/ui_board/SW20_SW", ("R35", "1"): "/ui_board/UI_3V3", ("R35", "2"): "/ui_board/SW20_SW", ("R36", "1"): "/ui_board/SW20_SW", ("R36", "2"): "/ui_board/ENC1_SW", ("C48", "1"): "/ui_board/ENC1_SW", ("C48", "2"): "/ui_board/UI_GND",
    # SW21
    ("SW21", "C"): "/ui_board/UI_GND", ("SW21", "S2"): "/ui_board/UI_GND",
    ("SW21", "A"): "/ui_board/SW21_A", ("R37", "1"): "/ui_board/UI_3V3", ("R37", "2"): "/ui_board/SW21_A", ("R38", "1"): "/ui_board/SW21_A", ("R38", "2"): "/ui_board/ENC2_A", ("C49", "1"): "/ui_board/ENC2_A", ("C49", "2"): "/ui_board/UI_GND",
    ("SW21", "B"): "/ui_board/SW21_B", ("R39", "1"): "/ui_board/UI_3V3", ("R39", "2"): "/ui_board/SW21_B", ("R40", "1"): "/ui_board/SW21_B", ("R40", "2"): "/ui_board/ENC2_B", ("C50", "1"): "/ui_board/ENC2_B", ("C50", "2"): "/ui_board/UI_GND",
    ("SW21", "S1"): "/ui_board/SW21_SW", ("R41", "1"): "/ui_board/UI_3V3", ("R41", "2"): "/ui_board/SW21_SW", ("R42", "1"): "/ui_board/SW21_SW", ("R42", "2"): "/ui_board/ENC2_SW", ("C51", "1"): "/ui_board/ENC2_SW", ("C51", "2"): "/ui_board/UI_GND",
}

mismatches = [(k, exp, pin_to_net.get(k)) for k, exp in sorted(expected.items()) if pin_to_net.get(k) != exp]

print(f"TOTAL_COMPS={len(comps)}")
print(f"DUP_REFS={len(dup_refs)} {list(dup_refs.keys())}")
print(f"MISSING_FP={len(missing_fp)} {missing_fp}")
print(f"REMOVED_STILL_PRESENT={removed_refs}")
print(f"MISSING_UI_REFS={missing_ui}")
print(f"MIXED_BOARD1_BOARD2_NETS={len(mixed_nets)} {mixed_nets}")
print(f"J20_7={pin_to_net.get(('J20', '7'))}")
print(f"U20_7={pin_to_net.get(('U20', '7'))}")
print(f"U20_8={pin_to_net.get(('U20', '8'))}")
print(f"U20_17={pin_to_net.get(('U20', '17'))}")
print(f"PIN_MISMATCHES={len(mismatches)} (checked {len(expected)} pins)")
for mm in mismatches:
    print("  MISMATCH:", mm)
print("NEW_PARTS:")
for r in ("J20", "J21", "U20", "R43", "R44", "R45", "R46", "C53", "C54"):
    print(f"  {r:4} = {comps[r][0][0]:24} | {comps[r][0][1]}")
