import sys, ezdxf
from ezdxf.math import Vec3
src, dst = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src); db = d.entitydb
SC = 14479.0                      # slewing centre x (elevation)
HALF = 4150.0                     # QAY200 transverse outrigger span 8300 / 2
JL, JR = 9603.0, 19356.0          # current jack centre lines (1095, 1183)
dxL, dxR = (SC - HALF) - JL, (SC + HALF) - JR

def hx(a, b): return [format(i, 'X') for i in range(int(a, 16), int(b, 16) + 1)]
left  = ['1092', '1094', '1095', '1096', '1097'] + hx('1099', '10B4')
right = ['1180', '1182', '1183', '1184', '1185'] + hx('1186', '11A1')
for hs, dx in ((left, dxL), (right, dxR)):
    for h in hs:
        e = db.get(h)
        assert e is not None, h
        e.translate(dx, 0, 0)
# outrigger beams: move only the outer end (into the box stays)
for h, dx, outer in (('1093', dxL, min), ('D4D', dxL, min), ('1181', dxR, max), ('117F', dxR, max)):
    e = db[h]
    if e.dxftype() == 'LINE':
        s, t = e.dxf.start, e.dxf.end
        if outer(s.x, t.x) == s.x: e.dxf.start = s + Vec3(dx, 0, 0)
        else:                      e.dxf.end = t + Vec3(dx, 0, 0)
    else:  # LWPOLYLINE: shift vertices on the outer side
        pts = list(e.get_points('xyseb'))
        xo = outer(p[0] for p in pts)
        e.set_points([(p[0] + dx if abs(p[0] - xo) < 1 else p[0],) + tuple(p[1:]) for p in pts], 'xyseb')

jl, jr = SC - HALF, SC + HALF
# 8300 span dim -> true measurement
dm = db['151F']; dm.dxf.defpoint = (jl, dm.dxf.defpoint.y, 0)
dm.dxf.defpoint2 = (jl, dm.dxf.defpoint2.y, 0); dm.dxf.defpoint3 = (jr, dm.dxf.defpoint3.y, 0)
dm.dxf.text = '<>'
# trailer edge -> jack centre dim (was "1200" override on 651)
TE = 7479.0 + 1500.0              # tank/trailer centre + half of 3.0 m trailer
dm = db['1510']; dm.dxf.defpoint = (TE, dm.dxf.defpoint.y, 0)
dm.dxf.defpoint2 = (TE, dm.dxf.defpoint2.y, 0); dm.dxf.defpoint3 = (jl, dm.dxf.defpoint3.y, 0)
dm.dxf.text = '<>'
for h in ('151F', '1510'):
    e = db[h]
    if e.dxf.hasattr('text_midpoint'): e.dxf.discard('text_midpoint')
    e.dxf.dimtype = e.dxf.dimtype & ~128   # text at default position
    o = e.override(); o['dimclrt'] = 256; o.commit(); o.render()

# ---- data only (R7, 80t hook block) ----
T = {'A4': ('64.88 Tons', '76.0 Tons'),
     'A7': ('11.0m x 2.386 x 2.5634m', '11.018m x 2.507 x 2.972m'),
     '3369': ('68', '64'),
     '336F': ('17.7', '7.0'), '3370': ('17.7', '7.0'),
     '3377': ('67.0', '77.35'),
     '337A': ('89.89', '99.17'), '337B': ('85.89', '99.17')}
for h, (o, n) in T.items():
    assert db[h].dxf.text == o, (h, db[h].dxf.text); db[h].dxf.text = n
m = db['150E']; assert m.text.endswith('Capacity: 78.0T')
m.text = m.text + '\\PHook block: 80t (1.15T)'
d.saveas(dst)
print('dxL', dxL, 'dxR', dxR, 'gap', jl - TE)
