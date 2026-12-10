import math
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf import colors

OUT = "/home/user/Strength-Material/LIFTING_PLAN_HP_HEATER.dxf"

doc = ezdxf.new("R2010", setup=True)
doc.units = ezdxf.units.MM
msp = doc.modelspace()

K = 125  # sheet scale 1:125 on A3 (420 x 297)
W, H = 420 * K, 297 * K

layers = {
    "FRAME": 7, "TITLE": 7, "TEXT": 7, "DIM": 3, "CENTER": 1,
    "CRANE": 7, "CRANE-RED": 1, "OUTRIGGER": 30, "RADIUS": 7,
    "LOAD": 7, "SLING": 7, "TRAILER": 8, "HATCH": 8, "CHART": 5,
    "CHART-FILL": 151, "CHART-MARK": 1,
}
for n, c in layers.items():
    doc.layers.add(n, color=c)
doc.layers.get("CENTER").dxf.linetype = "CENTER"
doc.layers.get("RADIUS").dxf.linetype = "DASHED"
doc.layers.get("SLING").dxf.lineweight = 50
doc.header["$LTSCALE"] = 40
doc.header["$PSLTSCALE"] = 0

doc.styles.add("ARIAL", font="arial.ttf")
dim = doc.dimstyles.new("DIM125")
dim.dxf.dimtxsty = "ARIAL"
dim.dxf.dimscale = K
dim.dxf.dimtxt = 2.2
dim.dxf.dimasz = 2.0
dim.dxf.dimexe = 1.0
dim.dxf.dimexo = 1.0
dim.dxf.dimgap = 0.8
dim.dxf.dimtad = 1
dim.dxf.dimdec = 0
dim.dxf.dimclrd = 3
dim.dxf.dimclre = 3


def L(p1, p2, layer="CRANE", **kw):
    return msp.add_line(p1, p2, dxfattribs={"layer": layer, **kw})


def PL(pts, layer="CRANE", close=False, **kw):
    return msp.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer, **kw})


def RECT(x1, y1, x2, y2, layer="CRANE", **kw):
    return PL([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], layer, close=True, **kw)


def C(c, r, layer="CRANE", **kw):
    return msp.add_circle(c, r, dxfattribs={"layer": layer, **kw})


def A(c, r, a1, a2, layer="CRANE", **kw):
    return msp.add_arc(c, r, a1, a2, dxfattribs={"layer": layer, **kw})


def T(txt, p, h=2.5, layer="TEXT", align=TA.LEFT, **kw):
    t = msp.add_text(txt, height=h * K, dxfattribs={"layer": layer, "style": "ARIAL", **kw})
    t.set_placement(p, align=align)
    return t


def MT(txt, p, h=2.5, layer="TEXT", width=None):
    m = msp.add_mtext(txt, dxfattribs={"layer": layer, "style": "ARIAL", "char_height": h * K})
    m.dxf.insert = p
    m.dxf.attachment_point = 1
    if width:
        m.dxf.width = width
    return m


def DIMH(p1, p2, y, override=None, text="<>", location=None):
    d = msp.add_linear_dim(base=(p1[0], y), p1=p1, p2=p2, dimstyle="DIM125", text=text, location=location,
                           override=override or {}, dxfattribs={"layer": "DIM"})
    d.render()


def DIMV(p1, p2, x, text="<>"):
    d = msp.add_linear_dim(base=(x, p1[1]), p1=p1, p2=p2, angle=90, dimstyle="DIM125", text=text,
                           dxfattribs={"layer": "DIM"})
    d.render()


# ---------------------------------------------------------------- sheet frame
def px(x):  # image pixel -> sheet mm (x)
    return (x - 24) * W / 719


def py(y):  # image pixel -> sheet mm (y)
    return (515 - y) * H / 503


RECT(0, 0, W, H, "FRAME", lineweight=50)

# top header bar
hy1, hy2, hym = H - 27 * H / 503, H, H - 13.5 * H / 503
L((0, hy1), (W, hy1), "FRAME")
L((0, hym), (px(199), hym), "FRAME")
for x in (84, 199, 403):
    L((px(x), hy1), (px(x), H), "FRAME")
T("Item No.:", (px(28), hym + 0.3 * (H - hym)), 2.2)
T("Gross Weight:", (px(28), hy1 + 0.3 * (hym - hy1)), 2.2)
T("64.88 Tons", (px(88), hy1 + 0.3 * (hym - hy1)), 2.2)
T("Description:", (px(203), H - 9 * H / 503), 2.2)
T("HP HEATER", (px(310), H - 14 * H / 503), 2.4, align=TA.MIDDLE_CENTER)
T("11.0m x 2.386 x 2.5634m", (px(310), H - 21 * H / 503), 2.2, align=TA.MIDDLE_CENTER)
T("TRAILER ARRANGEMENT FOR TRANSPORTATION", ((px(403) + W) / 2, (hy1 + H) / 2), 2.8,
  align=TA.MIDDLE_CENTER)

# ---------------------------------------------------------------- title block
tx = [px(v) for v in (524.25, 538.75, 567, 646.25, 679.25, 711.25)] + [W]
tyv = [py(v) for v in (432, 440.5, 449.5, 458, 488, 496.75, 505.5, 515)]
X0, X1, X2, X3, X4, X5, X6 = tx
Y0, Y1, Y2, Y3, Y4, Y5, Y6, Y7 = tyv
RECT(X0, Y7, X6, Y0, "TITLE", lineweight=35)
for y in (Y1, Y2, Y3, Y4, Y5, Y6):
    L((X0, y), (X6, y), "TITLE")
for x in (X1, X2, X3, X4, X5):
    L((x, Y0), (x, Y3), "TITLE")
L((X3, Y3), (X3, Y4), "TITLE")
L((X2, Y4), (X2, Y7), "TITLE")
xs_sheet = px(707.5)
L((xs_sheet, Y6), (xs_sheet, Y7), "TITLE")


def cell(txt, xa, xb, ya, yb, h=2.0):
    T(txt, ((xa + xb) / 2, (ya + yb) / 2), h, layer="TITLE", align=TA.MIDDLE_CENTER)


rev = ["0", "10.4.2026", "Issued for review", "V.T", "H.Q", "N.D"]
hdr = ["REV", "DATE", "DESCRIPTION", "DRW", "CHK", "APP"]
for i, (a, b) in enumerate(zip(rev, hdr)):
    cell(a, tx[i], tx[i + 1], Y2, Y1)
    cell(b, tx[i], tx[i + 1], Y3, Y2)
T("CONTRACTOR", (X0 + 150, Y3 - 350), 1.2, layer="TITLE", align=TA.TOP_LEFT)
T("[LOGO]", ((X0 + X3) / 2, (Y3 + Y4) / 2 + 600), 3.0, layer="TITLE", align=TA.MIDDLE_CENTER)
T("VIETNAM GLOBAL TRANSPORT CORPORATION", ((X0 + X3) / 2, Y4 + 450), 2.0, layer="TITLE",
  align=TA.MIDDLE_CENTER)
T("CLIENT:", (X3 + 150, Y3 - 350), 1.8, layer="TITLE", align=TA.TOP_LEFT)
T("PROJECT", (X0 + 150, (Y4 + Y5) / 2), 1.9, layer="TITLE", align=TA.MIDDLE_LEFT)
T("TYPE", (X0 + 150, (Y5 + Y6) / 2), 1.9, layer="TITLE", align=TA.MIDDLE_LEFT)
T("SCALE", (X0 + 150, (Y6 + Y7) / 2), 1.9, layer="TITLE", align=TA.MIDDLE_LEFT)
cell("LIFTING PLAN", X2, X6, Y6, Y5, 2.0)
T("DRAWING No.", (X2 + 150, Y6 - 150), 1.0, layer="TITLE", align=TA.TOP_LEFT)
cell("LSP DWG LS2 GEN 01", X2, xs_sheet, Y7, Y6, 2.0)
T("SHEET", (xs_sheet + 150, Y6 - 150), 1.0, layer="TITLE", align=TA.TOP_LEFT)
cell("1 OF 1", xs_sheet, X6, Y7, Y6, 2.0)
# revision triangle mark
tcx, tcy = (X0 + X1) / 2, (Y1 + Y2) / 2
PL([(tcx - 450, tcy - 350), (tcx + 450, tcy - 350), (tcx, tcy + 450)], "CRANE-RED", close=True)

# ================================================================ PDF GEOMETRY
# Crane, trailer, prime mover, load and slings are taken from the vector PDF
# (AutoCAD plot) and placed at real size (mm).
import sys
import pymupdf

PDF = sys.argv[1]
page = pymupdf.open(PDF)[0]
DRAWINGS = page.get_drawings()
LW = {0.12: 5, 0.24: 9, 0.48: 18, 0.6: 20, 0.72: 25, 0.96: 35, 1.68: 50}


def bez(p0, p1, p2, p3, n=10):
    out = []
    for i in range(1, n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append((a * p0.x + b * p1.x + c * p2.x + d * p3.x, a * p0.y + b * p1.y + c * p2.y + d * p3.y))
    return out


def chains(path):
    """Split a PDF path into point chains (lists of (x, y) in PDF points)."""
    res, cur = [], []
    for it in path["items"]:
        kind = it[0]
        if kind == "qu":
            q = it[1]
            res.append([(q.ul.x, q.ul.y), (q.ur.x, q.ur.y), (q.lr.x, q.lr.y), (q.ll.x, q.ll.y), (q.ul.x, q.ul.y)])
            continue
        if kind == "re":
            r = it[1]
            res.append([(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1), (r.x0, r.y0)])
            continue
        start = it[1]
        if not cur or abs(cur[-1][0] - start.x) > 1e-3 or abs(cur[-1][1] - start.y) > 1e-3:
            if len(cur) > 1:
                res.append(cur)
            cur = [(start.x, start.y)]
        if kind == "l":
            cur.append((it[2].x, it[2].y))
        elif kind == "c":
            cur.extend(bez(*it[1:5]))
    if len(cur) > 1:
        if path.get("closePath"):
            cur.append(cur[0])
        res.append(cur)
    return res


def inside(r, box):
    x0, y0, x1, y1 = box
    return r.x0 >= x0 and r.x1 <= x1 and r.y0 >= y0 and r.y1 <= y1


def place(boxes, keep, xform, layer_of):
    n = 0
    for d in DRAWINGS:
        w = round(d.get("width") or 0, 2)
        r = d["rect"]
        if w == 0 or not any(inside(r, b) for b in boxes) or not keep(d, w, r):
            continue
        layer = layer_of(d, w, r)
        for ch in chains(d):
            pts = [xform(x, y) for x, y in ch]
            if len(pts) == 2:
                msp.add_line(pts[0], pts[1], dxfattribs={"layer": layer, "lineweight": LW.get(w, 13)})
            else:
                msp.add_lwpolyline(pts, dxfattribs={"layer": layer, "lineweight": LW.get(w, 13)})
            n += 1
    return n


doc.layers.add("CRANE-DETAIL", color=8)
doc.layers.add("LOAD-PDF", color=7)
doc.layers.get("TRAILER").color = 7

# ================================================================ ELEVATION
EX, EY = px(222.3), py(319.3)          # slewing centre on ground line (sheet mm)
SE = 7000 / (706.8 - 634.8)            # mm per PDF point (working radius 7000)
XC_PDF, YG_PDF = 634.8, 333.9          # crane centre line / ground line in the PDF


def xe(x, y):  # mirrored so the load sits on the left, as in the original sheet
    return (EX - (x - XC_PDF) * SE, EY + (YG_PDF - y) * SE)


def keep_e(d, w, r):
    if w == 0.12 and r.y1 < 310:                                   # 17700 dim + note leader
        return False
    if w == 0.12 and inside(r, (655, 280, 692, 334.5)) and r.width < 0.3 and r.height > 20:
        return False                                               # "350" extension lines
    if inside(r, (660, 284, 694, 295)):                            # "350" dimension line
        return False
    return True


def layer_e(d, w, r):
    if r.x0 >= 688:
        return "LOAD-PDF" if r.y1 < 323 else "TRAILER"
    return "CRANE-DETAIL" if w <= 0.24 else "CRANE"


n_e = place([(575, 120, 723, 334.0)], keep_e, xe, layer_e)
L((EX - 15000, EY), (EX + 7000, EY), "CRANE", lineweight=50)   # ground line

# label for slings (left of the mirrored load)
sy = EY + 4300
L((EX - 7000 - 720, sy), (EX - 11200, sy), "TEXT")
T("Round slings", (EX - 11300, sy), 3.2, align=TA.MIDDLE_RIGHT)

# crane data box with leader to the superstructure
bx1, by1 = EX + 5600, EY + 6000
bx2, by2 = EX + 12600, EY + 10600
RECT(bx1, by1, bx2, by2, "TEXT")
MT("XCMG QAY200\\PMain boom: 17.7m\\PCounterweight: 64T\\PWorking radius: 7.0m\\PCapacity: 78.0T",
   (bx1 + 200, by2 - 200), 3.0, width=6800)
msp.add_leader([(bx1 + 1000, by1), (bx1 + 1000, by1 - 600), (EX + 3800, EY + 3800)],
               dimstyle="DIM125", dxfattribs={"layer": "TEXT"})

# outrigger jacks in the PDF side view: x = 584.7 / 683.6 pt; trailer edge at 690.3 pt
jl, jr = xe(683.6, YG_PDF)[0], xe(584.7, YG_PDF)[0]
tr_edge = xe(690.3, YG_PDF)[0]
# dimension texts follow the original sheet (1200 / 8300); see note in README
DIMH((tr_edge, EY), (jl, EY), EY - 1200, text="1200", location=(tr_edge - 1100, EY - 1200 + 150))
DIMH((jl, EY), (jr, EY), EY - 1200, text="8300")
DIMH((EX - 7000, EY), (EX, EY), EY - 4200)

# ================================================================ PLAN VIEW
PX, PY = px(620), py(211.7)            # slewing centre (sheet mm)
SP = 7000 / (350.58 - 278.52)          # mm per PDF point (slew centre -> trailer centreline)
CX_PDF, CY_PDF = 278.52, 203.9


def xp(x, y):  # rotated 90 deg clockwise: counterweight right, trailer below, truck left
    dx, dy = x - CX_PDF, y - CY_PDF
    return (PX - dy * SP, PY - dx * SP)


def keep_p(d, w, r):
    if w in (0.12, 0.24) and inside(r, (204, 234, 223, 260)):       # "QAY200 R7M/78T" leader
        return False
    return True


def layer_p(d, w, r):
    pts = [(it[1].x, it[1].y) for it in d["items"] if it[0] in ("l", "c")]
    if w == 0.72 and pts and all(abs(math.hypot(x - CX_PDF, y - CY_PDF) - 72.06) < 2.5 for x, y in pts):
        return "RADIUS-PDF"
    if r.x0 >= 332:
        return "TRAILER"
    return "CRANE-DETAIL" if w <= 0.24 else "CRANE"


doc.layers.add("RADIUS-PDF", color=7)
n_p = place([(204, 128, 373, 312), (333, 258, 370, 378)], keep_p, xp, layer_p)

msp.add_leader([(PX - 5000, PY + 4900), (PX - 8200, PY + 8300), (PX - 13000, PY + 8300)],
               dimstyle="DIM125", dxfattribs={"layer": "TEXT"})
T("Working radius: 7.0m/78.0T", (PX - 13000, PY + 8450), 2.4)

# outrigger pad centres in the PDF plan: x 234.3 / 322.8, y 170.8 / 272.6
pa = xp(234.3, 272.6)   # front-left  -> after rotation: left / top
pb = xp(234.3, 170.8)   # rear-left   -> right / top
pc = xp(322.8, 170.8)   # rear-right  -> right / bottom
trailer_top = xp(340.38, 203.9)[1]
DIMH(pa, pb, PY + 8300, text="8900")
DIMV(pb, pc, PX + 7700, text="8300")
DIMV(pc, (pc[0], trailer_top), PX + 7700, text="1200")
print("elevation entities", n_e, "plan entities", n_p)
print("measured: elev jacks %.0f, trailer->jack %.0f, plan long %.0f, trans %.0f, pad->trailer %.0f" % (
    jr - jl, jl - tr_edge, pb[0] - pa[0], pb[1] - pc[1], pc[1] - trailer_top))

# ================================================================ LIFTING TABLE
lx1, lx2 = px(48), px(164)
ly = [py(v) for v in (377.5, 389, 400.5, 512)]
RECT(lx1, ly[3], lx2, ly[0], "TEXT")
L((lx1, ly[1]), (lx2, ly[1]), "TEXT")
L((lx1, ly[2]), (lx2, ly[2]), "TEXT")
T("Lifting: HP HEATER", ((lx1 + lx2) / 2, (ly[0] + ly[1]) / 2), 2.3, align=TA.MIDDLE_CENTER)
T("Mobile Crane QAY200", ((lx1 + lx2) / 2, (ly[1] + ly[2]) / 2), 2.3, align=TA.MIDDLE_CENTER)
cA, cB, cC, cD = lx1 + 450, lx1 + 4100, lx1 + 6900, lx1 + 7800
rows = [("Configuration", "", "", ""), ("Counterweight", "", "68", "T"), ("Main Boom", "", "17.7", "M"),
        None, None, None, ("Radius", "17.7", "17.7", "M"), ("Capacity", "78.0", "78.0", "T"), None,
        ("Total Load:", "", "67.0", "T"), None, None, ("% of Capacity", "89.89", "85.89", "%")]
yy = ly[2] - 650
STEP = 590
for r in rows:
    if r:
        T(r[0], (cA, yy), 1.7, align=TA.MIDDLE_LEFT)
        if r[1]:
            T(r[1], (cB, yy), 1.7, align=TA.MIDDLE_RIGHT)
        if r[2]:
            T(r[2], (cC, yy), 1.7, align=TA.MIDDLE_RIGHT)
        T(r[3], (cD, yy), 1.7, align=TA.MIDDLE_CENTER)
    yy -= STEP
def ry(i):
    return ly[2] - 650 - i * STEP
gx1, gx2 = lx1 + 4400, lx1 + 5700
for x in (gx1, gx2):
    L((x, ry(3) + 200), (x, ry(7) - 200), "TEXT")
    L((x, ry(12) + 300), (x, ry(12) - 300), "TEXT")
L((lx1 + 3400, ry(5) + 100), (lx1 + 7400, ry(5) + 100), "TEXT")
msp.add_leader([(lx1 + 3900, ry(4.6)), (lx1 + 3900, ry(3.2))], dimstyle="DIM125",
               dxfattribs={"layer": "TEXT"})
msp.add_leader([(lx1 + 6300, ry(3.2)), (lx1 + 6300, ry(4.6))], dimstyle="DIM125",
               dxfattribs={"layer": "TEXT"})
A(((gx1 + gx2) / 2, ry(3.9)), 380, 200, 120, "TEXT")


doc.set_modelspace_vport(height=H * 1.05, center=(W / 2, H / 2))
doc.saveas(OUT)
print("saved", OUT, "entities:", len(msp))
