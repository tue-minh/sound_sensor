import re
from collections import defaultdict

NET_PATH = r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_16_verify.net"
with open(NET_PATH, "r", encoding="utf-8") as f:
    text = f.read()

# Components
comps = {}
for m in re.finditer(r'\(comp \(ref "([^"]+)"\)\s*\(value "([^"]+)"\)\s*\(footprint "([^"]*)"\)', text):
    ref, val, fp = m.groups()
    comps.setdefault(ref, []).append((val, fp))

dup_refs = {r: v for r, v in comps.items() if len(v) > 1}
missing_fp = [r for r, v in comps.items() if not v[0][1]]

# Nets
ui_refs = {
    "J20", "J21", "J22", "J23", "J24", "J25",
    "SW20", "SW21",
    "R30", "R31", "R32", "R33", "R34", "R35", "R36", "R37", "R38", "R39", "R40", "R41", "R42",
    "C40", "C41", "C42", "C43", "C44", "C45", "C46", "C47", "C48", "C49", "C50", "C51", "C52",
}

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

# Expected map
expected = {
    # J20 OLED 30P (no MP pin)
    **{("J20", str(p)): "/ui_board/UI_GND" for p in [1, 8, 10, 11, 12, 16, 17, 20, 21, 22, 23, 24, 25, 29, 30]},
    ("J20", "2"): "/ui_board/OLED_C2N", ("C40", "2"): "/ui_board/OLED_C2N",
    ("J20", "3"): "/ui_board/OLED_C2P", ("C40", "1"): "/ui_board/OLED_C2P",
    ("J20", "4"): "/ui_board/OLED_C1P", ("C41", "1"): "/ui_board/OLED_C1P",
    ("J20", "5"): "/ui_board/OLED_C1N", ("C41", "2"): "/ui_board/OLED_C1N",
    ("J20", "6"): "/ui_board/UI_3V3", ("C42", "1"): "/ui_board/UI_3V3", ("C42", "2"): "/ui_board/UI_GND",
    ("J20", "9"): "/ui_board/UI_3V3", ("C43", "1"): "/ui_board/UI_3V3", ("C43", "2"): "/ui_board/UI_GND",
    ("J20", "13"): "/ui_board/OLED_CS",
    ("J20", "14"): "/ui_board/OLED_RST",
    ("J20", "15"): "/ui_board/OLED_DC",
    ("J20", "18"): "/ui_board/OLED_SCK",
    ("J20", "19"): "/ui_board/OLED_MOSI",
    ("J20", "26"): "/ui_board/OLED_IREF", ("R30", "1"): "/ui_board/OLED_IREF", ("R30", "2"): "/ui_board/UI_GND",
    ("J20", "27"): "/ui_board/OLED_VCOMH", ("C44", "1"): "/ui_board/OLED_VCOMH", ("C44", "2"): "/ui_board/UI_GND",
    ("J20", "28"): "/ui_board/OLED_VCC", ("C45", "1"): "/ui_board/OLED_VCC", ("C45", "2"): "/ui_board/UI_GND",
    ("C52", "1"): "/ui_board/UI_3V3", ("C52", "2"): "/ui_board/UI_GND",
    # J21..J25
    ("J21", "1"): "/ui_board/OLED_MOSI", ("J21", "2"): "/ui_board/OLED_RST", ("J21", "3"): "/ui_board/UI_3V3", ("J21", "4"): "/ui_board/UI_GND", ("J21", "MP"): "/ui_board/UI_GND",
    ("J22", "1"): "/ui_board/OLED_DC", ("J22", "2"): "/ui_board/OLED_CS", ("J22", "3"): "/ui_board/OLED_SCK", ("J22", "4"): "/ui_board/UI_GND", ("J22", "MP"): "/ui_board/UI_GND",
    ("J23", "1"): "/ui_board/UI_GND", ("J23", "2"): "/ui_board/UI_3V3", ("J23", "3"): "/ui_board/ENC1_A", ("J23", "4"): "/ui_board/ENC1_B", ("J23", "MP"): "/ui_board/UI_GND",
    ("J24", "1"): "/ui_board/ENC2_A", ("J24", "2"): "/ui_board/ENC2_B", ("J24", "3"): "/ui_board/UI_3V3", ("J24", "4"): "/ui_board/UI_GND", ("J24", "MP"): "/ui_board/UI_GND",
    ("J25", "1"): "/ui_board/UI_GND", ("J25", "2"): "/ui_board/UI_3V3", ("J25", "3"): "/ui_board/ENC1_SW", ("J25", "4"): "/ui_board/ENC2_SW", ("J25", "MP"): "/ui_board/UI_GND",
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

mismatches = []
for k, exp in sorted(expected.items()):
    got = pin_to_net.get(k)
    if got != exp:
        mismatches.append((k, exp, got))

print(f"TOTAL_COMPS={len(comps)}")
print(f"DUP_REFS={len(dup_refs)} {list(dup_refs.keys())}")
print(f"MISSING_FP={len(missing_fp)} {missing_fp}")
print(f"MISSING_UI_REFS={missing_ui}")
print(f"MIXED_BOARD1_BOARD2_NETS={len(mixed_nets)} {mixed_nets}")
print(f"J20_PIN7_NET={pin_to_net.get(('J20', '7'))}")
print(f"PIN_MISMATCHES={len(mismatches)} (checked {len(expected)} pins)")
for mm in mismatches:
    print("  MISMATCH:", mm)
print(f"UI_BOARD_NET_COUNT={len(ui_nets)}")
print("UI_VALUES_AND_FP:")
for r in sorted(ui_refs):
    val, fp = comps[r][0]
    print(f"  {r:4} = {val:22} | {fp}")
