p = "c:/Users/nguye/OneDrive/Desktop/sound_sensor/.tmp/p1/_audit.py"
s = open(p, encoding="utf-8").read()
s = s.replace("""nets = re.findall(r'\\(net \\(code "\\d+"\\) \\(name "([^"]*)"\\)(.*?)\\n    \\)', net, re.S)""",
 """nets = re.findall(r'\\(net \\(code "\\d+"\\) \\(name "([^"]*)"\\)[^\\n]*\\n(.*?)(?=\\n    \\(net |\\Z)', net[net.index("(nets"):], re.S)""")
open(p, "w", encoding="utf-8").write(s)
