"""Reposition only (no new drawing, no data text changes):
   R = 7000, outrigger 8300 (transverse) x 8900 (long., 5140 front / 3760 rear of slewing centre).
   Also creates DXF groups so each assembly can be moved in AutoCAD."""
import sys, ezdxf
from ezdxf import bbox
from ezdxf.math import Vec3
src, dst = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src); db = d.entitydb; msp = d.modelspace()
def hx(a, b): return [format(i, 'X') for i in range(int(a, 16), int(b, 16) + 1)]

def move_end(e, dx, dy, pick):
    """move the vertex/end chosen by pick(list of points)->point (outer end of a beam)."""
    if e.dxftype() == 'LINE':
        s, t = Vec3(e.dxf.start), Vec3(e.dxf.end)
        if pick([s, t]) is s: e.dxf.start = s + Vec3(dx, dy, 0)
        else:                 e.dxf.end = t + Vec3(dx, dy, 0)
    else:
        pts = list(e.get_points('xyseb')); vs = [Vec3(p[0], p[1]) for p in pts]; o = pick(vs)
        e.set_points([(p[0] + dx, p[1] + dy) + tuple(p[2:]) if (abs(p[0]-o.x) < 1 and abs(p[1]-o.y) < 1) else p
                      for p in pts], 'xyseb')

def set_dim(h, dp, p2, p3):
    e = db[h]
    e.dxf.defpoint = Vec3(dp); e.dxf.defpoint2 = Vec3(p2); e.dxf.defpoint3 = Vec3(p3)
    e.dxf.text = '<>'
    if e.dxf.hasattr('text_midpoint'): e.dxf.discard('text_midpoint')
    e.dxf.dimtype = e.dxf.dimtype & ~128
    o = e.override(); o['dimclrt'] = 256; o.commit(); o.render()

groups = {}
# ---------------- ELEVATION ----------------
SC = 14479.0; HALF = 4150.0
eL = ['1092', '1094', '1095', '1096', '1097'] + hx('1099', '10B4')
eR = ['1180', '1182', '1183', '1184', '1185'] + hx('1186', '11A1')
dxL, dxR = (SC - HALF) - 9603.0, (SC + HALF) - 19356.0
for hs, dx in ((eL, dxL), (eR, dxR)):
    for h in hs: db[h].translate(dx, 0, 0)
for h, dx, f in (('1093', dxL, min), ('D4D', dxL, min), ('1181', dxR, max), ('117F', dxR, max)):
    move_end(db[h], dx, 0, lambda vs, f=f: f(vs, key=lambda v: v.x))
groups['ELEV_OUTRIGGER_LEFT'] = eL + ['1093', 'D4D']
groups['ELEV_OUTRIGGER_RIGHT'] = eR + ['1181', '117F']
TE = 7479.0 + 1500.0                         # load centre + half of 3.0 m trailer
set_dim('151F', (SC - HALF, 13244), (SC - HALF, 14444), (SC + HALF, 14444))      # 8300
set_dim('1510', (TE, 13244), (TE, 14444), (SC - HALF, 14444))                    # trailer edge -> jack

# ---------------- PLAN ----------------
CX, CY = 43515.0, 22382.0                    # slewing centre = centre of the 7000 radius circle
FX, RX = CX - 5140.0, CX + 3760.0
BY, TY = CY - 4150.0, CY + 4150.0
po = {  # name: (mat, jack circles, beams, current jack centre)
 'PLAN_OUTRIGGER_FRONT_1': ('3330', ['15B1', '15B2'], ['15BE', '15BD'], (37200.5, 18078.5), (FX, BY)),
 'PLAN_OUTRIGGER_FRONT_2': ('3331', ['15AF', '15B0'], ['15BA', '15B9'], (36851.0, 26669.5), (FX, TY)),
 'PLAN_OUTRIGGER_REAR_1':  ('332F', ['15B3', '15B4'], ['15BC', '15BB'], (47097.5, 18078.5), (RX, BY)),
 'PLAN_OUTRIGGER_REAR_2':  ('332E', ['15B5', '15B6'], ['15B8', '15B7'], (46736.0, 26669.5), (RX, TY)),
}
for name, (mat, circ, beams, (jx, jy), (tx, ty)) in po.items():
    dx, dy = tx - jx, ty - jy
    for h in [mat] + circ: db[h].translate(dx, dy, 0)
    outer = min if ty < CY else max
    for h in beams:
        db[h].translate(dx, 0, 0)
        move_end(db[h], 0, dy, lambda vs, f=outer: f(vs, key=lambda v: v.y))
    groups[name] = [mat] + circ + beams

# trailer (+ prime mover): put load centre (deck centre) right under the slewing centre -> R = 7000
plan_trailer = []
for e in msp:
    if e.dxf.layer != 'TRAILER': continue
    b = bbox.extents([e])
    if b.has_data and b.extmin.x > 22000 and b.extmax.y < 17500 and b.extmin.y > 13000:
        plan_trailer.append(e)
DECK_CX = (37207.0 + 47313.0) / 2
for e in plan_trailer: e.translate(CX - DECK_CX, (CY - 7000.0) - 15386.0, 0)
groups['PLAN_TRAILER'] = [e.dxf.handle for e in plan_trailer]
TRAILER_EDGE_Y = (CY - 7000.0) + 1500.0
set_dim('3334', (FX, 30686), (FX, TY), (RX, TY))                                  # 8900
set_dim('3343', (51219, TY), (RX, TY), (RX, BY))                                   # 8300
set_dim('3352', (51219, BY), (RX, BY), (RX + 0, TRAILER_EDGE_Y))                   # jack -> trailer

# ---------------- remaining groups ----------------
used = {h for v in groups.values() for h in v}
def region(pred):
    out = []
    for e in msp:
        if e.dxf.handle in used or e.dxftype() in ('DIMENSION', 'TEXT', 'MTEXT', 'LEADER'): continue
        b = bbox.extents([e])
        if b.has_data and pred(e, b): out.append(e.dxf.handle)
    return out
groups['ELEV_CRANE'] = region(lambda e, b: e.dxf.layer in ('CRANE', 'CRANE-DETAIL') and b.extmax.x < 25000 and b.extmin.y > 9000 and not (e.dxf.layer == 'CRANE' and b.extmax.x - b.extmin.x > 20000))
groups['ELEV_LOAD_TRAILER'] = region(lambda e, b: e.dxf.layer in ('TRAILER', 'LOAD-PDF') and b.extmax.x < 25000 and b.extmin.y > 9000)
groups['PLAN_CRANE'] = region(lambda e, b: e.dxf.layer in ('CRANE', 'CRANE-DETAIL') and b.extmin.x > 29000 and b.extmin.y > 16500 and b.extmax.y < 29000)
groups['PLAN_RADIUS_7000'] = region(lambda e, b: e.dxf.layer == 'RADIUS-PDF')
for name, hs in groups.items():
    g = d.groups.new(name, selectable=True)
    g.extend([db[h] for h in hs])
    print(name, len(hs))
print('elev gap', SC - HALF - TE, 'plan gap', BY - TRAILER_EDGE_Y, 'trailer dx', CX - DECK_CX)
d.saveas(dst)
