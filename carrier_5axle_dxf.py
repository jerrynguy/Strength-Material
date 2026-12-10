# usage: python carrier_5axle_dxf.py <in.dxf> <out.dxf> [carrier.json]
import sys, json, math, ezdxf
from ezdxf import bbox
from ezdxf.math import Vec3
src, dst = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src); db = d.entitydb; msp = d.modelspace()
G = {n: g for n, g in d.groups}
SC = db['152E'].dxf.defpoint3.x; EY = db['152E'].dxf.defpoint3.y
REAR_OR, FRONT_OR = 3760.0, 5140.0
ZJR, ZJF, ZMAT = 609.4, 453.1, 547.0          # ZAT rear/front jack x, mat top y (PDF pt)
s = (REAR_OR + FRONT_OR) / (ZJR - ZJF)
MAT_H = 255.0
def mp(x, y): return (SC - REAR_OR + (ZJR - x) * s, EY + MAT_H + (ZMAT - y) * s)

# 1) remove end-view carrier and the old jacks/beams (keep mats)
removed = 0
crane_keep, crane_del = [], []
for e in list(G['ELEV_CRANE']):
    b = bbox.extents([e])
    (crane_del if b.has_data and b.extmax.y < EY + 2500 else crane_keep).append(e)
G['ELEV_CRANE'].set_data(crane_keep)
for e in crane_del: msp.delete_entity(e); removed += 1
mats, kill_l = [], []
for gname, kill in (('ELEV_OUTRIGGER_LEFT', {'1092', '1093', '1094', '1095', '1096', '1097', 'D4D'}),
                    ('ELEV_OUTRIGGER_RIGHT', {'1180', '1181', '1182', '1183', '1184', '1185', '117F'})):
    for e in list(G[gname]):
        (kill_l if e.dxf.handle in kill else mats).append(e)
    d.groups.delete(gname)
for e in kill_l: msp.delete_entity(e); removed += 1
print('removed', removed, 's', round(s, 2))

# 2) new carrier (side view, 5 axles)
K = json.load(open(sys.argv[3] if len(sys.argv) > 3 else 'data/qay200_carrier_side_5axle.json'))
car = []
for k in K:
    att = {'layer': 'CRANE', 'lineweight': 35 if k['w'] > 0.5 else 13}
    for ch in k['chains']:
        xs = [x for x, y in ch]; ys = [y for x, y in ch]
        if max(ys) < 515.0 and min(xs) > 533 and max(xs) < 574: continue      # ZAT turntable plate (off-centre for QAY200)
        if max(xs) - min(xs) < 0.3 and abs(xs[0] - 553.6) < 0.5: continue        # ZAT slewing axis mark
        P = [mp(x, y) for x, y in ch]
        if len(P) == 2: car.append(msp.add_line(P[0], P[1], dxfattribs=att))
        else: car.append(msp.add_lwpolyline(P, dxfattribs=att))
deck = mp(0, 515.1)[1]                                     # ZAT chassis top line
print('carrier top under slewing ring', round(deck - EY))

# 3) superstructure + boom down onto the new carrier; hook/slings stay, rope shortens
sup_min = min(bbox.extents([e]).extmin.y for e in crane_keep)
DY = sup_min - deck
band = lambda b: b.extmin.x > SC - 8000 and b.extmax.x < SC - 5000
ropes = [e for e in crane_keep if e.dxftype() == 'LINE' and abs(e.dxf.start.x - e.dxf.end.x) < 1
         and abs(e.dxf.start.y - e.dxf.end.y) > 3000 and band(bbox.extents([e]))]
rope_bot = min(min(e.dxf.start.y, e.dxf.end.y) for e in ropes)
hang = [e for e in crane_keep if band(bbox.extents([e])) and bbox.extents([e]).extmax.y <= rope_bot + 60 and e not in ropes]
for e in crane_keep:
    if e in hang: continue
    if e in ropes:
        st, en = Vec3(e.dxf.start), Vec3(e.dxf.end)
        if st.y > en.y: e.dxf.start = st - Vec3(0, DY, 0)
        else: e.dxf.end = en - Vec3(0, DY, 0)
        continue
    e.translate(0, -DY, 0)
print('superstructure lowered', round(DY), 'ropes', len(ropes), 'hanging', len(hang))
# leader of the crane data box follows the superstructure
for e in msp.query('LEADER'):
    v = list(e.vertices)
    w = Vec3(v[-1])
    if abs(w.x - (SC + 3800)) < 50 and abs(w.y - (EY + 3800)) < 50:
        v = [Vec3(q) for q in v]; v[-1] = Vec3(w.x, w.y - DY, 0); e.set_vertices(v); print('leader moved')
# ground line long enough for the carrier
gl = db['150A']; gl.dxf.end = Vec3(max(gl.dxf.end.x, SC + 11500), gl.dxf.end.y, 0)
d.groups.new('ELEV_CARRIER').extend(car)
d.groups.new('ELEV_OUTRIGGER_MATS').extend(mats)

# 4) plan: 6 axles -> 5, at the side-view positions
CX = 43513.0
axle_x = sorted(SC - (mp(tx, 0)[0] - SC) for tx in [587.85, 557.35, 511.05, 480.45, 424.85])   # plan front is -x
axle_x = [CX + (x - SC) for x in axle_x]
PC = list(G['PLAN_CRANE'])
BB = {e.dxf.handle: bbox.extents([e]) for e in PC}
tires = [e for e in PC if e.dxftype() == 'LWPOLYLINE' and BB[e.dxf.handle].has_data
         and 1300 < BB[e.dxf.handle].size.x < 1450 and 400 < BB[e.dxf.handle].size.y < 500]
wheels = {}
for t_ in tires:
    tb = BB[t_.dxf.handle]
    inside = [e for e in PC if BB[e.dxf.handle].has_data and BB[e.dxf.handle].extmin.x >= tb.extmin.x - 1 and BB[e.dxf.handle].extmax.x <= tb.extmax.x + 1
              and BB[e.dxf.handle].extmin.y >= tb.extmin.y - 1 and BB[e.dxf.handle].extmax.y <= tb.extmax.y + 1
              and (BB[e.dxf.handle].size.x > 1300 or abs(BB[e.dxf.handle].center.x - tb.center.x) < 10)]
    wheels.setdefault(round(tb.center.x), []).extend(inside)
groups = [wheels[k] for k in sorted(wheels)]
print('plan axle groups', sorted(wheels), [len(L) for L in groups])
assert len(groups) == 6
for L, tx in zip(groups[:5], axle_x):   # front five keep their order, rearmost one goes
    dx = tx - bbox.extents(L).center.x
    for e in L: e.translate(dx, 0, 0)
G['PLAN_CRANE'].set_data([e for e in G['PLAN_CRANE'] if e not in groups[5]])
for e in groups[5]: msp.delete_entity(e)
print('new plan axles', [round(x) for x in axle_x])
for e in msp.query('MTEXT'):
    if 'LIFT OVER' in e.text:
        e.text = e.text.replace('centre 1240mm, to rear mat edge 490mm.', 'centre 1240mm,\\P    to rear mat edge 490mm.')
d.saveas(dst)
