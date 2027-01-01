import re

OLD_NET = r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_18_verify.net"
NEW_NET = r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_19_verify.net"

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
        has_ui = any(r in UI_REFS for r, _ in nodes)
        has_b1 = any(r not in UI_REFS for r, _ in nodes)
        if has_ui and has_b1:
            mixed.append((name, sorted(nodes)))
    return comps, net_sets, mixed


old_comps, old_nets, old_mixed = parse_netlist(OLD_NET)
new_comps, new_nets, new_mixed = parse_netlist(NEW_NET)

dup_refs = {r: v for r, v in new_comps.items() if len(v) > 1}
missing_fp = [r for r, v in new_comps.items() if not v[0][1]]

comp_diffs = []
for r in sorted(set(old_comps) | set(new_comps)):
    if old_comps.get(r) != new_comps.get(r):
        comp_diffs.append((r, old_comps.get(r), new_comps.get(r)))

old_part = {s for s in old_nets.values()}
new_part = {s for s in new_nets.values()}

only_old = old_part - new_part
only_new = new_part - old_part

# Also report renamed nets (same pin set, different name)
old_by_set = {s: n for n, s in old_nets.items()}
renamed = []
for n, s in sorted(new_nets.items()):
    on = old_by_set.get(s)
    if on and on != n:
        renamed.append((on, n, len(s)))

print(f"OLD_COMPS={len(old_comps)} NEW_COMPS={len(new_comps)}")
print(f"OLD_NETS={len(old_nets)} NEW_NETS={len(new_nets)}")
print(f"DUP_REFS={len(dup_refs)} {list(dup_refs.keys())}")
print(f"MISSING_FP={len(missing_fp)} {missing_fp}")
print(f"COMP_VAL_FP_DIFFS={len(comp_diffs)} {comp_diffs}")
print(f"MIXED_BOARD1_BOARD2_NETS={len(new_mixed)} {new_mixed}")
print(f"PIN_SET_EQUIVALENT={len(only_old) == 0 and len(only_new) == 0}")
if only_old:
    print("ONLY_OLD:", [sorted(x) for x in only_old])
if only_new:
    print("ONLY_NEW:", [sorted(x) for x in only_new])
print(f"AUTO_RENAMED_LOCAL_NETS={len(renamed)}:")
for on, nn, cnt in renamed:
    print(f"  {on} -> {nn} ({cnt} pins)")
