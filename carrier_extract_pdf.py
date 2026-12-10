import sys
# usage: python carrier_extract_pdf.py <side-view crane PDF> <out.json>
import pymupdf as f, json, math
d = f.open(sys.argv[1]); p = d[0]; D = p.get_drawings()
def bez(p0, p1, p2, p3, n=10):
    return [((1-t)**3*p0.x + 3*(1-t)**2*t*p1.x + 3*(1-t)*t*t*p2.x + t**3*p3.x,
             (1-t)**3*p0.y + 3*(1-t)**2*t*p1.y + 3*(1-t)*t*t*p2.y + t**3*p3.y) for t in [i/n for i in range(n+1)]]
def chains(dr):
    out, cur = [], []
    def flush():
        nonlocal cur
        if len(cur) >= 2: out.append(cur)
        cur = []
    for it in dr['items']:
        k = it[0]
        if k == 'l': seg = [(it[1].x, it[1].y), (it[2].x, it[2].y)]
        elif k == 'c': seg = bez(it[1], it[2], it[3], it[4])
        elif k == 're':
            r = it[1]; seg = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1), (r.x0, r.y0)]
        elif k == 'qu':
            q = it[1]; seg = [(q.ul.x, q.ul.y), (q.ur.x, q.ur.y), (q.lr.x, q.lr.y), (q.ll.x, q.ll.y), (q.ul.x, q.ul.y)]
        else: continue
        if cur and abs(cur[-1][0] - seg[0][0]) < 1e-3 and abs(cur[-1][1] - seg[0][1]) < 1e-3: cur += seg[1:]
        else: flush(); cur = list(seg)
    flush(); return out
keep, why = [], {}
TX = [587.85, 557.35, 511.05, 480.45, 424.85]
for i, dr in enumerate(D):
    r = dr['rect']; w = dr.get('width') or 0
    if r.x1 < 370 or r.x0 > 640 or r.y1 < 470 or r.y0 > 552: continue
    if not (r.x0 >= 370 and r.x1 <= 612.5): continue                       # outside carrier / rear block
    if r.y0 < 485: continue                                                # boom, dims
    if r.y1 > 548.2 or r.y0 >= 546.9: continue                            # mats, ground, detail circle, leaders
    if r.x0 >= 455 and r.y1 <= 513.2: continue                            # superstructure
    single = len(dr['items']) == 1 and dr['items'][0][0] == 'l' and w <= 0.13
    if single:
        a, b = dr['items'][0][1], dr['items'][0][2]
        if any(abs(a.x - tx) < 0.6 and abs(b.x - tx) < 0.6 for tx in TX): continue       # axle centre marks
        if abs(a.y - 535.25) < 0.8 and abs(b.y - 535.25) < 0.8 and r.width > 20: continue
        if any(math.hypot(a.x - tx, a.y - 535.25) < 12.6 and math.hypot(b.x - tx, b.y - 535.25) < 12.6 for tx in TX): continue
    if w <= 0.13 and r.width < 0.3 and r.height > 15 and len(dr['items']) == 1: continue   # centre lines
    if w <= 0.13 and r.height < 0.3 and r.width > 100: continue           # axle centre line
    if dr.get('fill') is not None and dr.get('color') is None: continue
    keep.append(dict(i=i, w=round(w, 2), chains=chains(dr)))
json.dump(keep, open(sys.argv[2], 'w'))
print(len(keep))
