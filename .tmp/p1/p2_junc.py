import re, sys

def junctions(path):
    s = open(path, encoding='utf-8').read()
    for m in re.finditer(r'\(junction\s*\n\s*\(at ([-\d.]+) ([-\d.]+)\)', s):
        print(m.group(1), m.group(2), m.start())

def pins_in_lib(path, symname):
    s = open(path, encoding='utf-8').read()
    # find symbol block
    m = re.search(r'\t\t\(symbol "' + re.escape(symname) + r'"', s)
    if not m:
        print('not found'); return
    start = m.start()
    # find balanced
    d=0; k=start; instr=False; esc=False
    while k < len(s):
        c=s[k]
        if instr:
            if esc: esc=False
            elif c=='\\': esc=True
            elif c=='"': instr=False
        else:
            if c=='"': instr=True
            elif c=='(': d+=1
            elif c==')':
                d-=1
                if d==0: break
        k+=1
    blk = s[start:k+1]
    for pm in re.finditer(r'\(pin \w+ \w+\s*\n\s*\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\s*\n\s*\(length ([-\d.]+)\)\s*\n\s*\(name "([^"]*)".*?\(number "([^"]+)"', blk, re.S):
        print(f'pin {pm.group(6)} name={pm.group(5)} at=({pm.group(1)},{pm.group(2)},{pm.group(3)}) len={pm.group(4)}')

if __name__ == '__main__':
    if sys.argv[1] == 'junc':
        junctions(sys.argv[2])
    else:
        pins_in_lib(sys.argv[2], sys.argv[3])
