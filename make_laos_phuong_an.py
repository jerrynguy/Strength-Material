# Laos 4A/4B – phương án xe dùng 1 loại mooc (Goldhofer STZL55480AA 51R-262.47 + đầu kéo Hyundai HD1000 50H-081.25)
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
 [('4A Pit Liner', 1, 'Giữa mooc', None)],
 [('4A Pit Liner', 2, 'Giữa mooc', None)],
 [('4A Head Cover', 1, 'Giữa mooc', None)],
 [('4A Head Cover', 2, 'Giữa mooc', None)],
 [('4A Stay Ring', 1, 'Giữa mooc', None), ('4A Bottom Ring', 1, 'Chồng trên', 0)],
 [('4A Stay Ring', 2, 'Giữa mooc', None), ('4A Bottom Ring', 2, 'Chồng trên', 0)],
 [('4A Control Ring', 1, 'Giữa mooc', None), ('4A Foundation Ring', 1, 'Chồng trên', 0),
  ('4A Foundation Ring', 2, 'Chồng trên', 1)],
 [('4A Main Shaft', 1, 'Giữa mooc', None)],
 [('4A Runner', 1, 'Giữa mooc', None)],
 [('4B Pit Liner', 1, 'Đầu mooc', None), ('4B Pit Liner', 2, 'Đuôi mooc', None)],
 [('4B Head Cover', 1, 'Đầu mooc', None), ('4B Head Cover', 2, 'Đuôi mooc', None)],
 [('4B Stay Ring', 1, 'Đầu mooc', None), ('4B Bottom Ring', 1, 'Chồng trên', 0),
  ('4B Stay Ring', 2, 'Đuôi mooc', None), ('4B Bottom Ring', 2, 'Chồng trên', 2)],
 [('4B Main Shaft', 1, 'Đầu mooc', None), ('4B Control Ring', 1, 'Đuôi mooc', None)],
 [('4B Runner', 1, 'Giữa mooc', None)],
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
P.merge_cells('A1:J1'); put(P, 'A1', f'Phương án {N} xe – Laos tổ máy 4A/4B (24 kiện) – 1 loại mooc Goldhofer 5 trục', font=FB, al=CEN)
par = [  # nhãn, giá trị, định dạng
 ('Mooc: Goldhofer STZL55480AA, biển 51R-262.47 (5 trục)', None, None),
 ('KL hàng chuyên chở theo TK của mooc (t)', 59, '#,##0.0'),
 ('KL bản thân mooc (t)', 21, '#,##0.0'),
 ('Chiều dài sàn mooc (mm) – giả định', 12500, '#,##0'),
 ('Chiều dài hàng tối đa = 1,1 × sàn (mm)', '=C5*1.1', '#,##0'),
 ('Cao sàn mooc (mm) – giả định', 1000, '#,##0'),
 ('Đầu kéo: Hyundai HD1000, biển 50H-081.25 – KL kéo theo TK (t)', 60.94, '#,##0.00'),
 ('Tải hàng tối đa theo đầu kéo = KL kéo theo − KL mooc (t)', '=C8-C4', '#,##0.00'),
 ('Số xe', None, '#,##0'),
 ('Tổng GW (t)', None, '#,##0.0'),
 ('Tổng GW theo danh sách khách hàng (t)', 498, '#,##0.0'),
 ('Kiểm tra tổng GW', None, None),
]
for i, (lab, v, fmt) in enumerate(par):
    rr = 2 + i; P.merge_cells(f'A{rr}:B{rr}'); put(P, f'A{rr}', lab, al=LFT, font=FB if i == 0 else F)
    P[f'B{rr}'].border = BOX
    put(P, f'C{rr}', v, font=FB, fmt=fmt)
S_CAP, S_DECK, S_MAXL, S_H, S_TRAC = '$C$3', '$C$5', '$C$6', '$C$7', '$C$9'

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
         'Rộng lớn nhất (mm)', 'Cao toàn bộ (mm)', 'Tải mooc', 'Tải đầu kéo']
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
    put(P, f'H{rr}', f'={S_H}+_xlfn.MAXIFS({CK},{CA},A{rr})', fmt='#,##0')
    put(P, f'I{rr}', f'=IF(F{rr}<={S_CAP},"OK","VƯỢT")', al=CEN)
    put(P, f'J{rr}', f'=IF(F{rr}<={S_TRAC},"OK","VƯỢT")', al=CEN)
r1 = r0 + N - 1
P['C10'].value = f'=COUNT(A{r0}:A{r1})'; P['C10'].fill = GRN
P['C11'].value = f'=SUM(F{r0}:F{r1})'
P['C13'].value = '=IF(ABS(C11-C12)<0.01,"OK","SAI")'
P.merge_cells(f'A{r1 + 1}:B{r1 + 1}'); put(P, f'A{r1 + 1}', 'Tổng', font=FB, al=CEN); P[f'B{r1 + 1}'].border = BOX
put(P, f'C{r1 + 1}', f'=SUM(C{r0}:C{r1})', font=FB, al=CEN)
put(P, f'F{r1 + 1}', f'=SUM(F{r0}:F{r1})', font=FB, fmt='#,##0.0')
red = CellIsRule(operator='equal', formula=['"VƯỢT"'], fill=REDF)
P.conditional_formatting.add(f'I{r0}:J{r1}', red)
P.conditional_formatting.add(f'D{r0}:D{r1}', CellIsRule(operator='greaterThan', formula=[S_MAXL], fill=REDF))

n0 = r1 + 3
notes = [
 'Ghi chú',
 '1. Chỉ dùng 1 loại mooc: Goldhofer STZL55480AA (51R-262.47), 5 trục, KL hàng chuyên chở theo TK 59 t, kích thước bao 15.750 x 2.550 mm (theo đăng kiểm 18/06/2026, hiệu lực đến 17/12/2026). Chiều dài sàn và cao sàn chưa có trong đăng kiểm – đang giả định (C5, C7), cần nhà xe đo thực tế.',
 '2. Xe 9 – Runner 4A 90 t VƯỢT tải mooc 59 t: mooc này không chở được, phải dùng mooc khác (thủy lực module/nhiều trục).',
 '3. Đầu kéo HD1000 (50H-081.25): KL kéo theo TK 60,94 t (CPLN 38,94 t) → tải hàng tối đa ≈ 39,9 t khi kéo mooc 21 t. Các xe đánh "VƯỢT" ở cột Tải đầu kéo cần đầu kéo lớn hơn (hoặc kéo + đẩy).',
 '4. Ring xếp chồng: ring nặng nằm dưới, ring nhẹ chồng trên. Xe 12: 2 chồng Stay Ring + Bottom Ring 4B đặt nối tiếp đầu – đuôi mooc.',
 '5. Hàng dài hơn sàn được thò ra sau trong giới hạn 1,1 × chiều dài sàn (cách tính như phương án 23 xe); xe thò ra sau phải có báo hiệu. Head Cover 4A (7,1 m) và Pit Liner 4A (7,7 m) không ghép 2 kiện/xe vì vượt chiều dài này.',
 '6. Số liệu kiện theo list khách: mỗi SL là 1 kiện nguyên, GW đã gồm bao bì; 4B không có Foundation Ring. Cao toàn bộ = cao sàn + cao hàng, chưa tính gỗ kê. Mọi xe đều quá khổ/quá tải → xin phép lưu hành (đăng kiểm mooc: "Khi TGGT phải xin phép CQQL đường bộ").',
]
for i, t in enumerate(notes):
    P.merge_cells(f'A{n0 + i}:J{n0 + i}')
    c = P[f'A{n0 + i}']; c.value = t; c.font = FB if i == 0 else F; c.alignment = LFT
    if i: P.row_dimensions[n0 + i].height = 40 if len(t) > 170 else 27
for col, w in zip('ABCDEFGHIJ', (6, 52, 12, 11, 11, 11, 12, 12, 9, 10)): P.column_dimensions[col].width = w
P.row_dimensions[H0].height = 27; P.freeze_panes = f'A{r0}'
wb.save('Laos_4A4B_phuong_an_xe.xlsx')
print('xe', N, 'detail rows', c1 - 1, 'rows', r0, r1)
