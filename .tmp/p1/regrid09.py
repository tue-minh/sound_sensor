s = open('D:/Project_Kicad/sound_sensor/.tmp/p1/apply09_p2.py').read()
s = s.replace('145.415', '146.05').replace('122.555', '121.92')
open('D:/Project_Kicad/sound_sensor/.tmp/p1/apply09_p2.py', 'w').write(s)
print('ok', s.count('146.05'), s.count('121.92'))
