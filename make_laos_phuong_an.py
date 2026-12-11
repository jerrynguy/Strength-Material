# Laos 4A/4B – phương án xe dùng 1 loại mooc 6 trục, sàn 14,5 m x 2,5 m, chỉ tính số chuyến theo chiều dài (bỏ qua tải trọng)
# cùng khuôn với file "Phương án 23 xe – Franklin Farms"
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule

F = Font(name='Arial', size=10); FB = Font(name='Arial', size=10, bold=True)
HDR = PatternFill('solid', fgColor='F3F3F3'); GRN = PatternFill('solid', fgColor='00B050')
REDF = PatternFill('solid', fgColor='FFC7CE')
th = Side(style='thin'); BOX = Border(left=th, right=th, top=th, bottom=th)
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True)
LFT = Alignment(vertical='center', wrap_text=True)

# kiện: dài, rộng, cao (mm), GW (t) – theo list khách; Ø = rộng = cao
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
NOTE = {'4A Main Shaft': 'Ø1700 x 4400, chở nằm ngang', '4A Runner': 'Ø5100 x 3100',
        '4B Main Shaft': 'Ø1600 x 4000, chở nằm ngang', '4B Runner': 'Ø4100 x 2500'}
# mỗi xe: [(kiện, số thứ tự, vị trí, kê lên (chỉ số kiện cùng xe) hoặc None)]
XE = [
 [('4A Stay Ring', 1, 'Đầu mooc', None), ('4A Bottom Ring', 1, 'Chồng trên', 0), ('4A Pit Liner', 1, 'Đuôi mooc', None)],
 [('4A Stay Ring', 2, 'Đầu mooc', None), ('4A Bottom Ring', 2, 'Chồng trên', 0), ('4A Pit Liner', 2, 'Đuôi mooc', None)],
 [('4A Head Cover', 1, 'Đầu mooc', None), ('4A Head Cover', 2, 'Đuôi mooc', None)],
 [('4A Control Ring', 1, 'Đầu mooc', None), ('4A Foundation Ring', 1, 'Chồng trên', 0),
  ('4A Foundation Ring', 2, 'Chồng trên', 1), ('4A Main Shaft', 1, 'Đuôi mooc', None)],
 [('4A Runner', 1, 'Giữa mooc', None)],
 [('4B Stay Ring', 1, 'Đầu mooc', None), ('4B Bottom Ring', 1, 'Chồng trên', 0),
  ('4B Stay Ring', 2, 'Đuôi mooc', None), ('4B Bottom Ring', 2, 'Chồng trên', 2)],
 [('4B Pit Liner', 1, 'Đầu mooc', None), ('4B Pit Liner', 2, 'Đuôi mooc', None)],
 [('4B Head Cover', 1, 'Đầu mooc', None), ('4B Head Cover', 2, 'Giữa mooc', None), ('4B Main Shaft', 1, 'Đuôi mooc', None)],
 [('4B Runner', 1, 'Đầu mooc', None), ('4B Control Ring', 1, 'Đuôi mooc', None)],
]
N = len(XE)
lbl = lambda n, no: f'{n} #{no}' if sum(1 for x in XE for p in x if p[0] == n) > 1 else n

wb = openpyxl.Workbook()
P = wb.active; P.title = 'Phân xe'
C = wb.create_sheet('Chi tiết kiện')

def put(ws, ref, v, font=F, fmt=None, al=None, fill=None, box=True):
    c = ws[ref]; c.value = v; c.font = font
    if fmt: c.number_format = fmt
    if al: c.alignment = al
    if fill: c.fill = fill
    if box: c.border = BOX
    return c

# ---------------- Phân xe: thông số (hàng 2–13)
P.merge_cells('A1:I1'); put(P, 'A1', f'Phương án {N} xe – Laos tổ máy 4A/4B (24 kiện) – mooc 6 trục 14,5 m', font=FB, al=CEN)
par = [  # nhãn, giá trị, định dạng
 ('Mooc 6 trục, sàn 14,5 m x 2,5 m (bỏ qua tải trọng)', None, None),
 ('Chiều dài sàn mooc (mm)', 14500, '#,##0'),
 ('Chiều dài hàng tối đa = 1,1 × sàn (mm)', '=C3*1.1', '#,##0'),
 ('Bề rộng sàn mooc (mm)', 2500, '#,##0'),
 ('Số xe', None, '#,##0'),
 ('Tổng GW (t)', None, '#,##0.0'),
 ('Tổng GW theo danh sách khách hàng (t)', 498, '#,##0.0'),
 ('Kiểm tra tổng GW', None, None),
]
for i, (lab, v, fmt) in enumerate(par):
    rr = 2 + i; P.merge_cells(f'A{rr}:B{rr}'); put(P, f'A{rr}', lab, al=LFT, font=FB if i == 0 else F)
    P[f'B{rr}'].border = BOX
    put(P, f'C{rr}', v, font=FB, fmt=fmt)
S_DECK, S_MAXL = '$C$3', '$C$4'

# ---------------- Chi tiết kiện
heads_c = ['Xe', 'Tổ máy', 'Kiện', 'Vị trí trên mooc', 'Kê lên kiện', 'Dài (mm)', 'Rộng (mm)', 'Cao (mm)',
           'GW (t)', 'Dài chiếm sàn (mm)', 'Cao tính từ sàn (mm)', 'Ghi chú']
for j, h in enumerate(heads_c, 1): put(C, f'{chr(64 + j)}1', h, fill=HDR, al=CEN)
r = 2
for x, pcs in enumerate(XE, 1):
    base = r
    for name, no, pos, on in pcs:
        L, W, H, G = K[name]
        under = base + on if on is not None else None
        vals = [x, name[:2], lbl(name, no)[3:], pos,
                lbl(*pcs[on][:2])[3:] if on is not None else '', L, W, H, G,
                f'=MAX(0,F{r}-F{under})' if under else f'=F{r}',
                f'=H{r}+K{under}' if under else f'=H{r}', NOTE.get(name, '')]
        for j, v in enumerate(vals, 1):
            put(C, f'{chr(64 + j)}{r}', v, fmt='#,##0' if j in (6, 7, 8, 10, 11) else ('#,##0.0' if j == 9 else None),
                al=CEN if j == 1 else None)
        r += 1
c1 = r - 1
rng = lambda col: f"'Chi tiết kiện'!${col}$2:${col}${c1}"
CA, CG, CI, CJ, CK = rng('A'), rng('G'), rng('I'), rng('J'), rng('K')
for col, w in zip('ABCDEFGHIJKL', (5, 8, 18, 13, 16, 10, 10, 10, 8, 12, 12, 26)): C.column_dimensions[col].width = w
C.row_dimensions[1].height = 27; C.freeze_panes = 'A2'

# ---------------- Phân xe: bảng xe
H0 = 2 + len(par) + 1
heads = ['Xe', 'Kiện xếp (dài mm)', 'Số kiện', 'Tổng dài (mm)', 'Thò ra sau (mm)', 'Tổng GW (t)',
         'Rộng lớn nhất (mm)', 'Cao hàng trên sàn (mm)', 'Kiểm tra dài']
for j, h in enumerate(heads, 1): put(P, f'{chr(64 + j)}{H0}', h, fill=HDR, al=CEN)
r0 = H0 + 1
for x, pcs in enumerate(XE, 1):
    rr = r0 + x - 1
    parts = []
    for name, no, pos, on in pcs:
        s = f'{lbl(name, no)} ({K[name][0]:,})'.replace(',', '.')
        parts.append(('[' if False else '') + s)
    txt = ''
    for (name, no, pos, on), s in zip(pcs, parts):
        txt += (' / chồng ' if on is not None else (' + ' if txt else '')) + s
    put(P, f'A{rr}', x, al=CEN); put(P, f'B{rr}', txt, al=LFT)
    put(P, f'C{rr}', f'=COUNTIFS({CA},A{rr})', al=CEN)
    put(P, f'D{rr}', f'=SUMIFS({CJ},{CA},A{rr})', fmt='#,##0')
    put(P, f'E{rr}', f'=MAX(0,D{rr}-{S_DECK})', fmt='#,##0')
    put(P, f'F{rr}', f'=SUMIFS({CI},{CA},A{rr})', fmt='#,##0.0')
    put(P, f'G{rr}', f'=_xlfn.MAXIFS({CG},{CA},A{rr})', fmt='#,##0')
    put(P, f'H{rr}', f'=_xlfn.MAXIFS({CK},{CA},A{rr})', fmt='#,##0')
    put(P, f'I{rr}', f'=IF(D{rr}<={S_MAXL},"OK","VƯỢT")', al=CEN)
r1 = r0 + N - 1
P['C6'].value = f'=COUNT(A{r0}:A{r1})'; P['C6'].fill = GRN
P['C7'].value = f'=SUM(F{r0}:F{r1})'
P['C9'].value = '=IF(ABS(C7-C8)<0.01,"OK","SAI")'
P.merge_cells(f'A{r1 + 1}:B{r1 + 1}'); put(P, f'A{r1 + 1}', 'Tổng', font=FB, al=CEN); P[f'B{r1 + 1}'].border = BOX
put(P, f'C{r1 + 1}', f'=SUM(C{r0}:C{r1})', font=FB, al=CEN)
put(P, f'F{r1 + 1}', f'=SUM(F{r0}:F{r1})', font=FB, fmt='#,##0.0')
red = CellIsRule(operator='equal', formula=['"VƯỢT"'], fill=REDF)
P.conditional_formatting.add(f'I{r0}:I{r1}', red)
P.conditional_formatting.add(f'D{r0}:D{r1}', CellIsRule(operator='greaterThan', formula=[S_MAXL], fill=REDF))

n0 = r1 + 3
notes = [
 'Ghi chú',
 '1. Chỉ dùng 1 loại mooc 6 trục, sàn 14,5 m x 2,5 m. Bỏ qua tải trọng (mooc, đầu kéo, tải trục) theo yêu cầu – chỉ tính số chuyến theo chiều dài xếp hàng.',
 '2. Chiều dài hàng tối đa = 1,1 × chiều dài sàn = 15,95 m (cách tính như phương án 23 xe); xe thò ra sau phải có báo hiệu. Hàng rộng hơn 2,5 m thò ra hai bên sàn → xin phép quá khổ.',
 '3. Ring xếp chồng: ring nặng/lớn nằm dưới, ring nhẹ chồng trên (Stay Ring + Bottom Ring; Control Ring + 2 Foundation Ring 4A). Head Cover, Pit Liner, Main Shaft, Runner không xếp chồng.',
 '4. Mỗi xe chỉ chở hàng của 1 tổ máy: 4A 5 xe, 4B 4 xe = 9 xe (đã thử mọi cách ghép – đây là số xe ít nhất). Nếu cho ghép lẫn hàng 4A và 4B trên cùng xe thì tối thiểu 8 xe.',
 '5. Số liệu kiện theo list khách: mỗi SL là 1 kiện nguyên, GW đã gồm bao bì; 4B không có Foundation Ring. Main Shaft chở nằm ngang (Ø = rộng = cao).',
]
for i, t in enumerate(notes):
    P.merge_cells(f'A{n0 + i}:I{n0 + i}')
    c = P[f'A{n0 + i}']; c.value = t; c.font = FB if i == 0 else F; c.alignment = LFT
    if i: P.row_dimensions[n0 + i].height = 40 if len(t) > 170 else 27
for col, w in zip('ABCDEFGHI', (6, 60, 9, 11, 11, 11, 12, 12, 10)): P.column_dimensions[col].width = w
P.row_dimensions[H0].height = 27; P.freeze_panes = f'A{r0}'
wb.save('Laos_4A4B_phuong_an_xe.xlsx')
print('xe', N, 'detail rows', c1 - 1, 'rows', r0, r1)
