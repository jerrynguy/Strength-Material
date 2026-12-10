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


def DIMH(p1, p2, y, override=None):
    d = msp.add_linear_dim(base=(p1[0], y), p1=p1, p2=p2, dimstyle="DIM125",
                           override=override or {}, dxfattribs={"layer": "DIM"})
    d.render()


def DIMV(p1, p2, x):
    d = msp.add_linear_dim(base=(x, p1[1]), p1=p1, p2=p2, angle=90, dimstyle="DIM125",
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

# ================================================================ ELEVATION
EX, EY = px(222.3), py(319.3)  # crane slew centre on ground line


def e(x, y):
    return (EX + x, EY + y)


L(e(-14500, 0), e(7300, 0), "CRANE")  # ground line

# --- crane carrier (end view) and outriggers
for s in (-1, 1):
    xo = s * 4150
    RECT(*e(xo - 650, 0), *e(xo + 650, 120), "OUTRIGGER")          # float pad
    PL([e(xo - 300, 120), e(xo, 300), e(xo + 300, 120)], "OUTRIGGER", close=True)
    RECT(*e(xo - 120, 300), *e(xo + 120, 1900), "OUTRIGGER")       # jack
    RECT(*e(s * 1500, 1650), *e(xo + s * -0 , 1900), "OUTRIGGER")  # beam
RECT(*e(-1500, 450), *e(1500, 2350))                       # carrier body
for x in (-1300, -700, 700, 1300):                         # tyres
    RECT(*e(x - 280, 0), *e(x + 280, 1100))
RECT(*e(-1500, 1100), *e(1500, 1300))
L(e(-1500, 1900), e(1500, 1900))
# superstructure
RECT(*e(-1300, 2350), *e(1300, 2650))                       # slew ring
PL([e(-2100, 2650), e(-2100, 3700), e(-1700, 4100), e(-200, 4100), e(-200, 2650)], close=True)  # cab
RECT(*e(-1700, 3300), *e(-500, 3900))                       # cab window
RECT(*e(-200, 2650), *e(4500, 3300))                        # turntable deck
RECT(*e(1800, 3300), *e(4500, 4100))                        # counterweight
for y in (2850, 3050):
    L(e(1800, y), e(4500, y))
C(e(3000, 3700), 380)                                       # winch drum
C(e(3000, 3700), 150)

# --- boom
foot = e(1500, 3700)
head = (EX - 7000, EY + 3700 + math.sqrt(17700 ** 2 - 8500 ** 2))
ang = math.atan2(head[1] - foot[1], head[0] - foot[0])
ux, uy = math.cos(ang), math.sin(ang)
nx, ny = -uy, ux
blen = 17700


def bp(t, off):
    return (foot[0] + ux * t + nx * off, foot[1] + uy * t + ny * off)


w0, w1 = 550, 320
PL([bp(0, -w0), bp(blen, -w1), bp(blen, w1), bp(0, w0)], close=True)
for t in (6200, 11800):                                      # telescopic joints
    wo = w0 + (w1 - w0) * t / blen
    L(bp(t - 250, -wo - 120), bp(t - 250, wo + 120))
    L(bp(t, -wo - 120), bp(t, wo + 120))
C(foot, 250)
# boom head sheave
C(head, 450)
C(head, 120)
# luffing cylinder
cyl_a = e(-300, 2700)
cyl_b = bp(7000, w0)
PL([cyl_a, cyl_b], lineweight=50)
L((cyl_a[0] + 180, cyl_a[1]), bp(3800, w0 + 120))
C(cyl_a, 180)

# --- hoist rope, hook block
hook_y = EY + 8500
for dx in (-120, 120):
    L((head[0] + dx, head[1] - 450), (head[0] + dx, hook_y + 500))
C((head[0], hook_y), 420, "CRANE-RED")
C((head[0], hook_y), 160, "CRANE-RED")
PL([(head[0] - 250, hook_y - 420), (head[0] - 150, hook_y - 800), (head[0] + 150, hook_y - 800),
    (head[0] + 250, hook_y - 420)])
hp = (head[0], hook_y - 850)
A((head[0], hook_y - 1000), 160, 180, 360)

# --- trailer (end view) and HP heater
LX = EX - 7000
deck = 1450
def le(x, y):
    return (LX + x, EY + y)
RECT(*le(-1650, deck - 300), *le(1650, deck))                 # deck
for x in (-1350, -750, 750, 1350):
    RECT(*le(x - 220, 0), *le(x + 220, 800), "TRAILER")
RECT(*le(-1650, 800), *le(1650, 1150), "TRAILER")
L(le(0, -300), le(0, deck - 300), "CENTER")
RECT(*le(-1193, deck), *le(1193, deck + 2563), "LOAD")      # saddle / frame
Rl = 1100
lc = le(0, deck + 1281)
C(lc, Rl, "LOAD", lineweight=35)
L((LX - Rl - 300, lc[1]), (LX + Rl + 300, lc[1]), "CENTER")
L((LX, lc[1] - Rl - 300), (LX, lc[1] + Rl + 300), "CENTER")
C(le(0, deck + 2563 + 150), 220, "LOAD")                      # lifting lug
d = hp[1] - lc[1]
alpha = math.asin(Rl / d)
for s in (-1, 1):
    tang = (lc[0] + s * Rl * math.cos(alpha), lc[1] + Rl * math.sin(alpha))
    L(hp, tang, "SLING")
A(lc, Rl + 40, 180 - math.degrees(alpha), 360 + math.degrees(alpha), "SLING")

# leader + label
sy = EY + 6000
sx = hp[0] - (hp[1] - sy) * math.tan(alpha) * 1.0
L((sx - 150, sy), (EX - 11200, sy), "TEXT")
T("Round slings", (EX - 11300, sy), 3.2, align=TA.MIDDLE_RIGHT)

# crane data box
bx1, by1 = EX + 3950, EY + 4700
bx2, by2 = EX + 11000, EY + 9300
RECT(bx1, by1, bx2, by2, "TEXT")
MT("XCMG QAY200\\PMain boom: 17.7m\\PCounterweight: 64T\\PWorking radius: 7.0m\\PCapacity: 78.0T",
   (bx1 + 200, by2 - 200), 3.0, width=6800)
msp.add_leader([(bx1 + 1000, by1), (bx1 + 1000, by1 - 300), (EX + 3000, EY + 4100)],
               dimstyle="DIM125", dxfattribs={"layer": "TEXT"})

# dimensions
DIMH(e(-5350, 0), e(-4150, 0), EY - 1200)
DIMH(e(-4150, 0), e(4150, 0), EY - 1200)
DIMH((LX, EY), e(0, 0), EY - 4200)

# ================================================================ PLAN VIEW
PX, PY = px(620), py(211.7)  # slew centre


def p(x, y):
    return (PX + x, PY + y)


# working radius
C(p(0, 0), 7000, "RADIUS")
L(p(0, -7600), p(0, 7600), "CENTER")
L(p(-15500, 0), p(4500, 0), "CENTER")
msp.add_leader([p(-5000, 4900), p(-8200, 8300), p(-13000, 8300)],
               dimstyle="DIM125", dxfattribs={"layer": "TEXT"})
T("Working radius: 7.0m/78.0T", p(-13000, 8450), 2.4)

# slew ring
C(p(0, 0), 1000, "CRANE-RED")
C(p(0, 0), 850, "CRANE-RED")

# carrier
cx1, cx2, cw = -9800, 3100, 1450
RECT(*p(cx1, -cw), *p(cx2, cw), "OUTRIGGER")
RECT(*p(cx1 - 300, -cw + 100), *p(cx1, cw - 100), "OUTRIGGER")  # front bumper
for x in (-8100, -5270, -3560, -1470, 245, 1960):
    for s in (-1, 1):
        RECT(*p(x - 550, s * 1230 - 220), *p(x + 550, s * 1230 + 220), "OUTRIGGER")
        L(p(x, s * 1230 - 220), p(x, s * 1230 + 220), "OUTRIGGER")
# front direction marks
for y in (300, -300):
    L(p(-13500, y), p(-11500, y), "CRANE-RED")
# outriggers (span 8900 x 8300) with 2.5 m mats
oxs = (-6150, 2750)
for ox in oxs:
    for s in (-1, 1):
        L(p(ox - 150, s * cw), p(ox - 150, s * 4150), "OUTRIGGER")
        L(p(ox + 150, s * cw), p(ox + 150, s * 4150), "OUTRIGGER")
        RECT(*p(ox - 1250, s * 4150 - 1250), *p(ox + 1250, s * 4150 + 1250), "OUTRIGGER")
        C(p(ox, s * 4150), 400, "OUTRIGGER")
        C(p(ox, s * 4150), 200, "OUTRIGGER")
# counterweight swing sector
r1, r2, a = 3100, 5000, 32
cw_pts = []
for i in range(17):
    t = math.radians(-a + 2 * a * i / 16)
    cw_pts.append(p(r2 * math.cos(t), r2 * math.sin(t)))
for i in range(17):
    t = math.radians(a - 2 * a * i / 16)
    cw_pts.append(p(r1 * math.cos(t), r1 * math.sin(t)))
PL(cw_pts, "OUTRIGGER", close=True)
h = msp.add_hatch(dxfattribs={"layer": "HATCH"})
h.set_pattern_fill("ANSI31", scale=60)
h.paths.add_polyline_path([(x, y) for x, y in cw_pts], is_closed=True)

# trailer + HP heater (plan)
ty = -7000
tl1, tl2, tw = -5700, 6300, 1650
PL([p(tl1, ty - tw), p(tl2, ty - tw), p(tl2, ty + tw), p(tl1, ty + tw)], "TRAILER", close=True)
for i in range(6):
    x = tl1 + 700 + i * 1650
    for s in (-1, 1):
        RECT(*p(x - 500, ty + s * 800 - 280), *p(x + 500, ty + s * 800 + 280), "TRAILER")
for i in range(1, 7):
    L(p(tl1 + i * 1710, ty - tw), p(tl1 + i * 1710, ty + tw), "TRAILER")
# load capsule 11.0 m x 2.386 m
lr = 1193
cap = msp.add_lwpolyline([p(-5500 + lr, ty - lr), p(5500 - lr, ty - lr), p(5500 - lr, ty + lr),
                          p(-5500 + lr, ty + lr)], close=True, dxfattribs={"layer": "LOAD", "lineweight": 35})
cap.set_points([(*p(-5500 + lr, ty - lr), 0, 0, 0), (*p(5500 - lr, ty - lr), 0, 0, 1),
                (*p(5500 - lr, ty + lr), 0, 0, 0), (*p(-5500 + lr, ty + lr), 0, 0, 1)], format="xyseb")
L(p(-6000, ty), p(6000, ty), "CENTER")
for x in (-4100, 4100):  # lifting points
    C(p(x, ty), 220, "LOAD")
    C(p(x, ty), 100, "LOAD")
# drawbar and prime mover
L(p(tl1, ty), p(-7600, ty + 300), "TRAILER")
L(p(tl1, ty), p(-7600, ty - 300), "TRAILER")
pm1, pm2 = -15300, -7600
RECT(*p(pm1 + 2300, ty - 1150), *p(pm2, ty + 1150), "TRAILER")   # chassis
RECT(*p(pm1, ty - 1250), *p(pm1 + 2300, ty + 1250), "TRAILER")   # cab
RECT(*p(pm1 + 300, ty - 1000), *p(pm1 + 1900, ty + 1000), "TRAILER")
for x in (pm1 + 1100, pm1 + 4600, pm1 + 6000):
    for s in (-1, 1):
        RECT(*p(x - 550, ty + s * 850 - 300), *p(x + 550, ty + s * 850 + 300), "TRAILER")

# plan dimensions
DIMH(p(oxs[0], 4150), p(oxs[1], 4150), PY + 8300)
DIMV(p(oxs[1], 4150), p(oxs[1], -4150), PX + 7700)
DIMV(p(oxs[1], -4150), p(oxs[1], ty + tw), PX + 7700)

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

# ================================================================ LOAD CHART
radii = ["3", "3.5", "4", "4.5", "5", "6", "7", "8", "9", "10", "12", "14", "16", "18", "20", "22", "24", "26"]
booms = ["13.2", "17.7", "17.7", "22.2", "22.2", "22.2", "26.7", "26.7", "26.7", "31.2", "31.2", "31.2"]
data = [
    ["200"],
    ["135", "120", "76"],
    ["122", "116", "73", "115", "109", "52"],
    ["115", "108", "70", "105", "102", "49.5", "95", "94", "52"],
    ["109", "101", "67", "101", "96", "46.7", "92", "91", "49.8", "77", "76", "49"],
    ["90", "89", "61", "87", "85.5", "41.4", "86", "85", "45.3", "70", "69.7", "45.6"],
    ["79", "78", "56", "78", "77", "36.6", "77", "76", "41.3", "67", "64.6", "42"],
    ["69", "68", "53", "67", "65.7", "33", "67", "66", "36.6", "65", "58.7", "38"],
    ["61", "61", "48", "61", "57", "30.4", "61", "59", "33.4", "61", "53.6", "34.8"],
    ["55", "54", "45", "54", "52.7", "28.3", "54", "53", "31", "54", "52.2", "32.7"],
    ["", "48", "40", "47", "45.1", "24.4", "47", "46", "27", "51", "50", "28.6"],
    ["", "38", "35", "41", "40.5", "21.7", "41", "40", "23.8", "43", "42", "25.7"],
    ["", "", "", "35", "35.1", "19.2", "35.6", "34.6", "21.2", "36.8", "36.1", "22.9"],
    ["", "", "", "29.5", "30", "17.2", "29.4", "28.1", "19.1", "31.5", "31.5", "20.8"],
    ["", "", "", "", "", "", "24.6", "25.2", "17.5", "27.5", "27.5", "19.1"],
    ["", "", "", "", "", "", "20.9", "20", "15.9", "24", "24", "17.6"],
    ["", "", "", "", "", "", "", "", "", "20.5", "20.5", "16.2"],
    ["", "", "", "", "", "", "", "", "", "18", "18", "15.1"],
]
gx0, gxe = px(250), px(478)
gy0 = py(368)
hh = 2 * (py(368) - py(375))
rh = (gy0 - hh - py(510)) / len(radii)
fw = (gxe - gx0) / 13
T("Fully outrigger based on 8.3, swing 360° and counterweight of 64t", (gx0, py(363)), 2.4,
  layer="CHART", align=TA.MIDDLE_LEFT)


def fill(x1, y1, x2, y2, rgb):
    hf = msp.add_hatch(dxfattribs={"layer": "CHART-FILL"})
    hf.set_solid_fill(rgb=rgb)
    hf.paths.add_polyline_path([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], is_closed=True)


ybot = gy0 - hh - rh * len(radii)
fill(gx0, gy0 - hh, gxe, gy0, colors.RGB(68, 114, 196))
fill(gx0, ybot, gx0 + fw, gy0 - hh, colors.RGB(68, 114, 196))
for i in range(0, len(radii), 2):
    y2 = gy0 - hh - i * rh
    fill(gx0 + fw, y2 - rh, gxe, y2, colors.RGB(207, 220, 240))
RECT(gx0, ybot, gxe, gy0, "CHART")
L((gx0, gy0 - hh), (gxe, gy0 - hh), "CHART")
for i in range(1, 13):
    L((gx0 + i * fw, ybot), (gx0 + i * fw, gy0), "CHART")
for i in range(1, len(radii)):
    L((gx0, gy0 - hh - i * rh), (gxe, gy0 - hh - i * rh), "CHART")
T("Boom", (gx0 + fw / 2, gy0 - hh * 0.3), 1.5, layer="CHART", align=TA.MIDDLE_CENTER, true_color=0xFFFFFF)
T("length", (gx0 + fw / 2, gy0 - hh * 0.72), 1.5, layer="CHART", align=TA.MIDDLE_CENTER, true_color=0xFFFFFF)
for j, b in enumerate(booms):
    T(b, (gx0 + (j + 1.5) * fw, gy0 - hh * 0.3), 1.5, layer="CHART", align=TA.MIDDLE_CENTER,
      true_color=0xFFFFFF)
for i, r in enumerate(radii):
    yc = gy0 - hh - (i + 0.5) * rh
    T(r, (gx0 + fw / 2, yc), 1.5, layer="CHART", align=TA.MIDDLE_CENTER, true_color=0xFFFFFF)
    for j, v in enumerate(data[i]):
        if v:
            T(v, (gx0 + (j + 1.5) * fw, yc), 1.5, layer="CHART", align=TA.MIDDLE_CENTER)
# red marks: boom 17.7 column and radius 7 row
RECT(gx0 + 2 * fw, gy0 - hh - 7 * rh, gx0 + 3 * fw, gy0, "CHART-MARK", lineweight=50)
RECT(gx0, gy0 - hh - 7 * rh, gx0 + 3 * fw, gy0 - hh - 6 * rh, "CHART-MARK", lineweight=50)

doc.set_modelspace_vport(height=H * 1.05, center=(W / 2, H / 2))
doc.saveas(OUT)
print("saved", OUT)
