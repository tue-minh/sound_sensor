import re

src = r'D:\Kicad\share\kicad\symbols\Device.kicad_sym'
dst = r'd:\Project_Kicad\sound_sensor\.tmp\p1\r_pack04_sym.txt'

with open(src, 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('\t(symbol "R_Pack04"')
assert idx != -1, 'R_Pack04 not found in Device.kicad_sym'
d = 0
i = idx + 1  # at '('
while i < len(text):
    c = text[i]
    if c == '"':
        i += 1
        while i < len(text):
            if text[i] == '\\':
                i += 2
                continue
            if text[i] == '"':
                break
            i += 1
    elif c == '(':
        d += 1
    elif c == ')':
        d -= 1
        if d == 0:
            end = i + 1
            break
    i += 1

blk = text[idx:end]
assert '(extends ' not in blk, 'Unexpected extends in R_Pack04!'
# Prefix top-level symbol name only -> Device:R_Pack04, leave sub-symbols R_Pack04_0_1 / R_Pack04_1_1 unprefixed
blk = blk.replace('(symbol "R_Pack04"', '(symbol "Device:R_Pack04"', 1)
# Indent one extra tab so it drops cleanly inside (lib_symbols ...)
indented = '\n'.join(('\t' + ln if ln else ln) for ln in blk.splitlines())

with open(dst, 'w', encoding='utf-8', newline='\n') as f:
    f.write(indented + '\n')

print(f'Extracted Device:R_Pack04 -> {dst} ({len(indented.splitlines())} lines, {len(indented)} bytes)')
