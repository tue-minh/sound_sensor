import re, collections
refs = []
for s in ["sound_sensor","mcu","codec","power"]:
    t = open(f"c:/Users/nguye/OneDrive/Desktop/sound_sensor/sound_sensor/{s}.kicad_sch", encoding="utf-8").read()
    refs += re.findall(r'\(property "Reference" "(#PWR\d+)"', t)
print(len(refs), [r for r,c in collections.Counter(refs).items() if c>1])
