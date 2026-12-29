import json, collections
d = json.load(open("c:/Users/nguye/OneDrive/Desktop/sound_sensor/.tmp/p1/check_plan/erc_11.json", encoding="utf-8"))
print(d.get("coordinate_units"), [ (s["path"], len(s["violations"])) for s in d["sheets"]])
print(collections.Counter((s["path"], v["type"]) for s in d["sheets"] for v in s["violations"]))
