import re, sys

def parse_wires(path):
    s = open(path, encoding='utf-8').read()
    wires = []
    for m in re.finditer(r'\(wire\s*\n\s*\(pts\s*\n\s*\(xy ([-\d.]+) ([-\d.]+)\) \(xy ([-\d.]+) ([-\d.]+)\)\s*\n\s*\)\s*\n\s*\(stroke.*?\n\s*\)\s*\n\s*\(uuid "([^"]+)"\)\s*\n\s*\)', s, re.S):
        x1, y1, x2, y2, u = float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), m.group(5)
        wires.append((x1, y1, x2, y2, u, m.start()))
    return wires

if __name__ == '__main__':
    path = sys.argv[1]
    xmin, xmax, ymin, ymax = map(float, sys.argv[2:6])
    for w in parse_wires(path):
        x1, y1, x2, y2, u, _ = w
        if max(x1,x2) >= xmin and min(x1,x2) <= xmax and max(y1,y2) >= ymin and min(y1,y2) <= ymax:
            print(f'({x1}, {y1}) -> ({x2}, {y2})  uuid={u}')
