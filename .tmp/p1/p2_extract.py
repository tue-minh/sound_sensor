import sys, os

def read_sexp_blocks(path, target_names):
    text = open(path, encoding='utf-8').read()
    # scan top-level forms inside (kicad_symbol_lib ...)
    i = text.find('(')
    # tokenizer: find forms at depth 1 that are (symbol "..."
    blocks = {}
    n = len(text)
    depth = 0
    in_str = False
    esc = False
    i = 0
    # skip to first char
    while i < n:
        c = text[i]
        if in_str:
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == '"': in_str = False
        else:
            if c == '"': in_str = True
            elif c == '(':
                depth += 1
                if depth == 2 and text.startswith('(symbol ', i):
                    start = i
                    # read name
                    j = i + len('(symbol ')
                    # quoted name
                    if text[j] == '"':
                        j += 1
                        name_chars = []
                        while text[j] != '"':
                            if text[j] == '\\': j += 1
                            name_chars.append(text[j]); j += 1
                        name = ''.join(name_chars)
                    else:
                        raise ValueError('unexpected')
                    if name in target_names:
                        # find balanced end
                        d = 0; k = start; s = False; e = False
                        while k < n:
                            ch = text[k]
                            if s:
                                if e: e = False
                                elif ch == '\\': e = True
                                elif ch == '"': s = False
                            else:
                                if ch == '"': s = True
                                elif ch == '(': d += 1
                                elif ch == ')':
                                    d -= 1
                                    if d == 0:
                                        blocks[name] = text[start:k+1]
                                        break
                            k += 1
            elif c == ')':
                depth -= 1
        i += 1
    return blocks

if __name__ == '__main__':
    lib = sys.argv[1]
    names = sys.argv[2:]
    blocks = read_sexp_blocks(lib, set(names))
    for nm in names:
        if nm in blocks:
            print('===== ' + nm + ' =====')
            print(blocks[nm])
        else:
            print('===== MISSING ' + nm + ' =====')
