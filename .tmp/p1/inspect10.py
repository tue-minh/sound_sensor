import re
import sys
from pathlib import Path

ROOT = Path(r"D:\Project_Kicad\sound_sensor\sound_sensor")

for name in ["codec.kicad_sch", "power.kicad_sch", "sound_sensor.kicad_sch", "mcu.kicad_sch"]:
    p = ROOT / name
    if not p.exists():
        continue
    text = p.read_text(encoding="utf-8")
    # find top-level symbol instances (tab-indented "(symbol\n\t\t(lib_id")
    for m in re.finditer(r"\n\t\(symbol\n\t\t\(lib_id \"power:GND\"\)\n\t\t\(at ([0-9.\-]+) ([0-9.\-]+) ([0-9.]+)\)", text):
        rot = m.group(3)
        if rot not in ("0",):
            start = m.start() + 1
            # find matching close paren for this top-level symbol by brace depth
            depth = 0
            i = start
            while i < len(text):
                c = text[i]
                if c == "(":
                    depth += 1
                elif c == ")":
                    depth -= 1
                    if depth == 0:
                        break
                i += 1
            block = text[start:i + 1]
            print("=" * 60)
            print(f"{name}: GND rot={rot} at ({m.group(1)}, {m.group(2)})")
            print(block)
            print()
