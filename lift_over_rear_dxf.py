import sys, math, ezdxf
from ezdxf.math import Vec3
from ezdxf.enums import TextEntityAlignment as TA
src, dst = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src); db = d.entitydb; msp = d.modelspace()
G = {n: g for n, g in d.groups}
R = 6500.0; HALF_TR = 1500.0; REAR_OR, FRONT_OR, HALF_LAT = 3760.0, 5140.0, 4150.0
TAIL = 4850.0                                   # XCMG: turning radius at swing table tail

def pts_apply(e, f):
    if e.dxftype() == 'LINE':
        e.dxf.start = Vec3(*f(*tuple(e.dxf.start)[:2])); e.dxf.end = Vec3(*f(*tuple(e.dxf.end)[:2]))
    elif e.dxftype() == 'LWPOLYLINE':
        e.set_points([f(p[0], p[1]) + tuple(p[2:]) for p in e.get_points('xyseb')], 'xyseb')
    else:
        raise ValueError(e.dxftype())

def redim(h, angle=None, **pts):
    e = db[h]
    for k, v in pts.items(): setattr(e.dxf, k, Vec3(v))
    if angle is not None: e.dxf.angle = angle
    e.dxf.text = '<>'
    if e.dxf.hasattr('text_midpoint'): e.dxf.discard('text_midpoint')
    e.dxf.dimtype = e.dxf.dimtype & ~128
    o = e.override(); o['dimclrt'] = 256; o.commit(); o.render()
    return round(e.get_measurement(), 1)

def newdim(p1, p2, base, angle=0):
    dm = msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, dimstyle='DIM125',
                            override={'dimclrt': 256}, dxfattribs={'layer': 'DIM'})
    dm.render(); return round(dm.dimension.get_measurement(), 1)

# ======================= ELEVATION: outriggers along the carrier (rear 3760 / front 5140)
SC = db['152E'].dxf.defpoint3.x
jl_old, jr_old = SC - HALF_LAT, SC + HALF_LAT
jl_new, jr_new = SC - REAR_OR, SC + FRONT_OR
beams = {'1093': min, 'D4D': min, '1181': max, '117F': max}
for gname, dx in (('ELEV_OUTRIGGER_LEFT', jl_new - jl_old), ('ELEV_OUTRIGGER_RIGHT', jr_new - jr_old)):
    for e in G[gname]:
        h = e.dxf.handle
        if h in beams:
            f = beams[h]
            if e.dxftype() == 'LINE':
                s, t = Vec3(e.dxf.start), Vec3(e.dxf.end)
                if f(s.x, t.x) == s.x: e.dxf.start = s + Vec3(dx, 0, 0)
                else: e.dxf.end = t + Vec3(dx, 0, 0)
            else:
                pts = list(e.get_points('xyseb')); xo = f(p[0] for p in pts)
                e.set_points([(p[0] + dx,) + tuple(p[1:]) if abs(p[0] - xo) < 1 else p for p in pts], 'xyseb')
        else:
            e.translate(dx, 0, 0)
y_ = db['151F'].dxf.defpoint2.y
m1 = redim('151F', defpoint=(jl_new, db['151F'].dxf.defpoint.y), defpoint2=(jl_new, y_), defpoint3=(jr_new, y_))
te = SC - R + HALF_TR
m2 = redim('1510', defpoint=(te, db['1510'].dxf.defpoint.y), defpoint2=(te, y_), defpoint3=(jl_new, y_))
print('elev span', m1, 'trailer-jack', m2)

# ======================= PLAN
CX, CY = 43513.0, 22386.0                      # slewing ring centre
FX, RX = CX - FRONT_OR, CX + REAR_OR
BY, TY = CY - HALF_LAT, CY + HALF_LAT
# 1) superstructure (platform + counterweight) turned 180 deg: boom over rear, counterweight to the front
sup = [db[format(i, 'X')] for i in range(0x153E, 0x159A)]
for e in sup:
    pts_apply(e, lambda x, y: (2 * CX - x, 2 * CY - y))
# 2) trailer: turned 90 deg, parked behind the crane, load centre at R6.5
P0 = (CX, 22382.0 - R)                         # current load (deck) centre
P1 = (CX + R, CY)
for e in G['PLAN_TRAILER']:
    if e.dxftype() in ('LINE', 'LWPOLYLINE'):
        pts_apply(e, lambda x, y: (P1[0] - (y - P0[1]), P1[1] + (x - P0[0])))
    else:
        e.translate(P1[0] - P0[0], P1[1] - P0[1], 0)
        e.rotate_z(math.pi / 2) if False else None
        raise ValueError('unexpected entity ' + e.dxftype())
# 3) dimensions
print('8300 (moved to front side)', redim('3343', defpoint=(FX - 3400, TY), defpoint2=(FX, TY), defpoint3=(FX, BY)))
db['3352'].destroy() if False else None
print('trailer edge - rear jack', redim('3352', angle=0, defpoint=(RX, BY - 1700), defpoint2=(RX, BY), defpoint3=(CX + R - HALF_TR, BY)))
print('8900', round(db['3334'].get_measurement(), 1))
print('R', newdim((CX, CY), (CX + R, CY), base=(CX, TY + 2300)))
# 4) tail swing circle + label
ts = msp.add_circle((CX, CY), TAIL, dxfattribs={'layer': 'RADIUS-PDF', 'linetype': 'DASHED', 'color': 1})
a = math.radians(-100)
lp = (CX + TAIL * math.cos(a), CY + TAIL * math.sin(a))
ld = msp.add_leader([lp, (lp[0] - 200, 15100), (lp[0] + 300, 15100)], dimstyle='DIM125', dxfattribs={'layer': 'TEXT'})
t1 = msp.add_text('Tail swing R4850', height=275, dxfattribs={'layer': 'TEXT', 'style': 'ARIAL'})
t1.set_placement((lp[0] + 400, 15100), align=TA.MIDDLE_LEFT)
G['PLAN_RADIUS_6500'].extend([ts])
# 5) note
note = ('LIFT OVER REAR\\P'
        '1. Trailer parks behind the crane,\\P    load centre at R6.5m.\\P'
        '2. Trailer edge to rear outrigger\\P    centre 1240mm, to rear mat edge 490mm.\\P'
        '3. Tail swing R4850: only 150mm to\\P    the trailer. Do NOT slew the\\P'
        '    counterweight towards the trailer\\P    while it is parked.\\P'
        '    Barricade + signalman.\\P'
        '4. Check rear outrigger reactions\\P    and ground bearing.')
mt = msp.add_mtext(note, dxfattribs={'layer': 'TEXT', 'char_height': 300, 'style': 'ARIAL', 'width': 7600})
mt.set_location((28600, 17900), attachment_point=1)
# ======================= texts (as in the user's PDF)
T = {'3373': ('78.0', '83.5'), '3374': ('78.0', '83.5'), '3377': ('77.35', '78.8'),
     '337A': ('99.17', '94.37'), '337B': ('99.17', '94.37'),
     '3333': ('Working radius: 6.5m/78.0T', 'Working radius: 6.5m/83.5T')}
for h, (o, n) in T.items():
    assert db[h].dxf.text == o, (h, db[h].dxf.text); db[h].dxf.text = n
m = db['150E']
m.text = m.text.replace('Capacity: 78.0T', 'Capacity: 83.5T').replace('Hook block: 80t (1.15T)', 'Hook block: 180t (2.555T)')
d.groups.new('PLAN_SUPERSTRUCTURE').extend(sup)
d.groups.new('PLAN_NOTES_LIFT_OVER_REAR').extend([mt, ld, t1])
d.saveas(dst)
