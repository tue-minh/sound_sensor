import re

OLD_NET = r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_18_verify.net"
NEW_NET = r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_20_verify.net"

UI_REFS = {
    "J20", "J21", "U20", "SW20", "SW21",
    "R30", "R31", "R32", "R33", "R34", "R35", "R36", "R37", "R38", "R39", "R40", "R41", "R42",
    "R43", "R44", "R45", "R46",
    "C40", "C41", "C42", "C43", "C44", "C45", "C46", "C47", "C48", "C49", "C50", "C51", "C52",
    "C53", "C54",
    "TP20", "TP21", "TP22", "TP23", "TP24", "TP25",
}


def parse_netlist(path):
    txt = open(path, "r", encoding="utf-8").read()
    comps = {}
    for m in re.finditer(r'\(comp \(ref "([^"]+)"\)\s*\(value "([^"]+)"\)\s*\(footprint "([^"]*)"\)', txt):
        ref, val, fp = m.groups()
        comps.setdefault(ref, []).append((val, fp))
    net_sets = {}
    mixed = []
    for m in re.finditer(r'\(net \(code "[^"]+"\) \(name "([^"]+)"\)[^\n]*\n(.*?)\)\s*(?=\(net |\)\s*\))', txt, re.S):
        name, body = m.groups()
        nodes = frozenset(re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', body))
        net_sets[name] = nodes
        if any(r in UI_REFS for r, _ in nodes) and any(r not in UI_REFS for r, _ in nodes):
            mixed.append((name, sorted(nodes)))
    return comps, net_sets, mixed


old_comps, old_nets, _ = parse_netlist(OLD_NET)
new_comps, new_nets, new_mixed = parse_netlist(NEW_NET)

dup_refs = {r: v for r, v in new_comps.items() if len(v) > 1}
missing_fp = [r for r, v in new_comps.items() if not v[0][1]]
comp_diffs = [(r, old_comps.get(r), new_comps.get(r)) for r in sorted(set(old_comps) | set(new_comps)) if old_comps.get(r) != new_comps.get(r)]

only_old = set(old_nets.values()) - set(new_nets.values())
only_new = set(new_nets.values()) - set(old_nets.values())

must_exist = [
    "/ui_board/OLED_C1P", "/ui_board/OLED_C1N", "/ui_board/OLED_C2P", "/ui_board/OLED_C2N",
    "/ui_board/OLED_IREF", "/ui_board/OLED_VCOMH", "/ui_board/OLED_VCC", "/ui_board/OLED_RST",
    "/ui_board/UI_SDA", "/ui_board/UI_SCL", "/ui_board/UI_3V3", "/ui_board/UI_GND",
]
missing_names = [n for n in must_exist if n not in new_nets]

print(f"OLD_COMPS={len(old_comps)} NEW_COMPS={len(new_comps)}")
print(f"OLD_NETS={len(old_nets)} NEW_NETS={len(new_nets)}")
print(f"DUP_REFS={len(dup_refs)} MISSING_FP={len(missing_fp)} COMP_VAL_FP_DIFFS={len(comp_diffs)}")
print(f"MIXED_BOARD1_BOARD2_NETS={len(new_mixed)}")
print(f"PIN_SET_EQUIVALENT={len(only_old) == 0 and len(only_new) == 0}")
print(f"MISSING_RESTORED_NAMES={missing_names}")
print(f"RESTORED_NAMES_OK={len(missing_names) == 0}")
