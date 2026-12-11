# Laos 4A/4B – phương án xe, cùng khuôn với file "Phương án 23 xe – Franklin Farms"
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

F = Font(name='Arial', size=10); FB = Font(name='Arial', size=10, bold=True)
HDR = PatternFill('solid', fgColor='F3F3F3'); GRN = PatternFill('solid', fgColor='00B050')
th = Side(style='thin'); BOX = Border(left=th, right=th, top=th, bottom=th)
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True)
LFT = Alignment(vertical='center', wrap_text=True)

# loại mooc: tên, tải trọng hàng (t), cao sàn (mm) – giả định, sửa ở sheet Phân xe
MOOC = [('Mooc sàn 3 trục', 30, 1550), ('Mooc lùn 3 trục', 40, 900),
        ('Mooc lùn 4 trục', 60, 900), ('Mooc 6 trục (thủy lực)', 100, 1150)]

# kiện: tổ máy, tên, dài, rộng, cao (mm), GW (t)  (theo list khách; Ø = rộng = cao)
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
# xe: loại mooc, [(kiện, số thứ tự, vị trí)]
XE = [
 (1, 'Mooc lùn 3 trục', [('4A Pit Liner', 1, 'Giữa mooc')]),
 (1, 'Mooc lùn 3 trục', [('4A Pit Liner', 2, 'Giữa mooc')]),
 (1, 'Mooc sàn 3 trục', [('4A Head Cover', 1, 'Giữa mooc')]),
 (1, 'Mooc sàn 3 trục', [('4A Head Cover', 2, 'Giữa mooc')]),
 (1, 'Mooc lùn 4 trục', [('4A Stay Ring', 1, 'Dưới'), ('4A Bottom Ring', 1, 'Chồng trên')]),
 (1, 'Mooc lùn 4 trục', [('4A Stay Ring', 2, 'Dưới'), ('4A Bottom Ring', 2, 'Chồng trên')]),
 (1, 'Mooc lùn 3 trục', [('4A Control Ring', 1, 'Dưới'), ('4A Foundation Ring', 1, 'Chồng trên'),
                          ('4A Foundation Ring', 2, 'Chồng trên')]),
 (1, 'Mooc 6 trục (thủy lực)', [('4A Main Shaft', 1, 'Giữa mooc')]),
 (1, 'Mooc 6 trục (thủy lực)', [('4A Runner', 1, 'Giữa mooc')]),
 (1, 'Mooc lùn 3 trục', [('4B Pit Liner', 1, 'Giữa mooc')]),
 (1, 'Mooc lùn 3 trục', [('4B Pit Liner', 2, 'Giữa mooc')]),
 (1, 'Mooc sàn 3 trục', [('4B Head Cover', 1, 'Giữa mooc')]),
 (1, 'Mooc sàn 3 trục', [('4B Head Cover', 2, 'Giữa mooc')]),
 (1, 'Mooc lùn 3 trục', [('4B Stay Ring', 1, 'Dưới'), ('4B Bottom Ring', 1, 'Chồng trên')]),
 (1, 'Mooc lùn 3 trục', [('4B Stay Ring', 2, 'Dưới'), ('4B Bottom Ring', 2, 'Chồng trên')]),
 (1, 'Mooc lùn 3 trục', [('4B Main Shaft', 1, 'Đầu mooc'), ('4B Control Ring', 1, 'Đuôi mooc')]),
 (1, 'Mooc lùn 4 trục', [('4B Runner', 1, 'Giữa mooc')]),
]
N = len(XE)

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

# ---------------- Chi tiết kiện
for j, h in enumerate(['Xe', 'Tổ máy', 'Kiện', 'Vị trí trên mooc', 'Dài (mm)', 'Rộng (mm)', 'Cao (mm)', 'GW (t)', 'Ghi chú'], 1):
    put(C, f'{chr(64 + j)}1', h, fill=HDR, al=CEN)
r = 2
for x, (_, mooc, pcs) in enumerate(XE, 1):
    for name, no, pos in pcs:
        L, W, H, G = K[name]
        vals = [x, name[:2], f'{name[3:]} #{no}', pos, L, W, H, G, NOTE.get(name, '')]
        for j, v in enumerate(vals, 1):
            put(C, f'{chr(64 + j)}{r}', v, fmt='#,##0' if 5 <= j <= 7 else ('#,##0.0' if j == 8 else None),
                al=CEN if j == 1 else None)
        r += 1
c1 = r - 1                                   # last detail row
CA, CD, CG, CH, CF = (f"'Chi tiết kiện'!${col}$2:${col}${c1}" for col in 'ADGHF')
for col, w in zip('ABCDEFGHI', (5, 8, 20, 15, 10, 10, 10, 9, 26)): C.column_dimensions[col].width = w
C.freeze_panes = 'A2'

# ---------------- Phân xe
P.merge_cells('A1:H1'); put(P, 'A1', f'Phương án {N} xe – Laos Thủy điện tổ máy 4A/4B (24 kiện)', font=FB, al=CEN)
hdr_rows = [('Số xe', None, '#,##0'), ('Tổng GW (t)', None, '#,##0.0'),
            ('Tổng GW theo danh sách khách hàng (t)', 498, '#,##0.0'), ('Kiểm tra tổng GW', None, None),
            ('Cao toàn bộ lớn nhất (mm)', None, '#,##0'), ('Rộng lớn nhất (mm)', None, '#,##0')]
for i, (lab, v, fmt) in enumerate(hdr_rows):
    rr = 2 + i; P.merge_cells(f'A{rr}:B{rr}'); put(P, f'A{rr}', lab, al=CEN); P[f'B{rr}'].border = BOX
    put(P, f'C{rr}', v, font=FB, fmt=fmt)

T0 = 9                                        # bảng loại mooc
P.merge_cells(f'A{T0}:B{T0}'); put(P, f'A{T0}', 'Loại mooc', fill=HDR, al=CEN); P[f'B{T0}'].border = BOX
for col, h in zip('CDE', ('Tải trọng hàng (t)', 'Cao sàn (mm)', 'Số xe')): put(P, f'{col}{T0}', h, fill=HDR, al=CEN)
for i, (nm, cap, deck) in enumerate(MOOC):
    rr = T0 + 1 + i; P.merge_cells(f'A{rr}:B{rr}'); put(P, f'A{rr}', nm, al=LFT); P[f'B{rr}'].border = BOX
    put(P, f'C{rr}', cap, fmt='#,##0'); put(P, f'D{rr}', deck, fmt='#,##0')
m0, m1 = T0 + 1, T0 + len(MOOC)
MT = f'$A${m0}:$A${m1}'

H0 = m1 + 2                                   # bảng xe
heads = ['Xe', 'Kiện xếp', 'Loại mooc', 'Số kiện', 'Tổng GW (t)', 'Tải trọng mooc (t)', 'Rộng lớn nhất (mm)', 'Cao toàn bộ (mm)']
for j, h in enumerate(heads, 1): put(P, f'{chr(64 + j)}{H0}', h, fill=HDR, al=CEN)
r0 = H0 + 1
for x, (_, mooc, pcs) in enumerate(XE, 1):
    rr = r0 + x - 1
    txt = ' + '.join(f'{n} #{no} ({K[n][3]}t)' for n, no, _ in pcs)
    put(P, f'A{rr}', x, al=CEN); put(P, f'B{rr}', txt, al=LFT); put(P, f'C{rr}', mooc, al=LFT)
    put(P, f'D{rr}', f'=COUNTIFS({CA},A{rr})', al=CEN)
    put(P, f'E{rr}', f'=SUMIFS({CH},{CA},A{rr})', fmt='#,##0.0')
    put(P, f'F{rr}', f'=INDEX($C${m0}:$C${m1},MATCH(C{rr},{MT},0))', fmt='#,##0')
    put(P, f'G{rr}', f'=_xlfn.MAXIFS({CF},{CA},A{rr})', fmt='#,##0')
    put(P, f'H{rr}', f'=INDEX($D${m0}:$D${m1},MATCH(C{rr},{MT},0))+MAX(_xlfn.MAXIFS({CG},{CA},A{rr}),'
                     f'SUMIFS({CG},{CA},A{rr},{CD},"Dưới")+SUMIFS({CG},{CA},A{rr},{CD},"Chồng trên"))', fmt='#,##0')
r1 = r0 + N - 1
for i in range(len(MOOC)):
    rr = m0 + i; put(P, f'E{rr}', f'=COUNTIFS($C${r0}:$C${r1},A{rr})', fmt='#,##0')
P['C2'].value = f'=COUNT(A{r0}:A{r1})'; P['C2'].fill = GRN
P['C3'].value = f'=SUM(E{r0}:E{r1})'
P['C5'].value = '=IF(ABS(C3-C4)<0.01,"OK","SAI")'
P['C6'].value = f'=MAX(H{r0}:H{r1})'; P['C7'].value = f'=MAX(G{r0}:G{r1})'
put(P, f'A{r1 + 1}', 'Tổng', font=FB, al=CEN); P.merge_cells(f'A{r1 + 1}:C{r1 + 1}')
for col in 'BC': P[f'{col}{r1 + 1}'].border = BOX
put(P, f'D{r1 + 1}', f'=SUM(D{r0}:D{r1})', font=FB, al=CEN)
put(P, f'E{r1 + 1}', f'=SUM(E{r0}:E{r1})', font=FB, fmt='#,##0.0')

n0 = r1 + 3
notes = [
 'Ghi chú',
 '1. Số liệu theo list khách hàng: mỗi SL là 1 kiện nguyên, GW đã gồm bao bì; 4B không có Foundation Ring. Main Shaft Ø = đường kính, chở nằm ngang.',
 f'2. Tải trọng hàng và cao sàn từng loại mooc (C{m0}:D{m1}) là giả định, sửa được; bỏ qua tải trục/cầu theo yêu cầu. Cần nhà xe xác nhận, nhất là mooc 6 trục chở Runner 4A 90 t.',
 '3. Ring xếp chồng: ring nặng nằm dưới, ring nhẹ chồng trên (Stay Ring + Bottom Ring; Control Ring + 2 Foundation Ring 4A).',
 '4. Xe 16: Main Shaft 4B đặt đầu mooc, Control Ring 4B đặt đuôi mooc, nối tiếp (dài 4.000 + 3.800 = 7.800 mm), không chồng.',
 '5. Cao toàn bộ = cao sàn + cao hàng, chưa tính gỗ kê (~100–150 mm). Trừ xe 8 (Main Shaft 4A rộng 1,7 m), mọi xe đều rộng > 2,5 m nên phải xin phép quá khổ; xe cao > 4,2 m cũng quá khổ. Xe 8, 9, 17 (≥ 45 t) xin phép thêm về tải trọng.',
 '6. Main Shaft chở nằm ngang trên gối kê chữ V, chằng chống lăn.',
]
for i, t in enumerate(notes):
    P.merge_cells(f'A{n0 + i}:H{n0 + i}')
    c = P[f'A{n0 + i}']; c.value = t; c.font = FB if i == 0 else F; c.alignment = LFT
    if i: P.row_dimensions[n0 + i].height = 27
for col, w in zip('ABCDEFGH', (6, 46, 22, 9, 12, 12, 13, 13)): P.column_dimensions[col].width = w
P.row_dimensions[H0].height = 27; P.freeze_panes = f'A{r0}'
wb.save('Laos_4A4B_phuong_an_xe.xlsx')
print('xe', N, 'detail rows', c1 - 1, 'rows', r0, r1)
