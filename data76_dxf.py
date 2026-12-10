import sys, ezdxf
d = ezdxf.readfile(sys.argv[1]); db = d.entitydb
T = {'A4': ('64.88 Tons', '76.0 Tons'),
     'A7': ('11.0m x 2.386 x 2.5634m', '11.018m x 2.507 x 2.972m'),
     '3369': ('68', '64'),
     '336F': ('17.7', '7.0'), '3370': ('17.7', '7.0'),
     '3377': ('67.0', '77.35'),
     '337A': ('89.89', '99.17'), '337B': ('85.89', '99.17')}
for h, (o, n) in T.items():
    assert db[h].dxf.text == o, (h, db[h].dxf.text); db[h].dxf.text = n
m = db['150E']; assert m.text.endswith('Capacity: 78.0T')
m.text += '\\PHook block: 80t (1.15T)'
d.saveas(sys.argv[2])
