import re
net = open("c:/Users/nguye/OneDrive/Desktop/sound_sensor/.tmp/p1/check_plan/net_11.net", encoding="utf-8").read()
exp = {
 "J9": ["3v3_sys","GND","PA5","PA7","PA4","PA3","PB0"],
 "J10": ["3v3_sys","GND","PA9","PA10","PA8"],
 "J11": ["GND","3v3_sys","PB9","PB8"],
 "J12": ["3v3_sys","GND","PA15","PB10","PC13"],
}
nets = re.findall(r'\(net \(code "\d+"\) \(name "([^"]*)"\)[^\n]*\n(.*?)(?=\n    \(net |\Z)', net[net.index("(nets"):], re.S)
got = {}
for name, body in nets:
    for ref, pin in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', body):
        got.setdefault(ref, {})[pin] = name
ok = True
for r, nl in exp.items():
    want = {str(i+1): n for i, n in enumerate(nl)}; want["MP"] = "GND"
    for p, n in want.items():
        g = got.get(r, {}).get(p, "")
        flag = g.endswith(n)
        ok &= flag
        print(r, p, "want", n, "got", g, "OK" if flag else "FAIL")
print("ALL OK" if ok else "MISMATCH")
print("J3/J4 in net:", "J3" in got or "J4" in got, '(ref "J3")' in net, '(ref "J4")' in net)
