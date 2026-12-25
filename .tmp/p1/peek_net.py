import os, re, glob

p = r'D:\Project_Kicad\sound_sensor\.tmp\p1\check_plan'
files = sorted(glob.glob(os.path.join(p, 'net*.net')), key=os.path.getmtime)
for f in files:
    s = open(f, encoding='utf-8').read()
    i = s.find('(components')
    c = s[i:] if i >= 0 else ''
    refs = re.findall(r'\(comp \(ref "([^"]+)"\)', c)
    print(os.path.basename(f), os.path.getmtime(f), len(refs), [r for r in refs if r.startswith('SW')])
