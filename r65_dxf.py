import sys, math, ezdxf
from ezdxf import bbox
from ezdxf.math import Vec3
src, dst = sys.argv[1], sys.argv[2]
R_OLD, R_NEW = 7000.0, 6500.0
SH = R_OLD - R_NEW                      # load/trailer move towards crane
d = ezdxf.readfile(src); db = d.entitydb; msp = d.modelspace()
G = {g_name: g for g_name, g in d.groups}

# ---------- elevation transform (same as the script that produced this sheet)
dim7 = db['152E']
EX, EY = dim7.dxf.defpoint3.x, dim7.dxf.defpoint3.y
XC_PDF, YG_PDF = 634.8, 333.9
SE = 7000 / (706.8 - 634.8)
def xe(x, y): return (EX - (x - XC_PDF) * SE, EY + (YG_PDF - y) * SE)
def ex(X, Y): return (XC_PDF - (X - EX) / SE, YG_PDF - (Y - EY) / SE)
def rot(p, c, a):
    ca, sa = math.cos(a), math.sin(a); dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca)
def seg(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy
    t = ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2
    return math.hypot(p[0] - (a[0] + t * vx), p[1] - (a[1] + t * vy)), t
FOOT, CYL_B, CYL_T, SHEAVE = (598.74, 288.62), (639.90, 300.86), (664.50, 207.74), (706.74, 141.38)
LB = math.hypot(SHEAVE[0] - FOOT[0], SHEAVE[1] - FOOT[1])
nsx = XC_PDF + R_NEW / SE
nsy = FOOT[1] - math.sqrt(LB ** 2 - (nsx - FOOT[0]) ** 2)
DA = math.atan2(nsy - FOOT[1], nsx - FOOT[0]) - math.atan2(SHEAVE[1] - FOOT[1], SHEAVE[0] - FOOT[0])
CYL_T2 = rot(CYL_T, FOOT, DA)
CA = math.atan2(CYL_T2[1] - CYL_B[1], CYL_T2[0] - CYL_B[0]) - math.atan2(CYL_T[1] - CYL_B[1], CYL_T[0] - CYL_B[0])
CS = math.hypot(CYL_T2[0] - CYL_B[0], CYL_T2[1] - CYL_B[1]) / math.hypot(CYL_T[0] - CYL_B[0], CYL_T[1] - CYL_B[1])
def f_boom(X, Y): return xe(*rot(ex(X, Y), FOOT, DA))
def f_cyl(X, Y):
    p = rot(ex(X, Y), CYL_B, CA)
    return xe(CYL_B[0] + (p[0] - CYL_B[0]) * CS, CYL_B[1] + (p[1] - CYL_B[1]) * CS)
def f_shift(X, Y): return (X + SH, Y)
sheave_new = xe(nsx, nsy); sheave_old = xe(*SHEAVE)

def pts_of(e):
    if e.dxftype() == 'LINE': return [tuple(e.dxf.start)[:2], tuple(e.dxf.end)[:2]]
    return [tuple(p[:2]) for p in e.get_points('xy')]
def apply(e, f):
    if e.dxftype() == 'LINE':
        e.dxf.start = Vec3(*f(*tuple(e.dxf.start)[:2])); e.dxf.end = Vec3(*f(*tuple(e.dxf.end)[:2]))
    else:
        e.set_points([f(p[0], p[1]) + tuple(p[2:]) for p in e.get_points('xyseb')], 'xyseb')

cnt = dict(rope=0, shift=0, cyl=0, boom=0, fixed=0)
def in_boom(q, wide):
    dist, t = seg(q, FOOT, SHEAVE)
    lim = (14.5 if wide else 9.5) if t * LB < 165 else 18.0
    return t * LB > -6 and t < 1.14 and dist < lim
crane_g, load_g = list(G['ELEV_CRANE']), list(G['ELEV_LOAD_TRAILER'])
new_crane, new_load = [], []
for e in crane_g + load_g:
    is_load = e in load_g
    if e.dxftype() not in ('LINE', 'LWPOLYLINE'):
        if is_load: e.translate(SH, 0, 0); new_load.append(e)
        else: new_crane.append(e)
        cnt['fixed'] += 1; continue
    P = [ex(*p) for p in pts_of(e)]
    x0, x1 = min(p[0] for p in P), max(p[0] for p in P); y0, y1 = min(p[1] for p in P), max(p[1] for p in P)
    if 703 < x0 and x1 < 711 and (y1 - y0) > 50 and (x1 - x0) < 0.5:          # hoist rope
        top = max(p[1] for p in pts_of(e))
        apply(e, lambda X, Y: (X + SH, sheave_new[1] - (sheave_old[1] - Y) if abs(Y - top) < 1 else Y))
        new_crane.append(e); cnt['rope'] += 1; continue
    if (698 <= x0 and x1 <= 716 and 250 <= y0 and y1 <= 273.5) or (x0 >= 686 and y0 >= 250):
        apply(e, f_shift); (new_load if is_load else new_crane).append(e); cnt['shift'] += 1; continue   # hook, slings, load, trailer
    if all(seg(q, CYL_B, CYL_T)[0] < 6.0 and -0.1 < seg(q, CYL_B, CYL_T)[1] < 1.05 for q in P):
        apply(e, f_cyl); new_crane.append(e); cnt['cyl'] += 1; continue
    far = max(seg(q, FOOT, SHEAVE)[1] for q in P) * LB > 25
    if all(in_boom(q, False) for q in P) or (far and all(in_boom(q, True) for q in P)):
        apply(e, f_boom); new_crane.append(e); cnt['boom'] += 1; continue
    if is_load:
        print('unclassified load-group entity', e.dxf.handle, [round(v, 1) for v in (x0, x1, y0, y1)])
        apply(e, f_shift); new_load.append(e)
    else:
        new_crane.append(e)
    cnt['fixed'] += 1
G['ELEV_CRANE'].set_data(new_crane); G['ELEV_LOAD_TRAILER'].set_data(new_load)
print(cnt, 'boom angle change deg', round(math.degrees(DA), 2),
      'new angle', round(math.degrees(math.atan2(FOOT[1] - nsy, nsx - FOOT[0])), 1),
      'old angle', round(math.degrees(math.atan2(FOOT[1] - SHEAVE[1], SHEAVE[0] - FOOT[0])), 1))

# ---------- plan
CX, CY = 43515.0, 22382.0
for e in G['PLAN_TRAILER']: e.translate(0, SH, 0)
k = R_NEW / R_OLD
rad = list(G['PLAN_RADIUS_7000'])
for e in rad: apply(e, lambda X, Y: (CX + (X - CX) * k, CY + (Y - CY) * k))
d.groups.delete('PLAN_RADIUS_7000')
g = d.groups.new('PLAN_RADIUS_6500'); g.extend(rad)

# ---------- dimensions
def redim(h, **pts):
    e = db[h]
    for kk, v in pts.items(): setattr(e.dxf, kk, Vec3(v))
    e.dxf.text = '<>'
    if e.dxf.hasattr('text_midpoint'): e.dxf.discard('text_midpoint')
    e.dxf.dimtype = e.dxf.dimtype & ~128
    o = e.override(); o['dimclrt'] = 256; o.commit(); o.render()
e = db['152E']; redim('152E', defpoint=(e.dxf.defpoint.x + SH, e.dxf.defpoint.y), defpoint2=(e.dxf.defpoint2.x + SH, e.dxf.defpoint2.y))
e = db['1510']; redim('1510', defpoint=(e.dxf.defpoint.x + SH, e.dxf.defpoint.y), defpoint2=(e.dxf.defpoint2.x + SH, e.dxf.defpoint2.y))
e = db['3352']; redim('3352', defpoint3=(e.dxf.defpoint3.x, e.dxf.defpoint3.y + SH))
for h in ('152E', '1510', '3352', '151F', '3343'):
    print(h, round(db[h].get_measurement(), 1))

# ---------- texts
T = {'3333': ('Working radius: 7.0m/78.0T', 'Working radius: 6.5m/78.0T'),
     '336F': ('7.0', '6.5'), '3370': ('7.0', '6.5')}
for h, (o, n) in T.items():
    assert db[h].dxf.text == o, (h, db[h].dxf.text); db[h].dxf.text = n
m = db['150E']; assert 'Working radius: 7.0m' in m.text
m.text = m.text.replace('Working radius: 7.0m', 'Working radius: 6.5m')
d.saveas(dst)
