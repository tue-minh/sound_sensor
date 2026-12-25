import json, sys, re
from collections import Counter

def erc(path):
    j = json.load(open(path, encoding='utf-8'))
    c = Counter()
    details = []
    for sheet in j.get('sheets', []):
        for v in sheet.get('violations', []):
            c[(v.get('severity'), v.get('type'))] += 1
            if v.get('severity') == 'error':
                details.append((sheet.get('path'), v.get('type'), v.get('description'), v.get('items', [])))
    for k, n in sorted(c.items(), key=lambda x: -x[1]):
        print(n, k)
    print('--- errors ---')
    for d in details:
        print(d)

def nets(path, pats):
    s = open(path, encoding='utf-8').read()
    # find each net block
    for m in re.finditer(r'\(net \(code "(\d+)"\) \(name "([^"]*)"\).*?\n(.*?)\)\n', s, re.S):
        name, body = m.group(2), m.group(3)
        if any(re.search(p, name) for p in pats) or any(re.search(p, body) for p in pats):
            nodes = re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)(?: \(pinfunction "[^"]*"\))? \(pintype "([^"]+)"\)\)', body)
            print('NET', name, nodes)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'erc':
        erc(sys.argv[2])
    else:
        nets(sys.argv[2], sys.argv[3:])
