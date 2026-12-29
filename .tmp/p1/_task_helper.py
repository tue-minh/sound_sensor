import json
import collections
import re

R = "c:/Users/nguye/OneDrive/Desktop/sound_sensor/.tmp/p1/check_plan/"


def load(name):
    d = json.load(open(R + name, encoding="utf-8"))
    out = []
    for sh in d["sheets"]:
        for v in sh["violations"]:
            out.append((sh["path"], v["type"], v["severity"], v["description"],
                        [(i["description"], i["pos"]["x"], i["pos"]["y"]) for i in v["items"]]))
    return out


base, new = load("erc_baseline.json"), load("erc_11.json")
for nm, d in (("baseline", base), ("new", new)):
    print(nm, len(d), collections.Counter((v[1], v[2]) for v in d))
key = lambda v: (v[0], v[1], v[3])
bc, nc = collections.Counter(map(key, base)), collections.Counter(map(key, new))
print("diff new-base:", list((nc - bc).items())[:10])
print("diff base-new:", list((bc - nc).items())[:10])
print("items with x>=200mm (new connectors region):")
for v in new:
    for it in v[4]:
        if it[1] >= 200:
            print(v[1], v[3], it)

net = open(R + "net_11.net", encoding="utf-8").read()
refs = re.findall(r'\(comp \(ref "([^"]+)"\)', net)
print("comps", len(refs), "dups", [r for r, c in collections.Counter(refs).items() if c > 1])
print("J refs in net:", sorted(r for r in refs if r.startswith("J")))
