import re

NET_PATH = r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_21_verify.net"
txt = open(NET_PATH, "r", encoding="utf-8").read()

comps = {}
for m in re.finditer(r'\(comp \(ref "([^"]+)"\)\s*\(value "([^"]+)"\)\s*\(footprint "([^"]*)"\)', txt):
    ref, val, fp = m.groups()
    comps.setdefault(ref, []).append((val, fp))

dup_refs = {r: v for r, v in comps.items() if len(v) > 1}
missing_fp = [r for r, v in comps.items() if not v[0][1]]

dnp_refs = ["J8", "C23", "C24", "R23", "R24"]
dnp_still_active = [r for r in dnp_refs if r in comps]

pin_to_net = {}
gnd_nodes = []
five_v_net = None
for m in re.finditer(r'\(net \(code "[^"]+"\) \(name "([^"]+)"\)[^\n]*\n(.*?)\)\s*(?=\(net |\)\s*\))', txt, re.S):
    nname, body = m.groups()
    nodes = re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', body)
    if nname == "GND":
        gnd_nodes = nodes
    for r, p in nodes:
        pin_to_net[(r, p)] = nname
        if r == "U5" and p == "6":
            five_v_net = nname

j14_on_gnd = [(r, p) for r, p in gnd_nodes if r == "J14"]

checks = [
    ("U5.6 == U3.3 == U4.1 (5v rail)", pin_to_net.get(("U5", "6")) == pin_to_net.get(("U3", "3")) == pin_to_net.get(("U4", "1"))),
    ("U5.6 == C32.1 == C33.1", pin_to_net.get(("U5", "6")) == pin_to_net.get(("C32", "1")) == pin_to_net.get(("C33", "1"))),
    ("U5.7 == GND", pin_to_net.get(("U5", "7")) == "GND"),
    ("U5.1 == R52.1 & R52.2 == GND", pin_to_net.get(("U5", "1")) == pin_to_net.get(("R52", "1")) and pin_to_net.get(("R52", "2")) == "GND"),
    ("U5.2 == U5.3 == C31.1 & C31.2 == GND", pin_to_net.get(("U5", "2")) == pin_to_net.get(("U5", "3")) == pin_to_net.get(("C31", "1")) and pin_to_net.get(("C31", "2")) == "GND"),
    ("U2.25 (HPL) == C30.1", pin_to_net.get(("U2", "25")) == pin_to_net.get(("C30", "1"))),
    ("C30.2 == R50.1", pin_to_net.get(("C30", "2")) == pin_to_net.get(("R50", "1"))),
    ("U5.4 (-IN) == R50.2 == R51.1", pin_to_net.get(("U5", "4")) == pin_to_net.get(("R50", "2")) == pin_to_net.get(("R51", "1"))),
    ("U5.5 (VO1) == R51.2 == J14.S == J14.R2", pin_to_net.get(("U5", "5")) == pin_to_net.get(("R51", "2")) == pin_to_net.get(("J14", "S")) == pin_to_net.get(("J14", "R2"))),
    ("U5.8 (VO2) == J14.T", pin_to_net.get(("U5", "8")) == pin_to_net.get(("J14", "T"))),
    ("J14.R1 unconnected", (pin_to_net.get(("J14", "R1")) or "").startswith("unconnected-")),
    ("J14 NOT on GND", len(j14_on_gnd) == 0),
    ("C32.2 == C33.2 == GND", pin_to_net.get(("C32", "2")) == "GND" and pin_to_net.get(("C33", "2")) == "GND"),
]

print(f"TOTAL_ACTIVE_COMPS={len(comps)}")
print(f"DUP_REFS={len(dup_refs)} MISSING_FP={len(missing_fp)}")
print(f"DNP_STILL_ACTIVE={dnp_still_active}")
print(f"5V_NET_NAME={five_v_net}")
print(f"J14_ON_GND={j14_on_gnd}")
failed = 0
for name, ok in checks:
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    if not ok:
        failed += 1
print("NEW_PARTS:")
for r in ("U5", "J14", "R50", "R51", "R52", "C30", "C31", "C32", "C33"):
    print(f"  {r:4} = {comps[r][0][0]:18} | {comps[r][0][1]}")
print(f"AUDIT_FAILED={failed}")
