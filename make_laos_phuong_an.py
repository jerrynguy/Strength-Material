# Laos 4A/4B – phương án vận chuyển theo đội mooc của nhà xe (có kiểm tra tải trọng, dài, cao)
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule

F = Font(name='Arial', size=10); FB = Font(name='Arial', size=10, bold=True)
FT = Font(name='Arial', size=12, bold=True); FBL = Font(name='Arial', size=10, color='0000FF')
HDR = PatternFill('solid', fgColor='D9E1F2'); TOT = PatternFill('solid', fgColor='F2F2F2')
REDF = PatternFill('solid', fgColor='FFC7CE')
th = Side(style='thin', color='808080'); BOX = Border(left=th, right=th, top=th, bottom=th)
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True)
LFT = Alignment(vertical='center', wrap_text=True)

MOOC = [  # tên, tải hàng (t), dài sàn (mm), rộng sàn (mm), cao sàn (mm), ghi chú / nguồn
 ('Mooc lùn 3 trục', 40, 11500, 3300, 1000, 'Kích thước sàn theo nhà xe. Tải hàng 40 t là giả định – cần xác nhận.'),
 ('Mooc lùn 4 trục', 50, 12000, 3000, 900, 'Kích thước sàn theo nhà xe. Tải hàng 50 t là giả định – cần xác nhận.'),
 ('Mooc lùn 5 trục', 59, 11500, 2500, 950, 'Kích thước sàn theo nhà xe. Tải hàng 59 t theo đăng kiểm Goldhofer 51R-262.47.'),
 ('Mooc sàn', 32, 12000, 2500, 1500, 'Kích thước sàn theo nhà xe. Tải hàng 32 t là giả định – cần xác nhận.'),
 ('Mooc rút', 32, 14500, 2500, 1500, 'Kích thước sàn theo nhà xe. Tải hàng 32 t là giả định – cần xác nhận. (không cần dùng)'),
 ('Thuê ngoài: module thủy lực', 100, 9000, 3000, 1200,
  'Chỉ cho Runner 4A 90 t – vượt tải mọi mooc của nhà xe. Kiểu Goldhofer THP/SL 6 dòng trục; số liệu giả định.'),
]
H_LIMIT = 4500       # cao toàn bộ cho phép (mm) – giả định theo tĩnh không tuyến
L_FACTOR = 1.1       # dài hàng tối đa = 1,1 × dài sàn (như phương án 23 xe)
# kiện: dài, rộng, cao (mm), GW (t) – theo list khách hàng; Ø = rộng = cao
K = {
 '4A Pit Liner': (7700, 3750, 3500, 8), '4A Head Cover': (7100, 3550, 1500, 28),
 '4A Bottom Ring': (6300, 3150, 450, 8), '4A Control Ring': (5800, 5400, 900, 9),
 '4A Stay Ring': (8200, 4100, 3000, 32), '4A Foundation Ring': (6700, 3350, 1000, 9),
 '4A Main Shaft': (4400, 1700, 1700, 56), '4A Runner': (5100, 5100, 3100, 90),
 '4B Pit Liner': (6300, 3150, 3500, 5), '4B Head Cover': (5600, 2800, 1500, 19),
 '4B Bottom Ring': (5400, 2700, 500, 5), '4B Control Ring': (3800, 3500, 800, 5),
 '4B Stay Ring': (6500, 3250, 3000, 20), '4B Main Shaft': (4000, 1600, 1600, 25),
 '4B Runner': (4100, 4100, 2500, 45),
}
QTY = {'Pit Liner': 2, 'Head Cover': 2, 'Bottom Ring': 2, 'Stay Ring': 2, 'Foundation Ring': 2}
L3, L4, L5, SN, MD = 'Mooc lùn 3 trục', 'Mooc lùn 4 trục', 'Mooc lùn 5 trục', 'Mooc sàn', 'Thuê ngoài: module thủy lực'
# chuyến: loại mooc, [(kiện, số, kê lên kiện thứ mấy trong chuyến hoặc None)], ghi chú
TRIPS = [
 (L3, [('4A Pit Liner', 1, None)], 'Cao 3,5 m – cần sàn thấp'),
 (L3, [('4A Pit Liner', 2, None)], 'Cao 3,5 m – cần sàn thấp'),
 (SN, [('4A Head Cover', 1, None)], ''),
 (SN, [('4A Head Cover', 2, None)], ''),
 (L3, [('4A Stay Ring', 1, None), ('4A Bottom Ring', 1, 0)], 'Bottom Ring chồng trên Stay Ring'),
 (L3, [('4A Stay Ring', 2, None), ('4A Bottom Ring', 2, 0)], 'Bottom Ring chồng trên Stay Ring'),
 (L3, [('4A Control Ring', 1, None), ('4A Foundation Ring', 1, None), ('4A Foundation Ring', 2, 1)],
  'Control Ring + 2 Foundation Ring chồng nhau, đặt nối tiếp; rộng 5,4 m nên dùng sàn rộng 3,3 m'),
 (L5, [('4A Main Shaft', 1, None)], 'Chở nằm ngang trên gối kê chữ V'),
 (MD, [('4A Runner', 1, None)], '90 t – vượt tải mọi mooc của nhà xe, phải thuê module'),
 (L4, [('4B Stay Ring', 1, None), ('4B Bottom Ring', 1, 0), ('4B Stay Ring', 2, None), ('4B Bottom Ring', 2, 2)],
  '2 chồng Stay Ring + Bottom Ring, đặt nối tiếp'),
 (L3, [('4B Pit Liner', 1, None), ('4B Head Cover', 1, None)], 'Nối tiếp'),
 (SN, [('4B Head Cover', 2, None)], ''),
 (SN, [('4B Main Shaft', 1, None), ('4B Control Ring', 1, None)], 'Nối tiếp; Main Shaft chở nằm ngang'),
 (L4, [('4B Pit Liner', 2, None), ('4B Runner', 1, None)], 'Nối tiếp'),
]
name = lambda n, no: f'{n} #{no}' if QTY.get(n[3:], 1) > 1 else n

wb = openpyxl.Workbook()
P = wb.active; P.title = 'Phương án'
D = wb.create_sheet('Chi tiết xếp hàng')
L = wb.create_sheet('Danh sách hàng')

def cell(ws, r, c, v, font=F, fmt=None, al=None, fill=None, box=True):
    x = ws.cell(row=r, column=c, value=v); x.font = font
    if fmt: x.number_format = fmt
    if al: x.alignment = al
    if fill: x.fill = fill
    if box: x.border = BOX
    return x

def header(ws, r, names):
    for j, h in enumerate(names, 1): cell(ws, r, j, h, FB, al=CEN, fill=HDR)
    ws.row_dimensions[r].height = 30

# ------------------------------------------------ Danh sách hàng
L['A1'] = 'DANH SÁCH HÀNG – LAOS TỔ MÁY 4A / 4B (theo list khách hàng)'; L['A1'].font = FT
header(L, 3, ['Tổ máy', 'Cấu kiện', 'SL (kiện)', 'Dài (mm)', 'Rộng (mm)', 'Cao (mm)', 'GW/kiện (t)', 'Tổng GW (t)',
              'Số kiện đã xếp', 'Kiểm tra'])
r = 4
for k, (l, w, h, g) in K.items():
    q = QTY.get(k[3:], 1)
    for j, v in enumerate([k[:2], k[3:], q, l, w, h, g], 1):
        cell(L, r, j, v, fmt='#,##0' if 4 <= j <= 6 else ('#,##0.0' if j == 7 else None), al=CEN if j in (1, 3) else None)
    cell(L, r, 8, f'=C{r}*G{r}', fmt='#,##0.0')
    cell(L, r, 9, f"=COUNTIFS('Chi tiết xếp hàng'!$C:$C,A{r},'Chi tiết xếp hàng'!$D:$D,B{r}&\"*\")", al=CEN)
    cell(L, r, 10, f'=IF(I{r}=C{r},"OK","THIẾU/THỪA")', al=CEN)
    r += 1
l1 = r - 1
cell(L, r, 2, 'TỔNG', FB, fill=TOT); cell(L, r, 3, f'=SUM(C4:C{l1})', FB, al=CEN, fill=TOT)
cell(L, r, 8, f'=SUM(H4:H{l1})', FB, fmt='#,##0.0', fill=TOT); cell(L, r, 9, f'=SUM(I4:I{l1})', FB, al=CEN, fill=TOT)
L_TOTAL = f"'Danh sách hàng'!H{r}"
L['A' + str(r + 2)] = 'GW đã gồm bao bì; mỗi SL là 1 kiện nguyên; 4B không có Foundation Ring; Main Shaft và Runner: rộng = cao = Ø.'
L['A' + str(r + 2)].font = Font(name='Arial', size=9, italic=True)
for col, wd in zip('ABCDEFGHIJ', (9, 18, 10, 10, 10, 10, 11, 11, 12, 12)): L.column_dimensions[col].width = wd
L.freeze_panes = 'A4'

# ------------------------------------------------ Chi tiết xếp hàng
D['A1'] = 'CHI TIẾT XẾP HÀNG TỪNG CHUYẾN'; D['A1'].font = FT
header(D, 3, ['Chuyến', 'Loại mooc', 'Tổ máy', 'Kiện', 'Vị trí', 'Dài (mm)', 'Rộng (mm)', 'Cao (mm)', 'GW (t)',
              'Dài chiếm sàn (mm)', 'Cao tính từ sàn (mm)'])
r = 4
for t, (mooc, pcs, _) in enumerate(TRIPS, 1):
    base = r
    for i, (k, no, on) in enumerate(pcs):
        l, w, h, g = K[k]
        under = base + on if on is not None else None
        pos = f'Chồng trên {name(*pcs[on][:2])[3:]}' if under else ('Giữa sàn' if len(pcs) == 1 else 'Trên sàn, nối tiếp')
        vals = [t, mooc, k[:2], name(k, no)[3:], pos, l, w, h, g,
                f'=MAX(0,F{r}-F{under})' if under else f'=F{r}', f'=H{r}+K{under}' if under else f'=H{r}']
        for j, v in enumerate(vals, 1):
            cell(D, r, j, v, fmt='#,##0' if j in (6, 7, 8, 10, 11) else ('#,##0.0' if j == 9 else None),
                 al=CEN if j in (1, 3) else LFT)
        r += 1
d1 = r - 1
rg = lambda c: f"'Chi tiết xếp hàng'!${c}$4:${c}${d1}"
DA, DG, DI, DJ, DK = rg('A'), rg('G'), rg('I'), rg('J'), rg('K')
for col, wd in zip('ABCDEFGHIJK', (8, 26, 8, 18, 28, 10, 10, 10, 9, 12, 12)): D.column_dimensions[col].width = wd
D.freeze_panes = 'A4'

# ------------------------------------------------ Phương án
P['A1'] = 'PHƯƠNG ÁN VẬN CHUYỂN – LAOS TỔ MÁY 4A / 4B'; P['A1'].font = FT
P['A3'] = '1. Loại mooc (ô chữ xanh sửa được)'; P['A3'].font = FB
header(P, 4, ['Loại mooc', '', 'Tải trọng hàng (t)', 'Dài sàn (mm)', 'Rộng sàn (mm)', 'Cao sàn (mm)', 'Số chuyến',
              'Ghi chú / nguồn', '', '', '', '', ''])
P.merge_cells('A4:B4'); P.merge_cells('H4:M4')
m0 = 5
for i, (nm, cap, ln, wd, hd, note) in enumerate(MOOC):
    rr = m0 + i
    P.merge_cells(f'A{rr}:B{rr}'); cell(P, rr, 1, nm, FB, al=LFT); cell(P, rr, 2, None)
    for j, v in zip(range(3, 7), (cap, ln, wd, hd)): cell(P, rr, j, v, FBL, fmt='#,##0', al=CEN)
    P.merge_cells(f'H{rr}:M{rr}'); cell(P, rr, 8, note, al=LFT)
    for j in range(9, 14): cell(P, rr, j, None)
    P.row_dimensions[rr].height = 28
m1 = m0 + len(MOOC) - 1
MT = f'$A${m0}:$A${m1}'
lk = lambda col, rr: f'INDEX(${col}${m0}:${col}${m1},MATCH(C{rr},{MT},0))'
g0 = m1 + 1
for i, (lab, v, fm) in enumerate([('Dài hàng tối đa = hệ số × dài sàn (như phương án 23 xe)', L_FACTOR, '0.0'),
                                  ('Cao toàn bộ cho phép (mm) – giả định theo tĩnh không tuyến', H_LIMIT, '#,##0')]):
    rr = g0 + i
    P.merge_cells(f'A{rr}:B{rr}'); cell(P, rr, 1, lab, al=LFT); cell(P, rr, 2, None)
    cell(P, rr, 3, v, FBL, fmt=fm, al=CEN)
    P.row_dimensions[rr].height = 28
LF, HL = f'$C${g0}', f'$C${g0 + 1}'

T0 = g0 + 4
P[f'A{T0 - 1}'] = '2. Phân chuyến'; P[f'A{T0 - 1}'].font = FB
header(P, T0, ['Chuyến', 'Tổ máy', 'Loại mooc', 'Hàng xếp', 'Số kiện', 'Tổng tải (t)', 'Tải mooc (t)', '% tải',
               'Dài xếp (mm)', 'Thò ra sau (mm)', 'Rộng lớn nhất (mm)', 'Cao toàn bộ (mm)', 'Ghi chú'])
r0 = T0 + 1
for t, (mooc, pcs, note) in enumerate(TRIPS, 1):
    rr = r0 + t - 1
    parts = []
    for i, (k, no, on) in enumerate(pcs):
        if on is None: parts.append([name(k, no)])
        else: parts[-1].append(name(k, no)[3:])
    txt = ' + '.join(p[0] + (f' / chồng {", ".join(p[1:])}' if len(p) > 1 else '') for p in parts)
    vals = [t, pcs[0][0][:2], mooc, txt, f'=COUNTIFS({DA},A{rr})', f'=SUMIFS({DI},{DA},A{rr})', f'={lk("C", rr)}',
            f'=F{rr}/G{rr}', f'=SUMIFS({DJ},{DA},A{rr})', f'=MAX(0,I{rr}-{lk("D", rr)})',
            f'=_xlfn.MAXIFS({DG},{DA},A{rr})', f'={lk("F", rr)}+_xlfn.MAXIFS({DK},{DA},A{rr})', note]
    fm = {6: '#,##0.0', 7: '#,##0', 8: '0%', 9: '#,##0', 10: '#,##0', 11: '#,##0', 12: '#,##0'}
    for j, v in enumerate(vals, 1):
        cell(P, rr, j, v, fmt=fm.get(j), al=CEN if j in (1, 2, 5, 8) else (LFT if j in (3, 4, 13) else None))
    P.row_dimensions[rr].height = 30
r1 = r0 + len(TRIPS) - 1
tr = r1 + 1
P.merge_cells(f'A{tr}:D{tr}'); cell(P, tr, 1, 'TỔNG', FB, al=CEN, fill=TOT)
for j in (2, 3, 4): cell(P, tr, j, None, fill=TOT)
cell(P, tr, 5, f'=SUM(E{r0}:E{r1})', FB, al=CEN, fill=TOT)
cell(P, tr, 6, f'=SUM(F{r0}:F{r1})', FB, fmt='#,##0.0', fill=TOT)
for j in range(7, 14): cell(P, tr, j, None, fill=TOT)
for i in range(len(MOOC)):
    rr = m0 + i; cell(P, rr, 7, f'=COUNTIFS($C${r0}:$C${r1},A{rr})', FB, al=CEN)
P.conditional_formatting.add(f'H{r0}:H{r1}', CellIsRule(operator='greaterThan', formula=['1'], fill=REDF))
P.conditional_formatting.add(f'I{r0}:I{r1}', CellIsRule(operator='greaterThan',
                             formula=[f'{LF}*INDEX($D${m0}:$D${m1},MATCH($C{r0},{MT},0))'], fill=REDF))
P.conditional_formatting.add(f'L{r0}:L{r1}', CellIsRule(operator='greaterThan', formula=[HL], fill=REDF))

S0 = tr + 2
P[f'A{S0}'] = '3. Tổng hợp'; P[f'A{S0}'].font = FB
bad = (f'COUNTIF(H{r0}:H{r1},">1")+COUNTIF(L{r0}:L{r1},">"&{HL})'
       f'+SUMPRODUCT(--(I{r0}:I{r1}>{LF}*(I{r0}:I{r1}-J{r0}:J{r1})))')
summ = [('Tổng số chuyến', f'=COUNT(A{r0}:A{r1})', '#,##0'),
        ('Tổng tải đã xếp (t)', f'=F{tr}', '#,##0.0'),
        ('Tổng GW theo danh sách hàng (t)', f'={L_TOTAL}', '#,##0.0'),
        ('Kiểm tra', f'=IF(AND(ABS(C{S0 + 2}-C{S0 + 3})<0.01,{bad}=0),"OK – đủ hàng, không quá tải, quá dài, quá cao","KIỂM TRA LẠI")', None),
        ('% tải lớn nhất', f'=MAX(H{r0}:H{r1})', '0%'),
        ('Cao toàn bộ lớn nhất (mm)', f'=MAX(L{r0}:L{r1})', '#,##0'),
        ('Rộng lớn nhất (mm)', f'=MAX(K{r0}:K{r1})', '#,##0')]
for i, (lab, f, fm) in enumerate(summ):
    rr = S0 + 1 + i
    P.merge_cells(f'A{rr}:B{rr}'); cell(P, rr, 1, lab, al=LFT); cell(P, rr, 2, None)
    P.merge_cells(f'C{rr}:E{rr}'); cell(P, rr, 3, f, FB, fmt=fm, al=CEN); cell(P, rr, 4, None); cell(P, rr, 5, None)

N0 = S0 + len(summ) + 2
notes = [
 '4. Ghi chú',
 '- Kích thước sàn của 5 loại mooc theo nhà xe. Tải trọng hàng: mooc lùn 5 trục 59 t theo đăng kiểm 51R-262.47; các loại còn lại là giả định, cần nhà xe xác nhận (sửa ô chữ xanh, bảng tự tính lại).',
 '- Runner 4A nặng 90 t, vượt tải mọi mooc của nhà xe, nên phải thuê module thủy lực. Không cần dùng mooc rút.',
 '- Đã thử mọi cách ghép kiện, mỗi xe chở hàng của một tổ máy: 4A cần 8 xe của nhà xe + 1 module, 4B cần 5 xe; đây là số chuyến ít nhất. Khi ngang số chuyến thì ưu tiên mooc ít trục.',
 '- Hàng cao (Pit Liner 3,5 m, Stay Ring chồng Bottom Ring) chỉ đi mooc lùn để cao toàn bộ không quá 4,5 m. Hàng rộng hơn sàn không thò quá 1,25 m mỗi bên. Ring xếp chồng: ring nặng ở dưới.',
 '- Cao toàn bộ = cao sàn + cao hàng, chưa tính gỗ kê (khoảng 100–150 mm). Mọi chuyến đều quá khổ hoặc quá tải → xin giấy phép lưu hành. Xe có hàng thò ra sau phải có báo hiệu.',
]
for i, t in enumerate(notes):
    rr = N0 + i; P.merge_cells(f'A{rr}:M{rr}')
    c = P[f'A{rr}']; c.value = t; c.font = FB if i == 0 else F; c.alignment = LFT
    if i: P.row_dimensions[rr].height = 28 if len(t) > 140 else 16
for col, wd in zip('ABCDEFGHIJKLM', (8, 8, 24, 44, 8, 10, 10, 8, 10, 10, 11, 11, 34)): P.column_dimensions[col].width = wd
P.freeze_panes = f'A{r0}'
P.sheet_view.zoomScale = 90
wb.save('Laos_4A4B_phuong_an_xe.xlsx')
print('trips', len(TRIPS), 'pieces', d1 - 3)
