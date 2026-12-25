import json, sys, re

def dump_erc(path):
    with open(path, encoding='utf-8') as f:
        j = json.load(f)
    print("===", path)
    for sheet in j.get('sheets', []):
        for v in sheet.get('violations', []):
            print(v.get('type'), '|', v.get('description'), '|', v.get('severity'))

def refs(netpath):
    s = open(netpath, encoding='utf-8').read()
    refs = re.findall(r'\(comp \(ref "([^"]+)"\)', s)
    from collections import Counter
    c = Counter(refs)
    print("===", netpath, "components:", len(refs))
    dup = {k: v for k, v in c.items() if v > 1}
    print("dups:", dup)
    print("FLG:", [r for r in refs if r.startswith('#FLG')])
    print("Q:", [r for r in refs if re.fullmatch(r'Q\d+', r)])
    print("R26-29:", [r for r in refs if r in ('R26','R27','R28','R29')])
    print("C30:", [r for r in refs if r == 'C30'])

if __name__ == '__main__':
    for a in sys.argv[1:]:
        if a.endswith('.json'):
            dump_erc(a)
        else:
            refs(a)
