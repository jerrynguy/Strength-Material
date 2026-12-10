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
T("76.0 Tons", (px(88), hy1 + 0.3 * (hym - hy1)), 2.2)
T("Description:", (px(203), H - 9 * H / 503), 2.2)
T("CARGO - 76.0T", (px(310), H - 14 * H / 503), 2.4, align=TA.MIDDLE_CENTER)
T("11.018m x 2.507m x 2.972m", (px(310), H - 21 * H / 503), 2.2, align=TA.MIDDLE_CENTER)
T("LIFTING PLAN - CARGO 76T ONTO 6-AXLE TRAILER (R = 6.0 m)", ((px(403) + W) / 2, (hy1 + H) / 2), 2.8,
  align=TA.MIDDLE_CENTER)

# ================================================================ PDF GEOMETRY
# Crane, trailer, prime mover, load and slings are taken from the vector PDF
# (AutoCAD plot) and placed at real size (mm).
import sys
import pymupdf

PDF = sys.argv[1]
page = pymupdf.open(PDF)[0]
DRAWINGS = page.get_drawings()

# ---------------------------------------------------------------- title block
# Copied 1:1 from the title block of the PDF (lines, texts, logo), anchored to the
# bottom-right corner of the frame. 1 PDF point = 25.4/72 mm on paper, x125.
ST = 25.4 / 72 * K
TB_R, TB_B = 1171.32, 821.72           # PDF: right / bottom edge of the title block
TB_BOX = pymupdf.Rect(805, 690, 1175, 825)


def xt(x, y):
    return (W - (TB_R - x) * ST, (TB_B - y) * ST)


doc.layers.add("TITLE-LABEL", color=3)
doc.styles.add("ARIALBD", font="arialbd.ttf")
VALUES = {"1", "11.04.2026", "Issued for review", "VIETNAM GLOBAL TRANSPORT CORPORATION",
          "LIFTING PLAN FOR HP HEATER ONTO TRAILER", "VGT - DWG - FR - C001"}
for dwg in DRAWINGS:
    r = dwg["rect"]
    if not TB_BOX.contains(r) or not (dwg.get("width") or 0):
        continue
    for it in dwg["items"]:
        if it[0] != "l":
            continue
        a_, b_ = it[1], it[2]
        if r.width < 20 and r.height < 15 and r.x1 < 830:            # revision triangle
            layer = "CRANE-RED"
        elif abs(a_.y - b_.y) < 0.05 and abs(a_.x - b_.x) < 45 and a_.y > 730:   # underlines
            layer = "TITLE-LABEL"
        else:
            layer = "TITLE"
        msp.add_line(xt(a_.x, a_.y), xt(b_.x, b_.y),
                     dxfattribs={"layer": layer, "lineweight": 35 if dwg["width"] > 0.5 else 18})
for blk in page.get_text("dict")["blocks"]:
    for ln in blk.get("lines", []):
        for sp in ln["spans"]:
            if not TB_BOX.contains(pymupdf.Rect(sp["bbox"])) or not sp["text"].strip():
                continue
            txt = sp["text"].strip()
            t = msp.add_text(txt, height=sp["size"] * 0.716 * ST, dxfattribs={
                "layer": "TITLE" if txt in VALUES else "TITLE-LABEL",
                "style": "ARIALBD" if "Bold" in sp["font"] else "ARIAL"})
            t.set_placement(xt(*sp["origin"]), align=TA.LEFT)
# logo (raster, file VGT_logo.png must stay next to the DXF)
logo_def = doc.add_image_def(filename="VGT_logo.png", size_in_pixel=(348, 131))
lx0, ly0 = xt(893.0, 759.1)
lx1_, ly1_ = xt(955.7, 735.4)
msp.add_image(logo_def, insert=(lx0, ly0), size_in_units=(lx1_ - lx0, ly1_ - ly0),
              dxfattribs={"layer": "TITLE"})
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


# ================================================================ SCHEME DATA (R = 6.0 m, lift over rear)
R_WORK = 6000
CARGO, HOOK_W, SLING_W, SHACKLE_W = 76.0, 2.555, 0.10, 0.10
TOTAL = CARGO + HOOK_W + SLING_W + SHACKLE_W          # 78.755 t
CAP = 89.0                                            # chart 64t / 8.3 m / boom 17.7 m / R 6 m
UTIL = TOTAL / CAP * 100
SLING_CAP = 40 * 1.4 * 2                              # 2 x 40T webbing, basket factor 1.4
SLING_UTIL = (CARGO + SHACKLE_W) / SLING_CAP * 100
TANK_L, TANK_W, TANK_H = 11018, 2507, 2972
TR = TANK_W / 2                                       # shell radius (cylindrical tank assumed)
SADDLE_H = TANK_H - TANK_W                            # 465 mm
REAR_OR, FRONT_OR, HALF_LAT = 3760, 5140, 4150        # XCMG working-area diagram
MAT_R = (1000, 3000)                                  # rear mats: along crane axis x lateral
MAT_F = (1500, 1500)
TRAILER_HALF = 1500
doc.layers.add("MAT", color=30)
doc.layers.add("NOTES", color=7)


def rot(pt, c, a):
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = pt[0] - c[0], pt[1] - c[1]
    return (c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca)


def seg(pt, a, b):
    """distance from pt to line a-b and position t (0..1) along it"""
    vx, vy = b[0] - a[0], b[1] - a[1]
    L2 = vx * vx + vy * vy
    t = ((pt[0] - a[0]) * vx + (pt[1] - a[1]) * vy) / L2
    qx, qy = a[0] + t * vx, a[1] + t * vy
    return math.hypot(pt[0] - qx, pt[1] - qy), t


def emit(d, w, layer, xform):
    for ch in chains(d):
        pts = [xform(x, y) for x, y in ch]
        if len(pts) == 2:
            msp.add_line(pts[0], pts[1], dxfattribs={"layer": layer, "lineweight": LW.get(w, 13)})
        else:
            msp.add_lwpolyline(pts, dxfattribs={"layer": layer, "lineweight": LW.get(w, 13)})


def all_pts(d):
    return [p for ch in chains(d) for p in ch]


# ================================================================ ELEVATION (side view, load on the left)
EX, EY = px(222.3), py(319.3)
SE = 7000 / (706.8 - 634.8)
XC_PDF, YG_PDF = 634.8, 333.9


def xe(x, y):
    return (EX - (x - XC_PDF) * SE, EY + (YG_PDF - y) * SE)


def e(x, y):  # local elevation coords (mm): x>0 towards crane front, y up
    return (EX + x, EY + y)


FOOT, CYL_B, CYL_T, SHEAVE = (598.74, 288.62), (639.90, 300.86), (664.50, 207.74), (706.74, 141.38)
LB = math.hypot(SHEAVE[0] - FOOT[0], SHEAVE[1] - FOOT[1])
nsx = XC_PDF + R_WORK / SE
nsy = FOOT[1] - math.sqrt(LB ** 2 - (nsx - FOOT[0]) ** 2)
DA = math.atan2(nsy - FOOT[1], nsx - FOOT[0]) - math.atan2(SHEAVE[1] - FOOT[1], SHEAVE[0] - FOOT[0])
CYL_T2 = rot(CYL_T, FOOT, DA)
CA = math.atan2(CYL_T2[1] - CYL_B[1], CYL_T2[0] - CYL_B[0]) - math.atan2(CYL_T[1] - CYL_B[1], CYL_T[0] - CYL_B[0])
CS = math.hypot(CYL_T2[0] - CYL_B[0], CYL_T2[1] - CYL_B[1]) / math.hypot(CYL_T[0] - CYL_B[0], CYL_T[1] - CYL_B[1])
BOOM_ANGLE = math.degrees(math.atan2(FOOT[1] - nsy, nsx - FOOT[0]))


def x_cyl(x, y):
    p_ = rot((x, y), CYL_B, CA)
    return xe(CYL_B[0] + (p_[0] - CYL_B[0]) * CS, CYL_B[1] + (p_[1] - CYL_B[1]) * CS)


def x_boom(x, y):
    return xe(*rot((x, y), FOOT, DA))


# trailer (PDF end view) moved from R7 to R6
TSH = -(7000 - R_WORK) / SE
trailer_paths = [d for d in DRAWINGS if (d.get("width") or 0) > 0 and inside(d["rect"], (691.0, 319, 724, 334.05))
                 and not (d["rect"].width < 0.3 and d["rect"].height > 20)
                 and not (d["rect"].height < 0.05 and d["rect"].width > 25 and d["rect"].y0 > 333.5)]
deck_y = min(d["rect"].y0 for d in trailer_paths if d["rect"].width > 20)
DECK_H = (YG_PDF - deck_y) * SE
for d in trailer_paths:
    emit(d, round(d["width"], 2), "TRAILER", lambda x, y: xe(x + TSH, y))

HC = DECK_H + SADDLE_H + TR                 # shell centre height
HH = HC + 2 * TR                            # hook point height (sling legs 60 deg included)
hook_old = (706.86, 271.3)
hook_new_pdf = (nsx, YG_PDF - HH / SE)
HDX, HDY = hook_new_pdf[0] - hook_old[0], hook_new_pdf[1] - hook_old[1]

n_boom = n_cyl = n_sup = n_hook = 0
for d in DRAWINGS:
    w = round(d.get("width") or 0, 2)
    r = d["rect"]
    if w == 0 or not inside(r, (575, 120, 723, 306.2)):
        continue
    if w == 0.12 and r.y1 < 310:
        continue                                                   # dims / leader
    if 703 < r.x0 and r.x1 < 711 and r.height > 50 and r.width < 0.5:
        continue                                                   # hoist rope (redrawn)
    if inside(r, (698, 250, 716, 273.5)):
        emit(d, w, "CRANE", lambda x, y: xe(x + HDX, y + HDY)); n_hook += 1
        continue
    if r.x0 >= 686 and r.y0 >= 271:
        continue                                                   # old load + slings
    pts = all_pts(d)
    if pts and all(seg(q, CYL_B, CYL_T)[0] < 6.0 and -0.1 < seg(q, CYL_B, CYL_T)[1] < 1.05 for q in pts):
        emit(d, w, "CRANE", x_cyl); n_cyl += 1
        continue
    def in_boom(q, wide):
        dist, t = seg(q, FOOT, SHEAVE)
        lim = (14.5 if wide else 9.5) if t * LB < 165 else 18.0
        return t * LB > -6 and t < 1.14 and dist < lim
    far = pts and max(seg(q, FOOT, SHEAVE)[1] for q in pts) * LB > 25
    if pts and (all(in_boom(q, False) for q in pts) or (far and all(in_boom(q, True) for q in pts))):
        emit(d, w, "CRANE", x_boom); n_boom += 1
        continue
    emit(d, w, "CRANE" if w > 0.24 else "CRANE-DETAIL", xe); n_sup += 1
SUP_BASE = (YG_PDF - 306.2) * SE

# hoist rope
sheave_s = xe(nsx, nsy)
hook_top = xe(nsx, 256.64 + HDY)
for dx in (-2.82 * SE, 2.82 * SE):
    L((sheave_s[0] + dx, sheave_s[1]), (sheave_s[0] + dx, hook_top[1]), "CRANE", lineweight=25)

# --- carrier, side view (XCMG QAY200 dimensions)
REAR_END, FRONT_END = -4030, 9740
AXLES = [-1320, 330, 2830, 4480, 7130]          # 2610/2650/1650/2500/1650/2710
TIRE = 725
bot = [e(REAR_END, 1150)]
for ax in AXLES:
    a0 = math.degrees(math.asin((1150 - TIRE) / 860))
    for i in range(13):
        ang = math.radians(180 - a0 - (180 - 2 * a0) * i / 12)
        bot.append(e(ax + 860 * math.cos(ang), TIRE + 860 * math.sin(ang)))
bot += [e(FRONT_END, 1150), e(FRONT_END, 2050), e(REAR_END, 2050)]
PL(bot, "CRANE", close=True, lineweight=35)
for ax in AXLES:
    C(e(ax, TIRE), TIRE, "CRANE", lineweight=35)
    C(e(ax, TIRE), 470, "CRANE")
    C(e(ax, TIRE), 170, "CRANE")
PL([e(7650, 2050), e(7650, 3150), e(9150, 3150), e(9740, 2600), e(9740, 2050)], "CRANE", close=True, lineweight=35)
RECT(*e(7800, 2450), *e(8900, 3000), "CRANE")
PL([e(9050, 3000), e(9550, 2560), e(9550, 2450), e(9050, 2450)], "CRANE", close=True)
RECT(*e(-2300, 2050), *e(2300, 2420), "CRANE")
RECT(*e(-1750, 2420), *e(1750, SUP_BASE), "CRANE")
for x0, x1 in ((-3850, -2700), (-2500, -1950), (5700, 6500), (3200, 3900)):
    RECT(*e(x0, 1300), *e(x1, 1900), "CRANE-DETAIL")
RECT(*e(REAR_END, 1350), *e(REAR_END + 150, 1650), "CRANE-RED")
L(e(0, -300), e(0, SUP_BASE + 600), "CENTER")
for xo, (ml, _mw) in ((-REAR_OR, MAT_R), (FRONT_OR, MAT_F)):
    RECT(*e(xo - 450, 1250), *e(xo + 450, 1850), "OUTRIGGER", lineweight=35)
    RECT(*e(xo - 160, 400), *e(xo + 160, 1850), "OUTRIGGER", lineweight=35)
    PL([e(xo - 350, 200), e(xo + 350, 200), e(xo + 250, 400), e(xo - 250, 400)], "OUTRIGGER", close=True)
    RECT(*e(xo - ml / 2, 0), *e(xo + ml / 2, 200), "MAT", lineweight=35)
    hm = msp.add_hatch(dxfattribs={"layer": "MAT"})
    hm.set_pattern_fill("ANSI31", scale=15)
    hm.paths.add_polyline_path([e(xo - ml / 2, 0), e(xo + ml / 2, 0), e(xo + ml / 2, 200), e(xo - ml / 2, 200)], is_closed=True)
L(e(-12500, 0), e(11000, 0), "CRANE", lineweight=50)

# --- cargo (end view) on the trailer, slings
TX = -R_WORK
saddle = [(-1000, SADDLE_H + TR - math.sqrt(TR ** 2 - 1000 ** 2)), (-1150, 150), (-1150, 0), (1150, 0), (1150, 150),
          (1000, SADDLE_H + TR - math.sqrt(TR ** 2 - 1000 ** 2))]
PL([e(TX + sx, DECK_H + sy) for sx, sy in saddle], "LOAD", lineweight=35)
C(e(TX, HC), TR, "LOAD", lineweight=50)
L(e(TX - TR - 300, HC), e(TX + TR + 300, HC), "CENTER")
L(e(TX, DECK_H - 300), e(TX, HH + 300), "CENTER")
hook_pt = e(TX, HH)
alpha = math.asin(TR / (HH - HC))
for s_ in (-1, 1):
    L(hook_pt, e(TX + s_ * TR * math.cos(alpha), HC + TR * math.sin(alpha)), "SLING")
A(e(TX, HC), TR + 40, 180 - math.degrees(alpha), 360 + math.degrees(alpha), "SLING")

# labels
L(e(TX - 900, HC + 1700), (700, EY + HC + 1700), "TEXT")
T("Webbing slings 2 x 40T", (700, EY + HC + 1700 + 150), 2.4, align=TA.BOTTOM_LEFT)
T("(basket hitch, 60°)", (700, EY + HC + 1700 - 150), 2.0, align=TA.TOP_LEFT)
T("6-AXLE TRAILER", (EX + TX - 1800, EY + 500), 2.0, align=TA.MIDDLE_RIGHT)
msp.add_leader([e(-REAR_OR + 600, 600), e(-REAR_OR + 1700, -1800 + 2500), e(-REAR_OR + 2600, 700)],
               dimstyle="DIM125", dxfattribs={"layer": "TEXT"}) if False else None
T("REAR", e(REAR_END + 300, 2300), 1.8, align=TA.BOTTOM_LEFT)
T("FRONT", e(FRONT_END - 300, 3350), 1.8, align=TA.BOTTOM_RIGHT)

# crane data box
bx1, by1 = EX + 6000, EY + 6500
bx2, by2 = EX + 13000, EY + 11800
RECT(bx1, by1, bx2, by2, "TEXT")
MT("XCMG QAY200\\PMain boom: 17.7m\\PCounterweight: 64T\\PWorking radius: 6.0m\\PCapacity: %.1fT\\PLift over rear - no slewing" % CAP,
   (bx1 + 200, by2 - 200), 2.8, width=6800)
msp.add_leader([(bx1 + 900, by1), (bx1 + 900, by1 - 500), (EX + 3900, EY + 3700)],
               dimstyle="DIM125", dxfattribs={"layer": "TEXT"})

# dimensions (measured from geometry)
mat_edge = -(REAR_OR + MAT_R[0] / 2)
tr_edge = -(R_WORK - TRAILER_HALF)
DIMH(e(TX, 0), e(0, 0), EY - 3700)
DIMH(e(-REAR_OR, 0), e(0, 0), EY - 2000)
DIMH(e(-REAR_OR, 0), e(FRONT_OR, 0), EY - 2850)
DIMH(e(tr_edge, 0), e(mat_edge, 0), EY - 1000, location=(EX + mat_edge + 900, EY - 1000 + 150))
d_hook = msp.add_linear_dim(base=(EX + TX - 2600, EY), p1=e(TX - TR, 0), p2=hook_pt, angle=90, dimstyle="DIM125", text="HOOK <>",
                            dxfattribs={"layer": "DIM"})
d_hook.render()

# ================================================================ PLAN VIEW (built with the crane axis horizontal, then turned 90 deg)
PX, PY = px(620), py(211.7)
SP = 7000 / (350.58 - 278.52)
CX_PDF, CY_PDF = 278.52, 203.9
KA = 8900 / ((272.6 - 170.8) * SP)
CA0 = -REAR_OR - KA * (170.8 - CY_PDF) * SP
KB = (2 * HALF_LAT) / ((322.8 - 234.3) * SP)


def p_aff(x, y):   # carrier: corrected to 8900 x 8300, slew centre 3760 from rear outriggers
    a = KA * (y - CY_PDF) * SP + CA0
    b = KB * (x - CX_PDF) * SP
    return (PX - a, PY - b)


def p_rig(x, y):
    return (PX - (y - CY_PDF) * SP, PY - (x - CX_PDF) * SP)


def p_r180(x, y):  # superstructure turned 180 deg: counterweight over the front
    return (PX + (y - CY_PDF) * SP, PY + (x - CX_PDF) * SP)


_plan_start = len(msp)
n_pl = 0
for d in DRAWINGS:
    w = round(d.get("width") or 0, 2)
    r = d["rect"]
    if w == 0 or not inside(r, (204, 128, 332, 312)):
        continue
    if w in (0.12, 0.24) and inside(r, (204, 234, 223, 260)):
        continue                                                   # leader
    pts = [(it[1].x, it[1].y) for it in d["items"] if it[0] in ("l", "c")]
    if w == 0.72 and pts and all(abs(math.hypot(x - CX_PDF, y - CY_PDF) - 72.06) < 2.5 for x, y in pts):
        continue                                                   # old R7 circle
    if 14 < r.width < 17 and abs(r.width - r.height) < 1.2:
        continue                                                   # old square mats
    if w == 0.12 and (r.height > 60 or r.width > 60):
        continue                                                   # boom outline / centre lines (travel)
    if w == 0.12 and inside(r, (258, 158, 299, 165)) and r.height < 0.5:
        continue
    if w == 0.12 and inside(r, (258, 286, 299, 312)):
        continue
    if inside(r, (264, 189, 293, 218)):
        emit(d, w, "CRANE-RED" if w <= 0.12 else "CRANE", p_rig)    # slewing ring
    elif inside(r, (244, 145, 313, 174.2)):
        emit(d, w, "CRANE", p_r180)                                 # counterweight
    else:
        emit(d, w, "CRANE" if w > 0.24 else "CRANE-DETAIL", p_aff)
    n_pl += 1

# trailer + prime mover, turned so the trailer stands crosswise behind the crane
LC_PDF = (350.58, 211.76)


def p_tr(x, y):
    return (PX + R_WORK - (x - LC_PDF[0]) * SP, PY - (y - LC_PDF[1]) * SP)


for d in DRAWINGS:
    w = round(d.get("width") or 0, 2)
    r = d["rect"]
    if w == 0 or not (inside(r, (332, 150, 373, 272)) or inside(r, (333, 258, 370, 378))):
        continue
    if w == 0.6 and inside(r, (332, 150, 373, 272)):
        continue                                                   # old cargo
    emit(d, w, "TRAILER", p_tr)

# mats (new)
for xo, (ml, mw) in ((REAR_OR, MAT_R), (-FRONT_OR, MAT_F)):
    for s_ in (-1, 1):
        cx_, cy_ = PX + xo, PY + s_ * HALF_LAT
        RECT(cx_ - ml / 2, cy_ - mw / 2, cx_ + ml / 2, cy_ + mw / 2, "MAT", lineweight=35)
        hm = msp.add_hatch(dxfattribs={"layer": "MAT"})
        hm.set_pattern_fill("ANSI31", scale=40)
        hm.paths.add_polyline_path([(cx_ - ml / 2, cy_ - mw / 2), (cx_ + ml / 2, cy_ - mw / 2),
                                    (cx_ + ml / 2, cy_ + mw / 2), (cx_ - ml / 2, cy_ + mw / 2)], is_closed=True)

# boom over the rear
foot_off = (CX_PDF - 0) * 0 + (XC_PDF - FOOT[0]) * SE            # foot is on the counterweight side
PL([(PX - foot_off, PY - 650), (PX + R_WORK, PY - 400), (PX + R_WORK, PY + 400), (PX - foot_off, PY + 650)],
   "CRANE", close=True, lineweight=35)
for f in (0.38, 0.66):
    xx = PX - foot_off + f * (R_WORK + foot_off)
    hw = 650 - 250 * f
    L((xx, PY - hw - 100), (xx, PY + hw + 100), "CRANE")
RECT(PX + R_WORK - 500, PY - 550, PX + R_WORK + 450, PY + 550, "CRANE")
C((PX + R_WORK, PY), 350, "CRANE-RED")

# cargo on trailer
lx_c, ly_c = PX + R_WORK, PY
cap_pts = [(lx_c - TR, ly_c - TANK_L / 2 + TR, 0, 0, 0), (lx_c + TR, ly_c - TANK_L / 2 + TR, 0, 0, 0),
           (lx_c + TR, ly_c + TANK_L / 2 - TR, 0, 0, 0), (lx_c - TR, ly_c + TANK_L / 2 - TR, 0, 0, 0)]
cp = msp.add_lwpolyline([(lx_c - TR, ly_c - TANK_L / 2 + TR, 0, 0, 0), (lx_c - TR, ly_c + TANK_L / 2 - TR, 0, 0, -1),
                         (lx_c + TR, ly_c + TANK_L / 2 - TR, 0, 0, 0), (lx_c + TR, ly_c - TANK_L / 2 + TR, 0, 0, -1)],
                        format="xyseb", close=True, dxfattribs={"layer": "LOAD", "lineweight": 50})
L((lx_c, ly_c - TANK_L / 2 - 400), (lx_c, ly_c + TANK_L / 2 + 400), "CENTER")
L((lx_c - TR - 400, ly_c), (lx_c + TR + 400, ly_c), "CENTER")
for s_ in (-1, 1):
    ys = ly_c + s_ * 2750
    RECT(lx_c - TR - 60, ys - 150, lx_c + TR + 60, ys + 150, "SLING", lineweight=50)
    L((lx_c, ly_c), (lx_c, ys), "SLING")

C((PX, PY), R_WORK, "RADIUS")

# turn the whole plan 90 deg clockwise about the slew centre:
# crane front up, rear (boom) down, trailer + prime mover horizontal below the crane
from ezdxf.math import Matrix44
_m = Matrix44.chain(Matrix44.translate(-PX, -PY, 0), Matrix44.z_rotate(-math.pi / 2), Matrix44.translate(PX, PY, 0))
for _ent in list(msp)[_plan_start:]:
    _ent.transform(_m)
ly_c = PY - R_WORK                                   # cargo centre after the turn

c45 = R_WORK * math.cos(math.radians(45))
msp.add_leader([(PX - c45, PY + c45), (PX - 8000, PY + 7600), (PX - 14000, PY + 7600)],
               dimstyle="DIM125", dxfattribs={"layer": "TEXT"})
T("Working radius: 6.0m / %.1fT" % CAP, (PX - 14000, PY + 7750), 2.4)
T("CARGO 11.018 x 2.507 x 2.972 m - 76T", (PX, ly_c - 2200), 2.0, align=TA.TOP_CENTER)
T("6-AXLE TRAILER", (PX, ly_c - 3100), 2.0, align=TA.TOP_CENTER)
T("FRONT", (PX - 2000, PY + 7500), 1.8, align=TA.MIDDLE_RIGHT)
T("REAR", (PX - 2000, PY - 3000), 1.8, align=TA.MIDDLE_RIGHT)
T("MAT 1.0 x 3.0 m", (PX + HALF_LAT, PY - REAR_OR + MAT_R[0] / 2 + 200), 1.6, align=TA.BOTTOM_CENTER)
T("MAT 1.5 x 1.5 m", (PX + HALF_LAT, PY + FRONT_OR + MAT_F[1] / 2 + 200), 1.6, align=TA.BOTTOM_CENTER)

# plan dimensions (measured)
DIMV((PX - HALF_LAT, PY + FRONT_OR), (PX - HALF_LAT, PY - REAR_OR), PX - 6700)
DIMH((PX - HALF_LAT, PY + FRONT_OR), (PX + HALF_LAT, PY + FRONT_OR), PY + 9300)
DIMV((PX + HALF_LAT + 1600, PY), (PX + HALF_LAT, PY - REAR_OR), PX + 6200)
DIMV((PX + HALF_LAT + 1600, PY), (PX + TANK_L / 2 + 300, ly_c), PX + 7200)
msp.add_linear_dim(base=(PX + 2300, PY), p1=(PX + 2650, PY - REAR_OR - MAT_R[0] / 2),
                   p2=(PX + 2650, PY - R_WORK + TRAILER_HALF), angle=90, dimstyle="DIM125",
                   location=(PX + 1500, PY - REAR_OR - MAT_R[0] / 2 - 120),
                   dxfattribs={"layer": "DIM"}).render()
L((PX + 1600, PY), (PX + HALF_LAT + 1700, PY), "CENTER")

# ================================================================ LIFTING TABLE (left)
lx1, lx2 = px(48), px(164)
ly = [py(v) for v in (377.5, 389, 400.5, 512)]
RECT(lx1, ly[3], lx2, ly[0], "TEXT")
L((lx1, ly[1]), (lx2, ly[1]), "TEXT")
L((lx1, ly[2]), (lx2, ly[2]), "TEXT")
T("Lifting: CARGO 76T", ((lx1 + lx2) / 2, (ly[0] + ly[1]) / 2), 2.3, align=TA.MIDDLE_CENTER)
T("Mobile Crane QAY200", ((lx1 + lx2) / 2, (ly[1] + ly[2]) / 2), 2.3, align=TA.MIDDLE_CENTER)
cA, cB, cC, cD = lx1 + 450, lx1 + 4100, lx1 + 6900, lx1 + 7800
rows = [("Configuration", "", "", ""), ("Counterweight", "", "64", "T"), ("Main Boom", "", "17.7", "M"),
        None, None, None, ("Radius", "6.0", "6.0", "M"), ("Capacity", "%.1f" % CAP, "%.1f" % CAP, "T"), None,
        ("Total Load:", "", "%.2f" % TOTAL, "T"), None, None, ("% of Capacity", "%.1f" % UTIL, "%.1f" % UTIL, "%")]
STEP = 590
yy = ly[2] - 650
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


T("PICK", (lx1 + 3700, ry(3.6)), 1.5, align=TA.MIDDLE_RIGHT)
T("SET", (lx1 + 6600, ry(3.6)), 1.5, align=TA.MIDDLE_RIGHT)
for x in (lx1 + 4400, lx1 + 5700):
    L((x, ry(3) + 200), (x, ry(7) - 200), "TEXT")
    L((x, ry(12) + 300), (x, ry(12) - 300), "TEXT")
L((lx1 + 3400, ry(5) + 100), (lx1 + 7400, ry(5) + 100), "TEXT")
T("no slew", (lx1 + 5050, ry(4.2)), 1.4, align=TA.MIDDLE_CENTER)

# ================================================================ LOAD CALCULATION + NOTES (free area)
cx0, cx1, cx2, cx3 = 11600, 20600, 22100, 24800
rows_c = [("CRANE LIFTING CAPACITY & LOAD CALCULATION", None, None),
          ("Cargo weight", "T", "%.2f" % CARGO), ("Hook block 180t", "T", "%.2f" % HOOK_W),
          ("Webbing slings", "T", "%.2f" % SLING_W), ("Shackles / accessories", "T", "%.2f" % SHACKLE_W),
          ("Total lifting weight", "T", "%.2f" % TOTAL),
          ("Boom / counterweight / outriggers", "", "17.7m / 64t / 8.9x8.3m"),
          ("Working radius (pick = set)", "m", "6.0"),
          ("Crane capacity (chart 64t, 8.3m)", "T", "%.1f" % CAP),
          ("Crane utilization (limit 90%)", "%", "%.1f" % UTIL),
          ("Slings 2 x 40T x 1.4 (basket)", "T", "%.0f" % SLING_CAP),
          ("Sling utilization (%.1fT)" % (CARGO + SHACKLE_W), "%", "%.1f" % SLING_UTIL)]
rh_ = 680
ytop = 9300
for i, (a_, u_, v_) in enumerate(rows_c):
    y0_, y1_ = ytop - (i + 1) * rh_, ytop - i * rh_
    if u_ is None:
        RECT(cx0, y0_, cx3, y1_, "TEXT")
        T(a_, ((cx0 + cx3) / 2, (y0_ + y1_) / 2), 1.9, align=TA.MIDDLE_CENTER)
        continue
    RECT(cx0, y0_, cx1, y1_, "TEXT"); RECT(cx1, y0_, cx2, y1_, "TEXT"); RECT(cx2, y0_, cx3, y1_, "TEXT")
    bold = i in (5, 9)
    T(a_, (cx0 + 200, (y0_ + y1_) / 2), 1.6, align=TA.MIDDLE_LEFT, style="ARIALBD" if bold else "ARIAL")
    T(u_, ((cx1 + cx2) / 2, (y0_ + y1_) / 2), 1.6, align=TA.MIDDLE_CENTER)
    T(v_, ((cx2 + cx3) / 2, (y0_ + y1_) / 2), 1.6 if len(v_) < 12 else 1.2, align=TA.MIDDLE_CENTER,
      style="ARIALBD" if bold else "ARIAL")

MT("\\LNOTES:\\l\\P"
   "1. Lift over the rear, NO SLEWING: lift cargo 300 mm, hold and check;\\P"
   "    raise above trailer deck + 300 mm; trailer reverses under the load; lower and secure.\\P"
   "2. Outriggers fully extended 8.9 x 8.3 m, counterweight 64 t.\\P"
   "3. Rear mats 1.0 x 3.0 m laid crosswise; check ground bearing under all mats.\\P"
   "4. Clearance rear mat - trailer only 240 mm (trailer width 3.0 m): signalman required.\\P"
   "5. Confirm 3760 mm (slew centre - rear outriggers) with the crane owner.\\P"
   "6. LMI set: boom 17.7 m, counterweight 64 t, outrigger 8.3 m, radius 6.0 m.\\P"
   "7. Check overhead lines and underground services at the junction.",
   (25300, 9300), 1.7, layer="NOTES", width=10800)

print("boom angle %.1f deg, deck %.0f mm, hook pt %.0f mm, boom/cyl/sup/hook paths %d/%d/%d/%d, plan %d" % (
    BOOM_ANGLE, DECK_H, HH, n_boom, n_cyl, n_sup, n_hook, n_pl))
print("total %.3f t, util %.2f %%, sling util %.1f %%" % (TOTAL, UTIL, SLING_UTIL))

doc.set_modelspace_vport(height=H * 1.05, center=(W / 2, H / 2))
doc.saveas(OUT)
print("saved", OUT, "entities:", len(msp))
