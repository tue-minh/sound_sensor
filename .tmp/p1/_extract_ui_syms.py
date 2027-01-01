import os
import re

OUT_PATH = r"d:\Project_Kicad\sound_sensor\.tmp\p1\ui_board_syms.txt"
TARGETS = [
    (r"D:\Kicad\share\kicad\symbols\Connector_Generic.kicad_sym", "Connector_Generic", ["Conn_01x30"]),
    (r"D:\Kicad\share\kicad\symbols\Connector_Generic_MountingPin.kicad_sym", "Connector_Generic_MountingPin", ["Conn_01x04_MountingPin"]),
    (r"D:\Kicad\share\kicad\symbols\Connector.kicad_sym", "Connector", ["TestPoint"]),
    (r"D:\Kicad\share\kicad\symbols\Interface_Expansion.kicad_sym", "Interface_Expansion", ["MCP23008-xSO"]),
    (r"D:\Kicad\share\kicad\symbols\Device.kicad_sym", "Device", ["RotaryEncoder_Switch", "R", "C"]),
    (r"D:\Kicad\share\kicad\symbols\power.kicad_sym", "power", ["PWR_FLAG"]),
]


def extract_symbol_block(text: str, name: str):
    needle = f'\t(symbol "{name}"\n'
    start = text.find(needle)
    if start == -1:
        needle = f'\t(symbol "{name}"\r\n'
        start = text.find(needle)
    if start == -1:
        needle = f'(symbol "{name}"'
        m = re.search(r'(?m)^\t\(symbol "' + re.escape(name) + r'"\s*$', text)
        if not m:
            raise ValueError(f"Symbol {name} not found")
        start = m.start()
    depth = 0
    in_str = False
    esc = False
    i = start
    while i < len(text):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    return text[start : i + 1]
        i += 1
    raise ValueError(f"Unbalanced parens for {name}")


def prefix_top_symbol(block: str, lib: str, name: str) -> str:
    old = f'(symbol "{name}"'
    new = f'(symbol "{lib}:{name}"'
    idx = block.find(old)
    if idx == -1:
        raise ValueError(f"Cannot prefix {name}")
    out = block[:idx] + new + block[idx + len(old):]
    if "(extends " in out:
        raise ValueError(f"Symbol {lib}:{name} uses (extends ...) — must be flattened!")
    return out


def main():
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    parts = []
    for path, lib, names in TARGETS:
        with open(path, "r", encoding="utf-8", newline="") as f:
            text = f.read()
        for name in names:
            blk = extract_symbol_block(text, name)
            blk = prefix_top_symbol(blk, lib, name)
            # Normalize to LF inside snippet, keep one leading tab->2 tabs note for sch
            blk_lf = blk.replace("\r\n", "\n").replace("\r", "\n")
            parts.append(f";; === {lib}:{name} ===\n{blk_lf}\n")
            print(f"Extracted {lib}:{name} ({len(blk_lf)} chars)")
    with open(OUT_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(parts))
    print(f"Saved to {OUT_PATH}")


if __name__ == "__main__":
    main()
