import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter as CL

F = 'Arial'
BLUE = Font(name=F, color='0000FF'); BLK = Font(name=F); BOLD = Font(name=F, bold=True)
GRN = Font(name=F, color='008000'); NOTE = Font(name=F, italic=True, color='666666')
HDR = PatternFill('solid', fgColor='D9E1F2'); YEL = PatternFill('solid', fgColor='FFFF00')
thin = Side(style='thin', color='999999'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical='center', horizontal='center')
LEFT = Alignment(wrap_text=True, vertical='center')
RED = PatternFill('solid', fgColor='F8CBAD'); ORG = PatternFill('solid', fgColor='FCE4D6')

def header(ws, row, names, h=45):
    for j, n in enumerate(names, 1):
        c = ws.cell(row=row, column=j, value=n); c.font = BOLD; c.fill = HDR; c.alignment = WRAP; c.border = BOX
    ws.row_dimensions[row].height = h

wb = openpyxl.Workbook()
# ============================================================ Gia dinh
A = wb.active; A.title = 'Gia dinh'
A['A1'] = 'GIẢ ĐỊNH – loại moóc và giới hạn (ô chữ xanh = nhập/sửa được)'; A['A1'].font = Font(name=F, bold=True, size=12)
header(A, 3, ['Loại moóc', 'Chiều cao sàn (mm)', 'Bề rộng sàn (mm)', 'Tải trọng hàng (t)', 'Chiều dài sàn hữu ích (mm)', 'Ghi chú'])
trailers = [
    ('Sàn phẳng 3 trục', 1550, 2500, 30, 12000, 'Sơ mi rơ moóc sàn phẳng 40ft'),
    ('Lowbed 3 trục', 900, 3000, 40, 9000, 'Mooc lùn cổ ngỗng 3 trục'),
    ('Lowbed 4 trục', 900, 3000, 60, 9000, 'Mooc lùn cổ ngỗng 4 trục'),
    ('Module thủy lực', 1150, 3000, 100, 12000, 'Rơ moóc thủy lực module – giả định đủ dòng trục (bỏ qua giới hạn cầu theo yêu cầu)'),
]
for i, t in enumerate(trailers):
    for j, v in enumerate(t, 1):
        c = A.cell(row=4 + i, column=j, value=v); c.border = BOX
        c.font = BLUE if j in (2, 3, 4, 5) else BLK
        c.alignment = LEFT if j in (1, 6) else WRAP
A['A9'] = 'Giới hạn'; A['A9'].font = BOLD
lim = [(10, 'Tĩnh không tuyến đường (mm)', 4750, 'Giả định – cần khảo sát tuyến thực tế'),
       (11, 'Chiều cao xếp hàng không cần phép (mm)', 4200, 'TT 46/2015/TT-BGTVT (VN)'),
       (12, 'Bề rộng không cần phép (mm)', 2500, 'TT 46/2015/TT-BGTVT (VN)'),
       (13, 'Kê/chèn lót dưới hàng (mm)', 100, 'Gỗ kê, giá đỡ'),
       (14, 'Kê giữa các lớp khi xếp chồng (mm)', 50, 'Gỗ kê giữa 2 kiện chồng nhau')]
for r, n, v, note in lim:
    A.cell(row=r, column=1, value=n).font = BLK
    c = A.cell(row=r, column=2, value=v); c.font = BLUE; c.fill = YEL
    A.cell(row=r, column=6, value=note).font = NOTE
A.column_dimensions['A'].width = 40
for col, w in zip('BCDEF', (16, 16, 16, 18, 70)): A.column_dimensions[col].width = w

# ============================================================ Danh sach hang
K = wb.create_sheet('Danh sach hang')
K['A1'] = 'DANH SÁCH HÀNG (theo file khách hàng – mỗi SL là 1 kiện nguyên)'; K['A1'].font = Font(name=F, bold=True, size=12)
header(K, 3, ['Mã kiện', 'Tổ máy', 'Cấu kiện', 'SL (kiện)', 'GW/kiện (t)', 'Tổng GW (t)',
              'Dài khi chở (mm)', 'Rộng khi chở (mm)', 'Cao khi chở (mm)', 'Xếp chồng được?',
              'Số kiện đã xếp chuyến', 'Kiểm tra', 'Ghi chú'])
items = [
 ('4A', 'Pit Liner', 2, 8, 7700, 3750, 3500, 'Không', 'Cao 3.5 m'),
 ('4A', 'Head Cover', 2, 28, 7100, 3550, 1500, 'Không', 'Chi tiết gia công'),
 ('4A', 'Bottom Ring', 2, 8, 6300, 3150, 450, 'Có', ''),
 ('4A', 'Control Ring', 1, 9, 5800, 5400, 900, 'Có', 'Rộng 5.4 m'),
 ('4A', 'Stay Ring', 2, 32, 8200, 4100, 3000, 'Có', ''),
 ('4A', 'Foundation Ring', 2, 9, 6700, 3350, 1000, 'Có', ''),
 ('4A', 'Main Shaft', 1, 56, 4400, 1700, 1700, 'Không', 'Ø1700 x 4400, chở nằm ngang'),
 ('4A', 'Runner', 1, 90, 5100, 5100, 3100, 'Không', 'Ø5100 x 3100'),
 ('4B', 'Pit Liner', 2, 5, 6300, 3150, 3500, 'Không', 'Cao 3.5 m'),
 ('4B', 'Head Cover', 2, 19, 5600, 2800, 1500, 'Không', 'Chi tiết gia công'),
 ('4B', 'Bottom Ring', 2, 5, 5400, 2700, 500, 'Có', ''),
 ('4B', 'Control Ring', 1, 5, 3800, 3500, 800, 'Có', ''),
 ('4B', 'Stay Ring', 2, 20, 6500, 3250, 3000, 'Có', ''),
 ('4B', 'Main Shaft', 1, 25, 4000, 1600, 1600, 'Không', 'Ø1600 x 4000, chở nằm ngang'),
 ('4B', 'Runner', 1, 45, 4100, 4100, 2500, 'Không', 'Ø4100 x 2500'),
]
k0 = 4; k1 = k0 + len(items) - 1
for i, (u, n, q, gw, L, W, H, st, note) in enumerate(items):
    r = k0 + i
    row = {1: f'=B{r}&" "&C{r}', 2: u, 3: n, 4: q, 5: gw, 6: f'=D{r}*E{r}', 7: L, 8: W, 9: H, 10: st,
           11: None, 12: f'=IF(K{r}=D{r},"OK","THIẾU/THỪA")', 13: note}
    for j, v in row.items():
        c = K.cell(row=r, column=j, value=v); c.border = BOX
        c.font = BLUE if j in (2, 3, 4, 5, 7, 8, 9, 10) else BLK
        c.alignment = LEFT if j in (3, 13) else WRAP
    K.cell(row=r, column=6).number_format = '0.0'
    for j in (7, 8, 9): K.cell(row=r, column=j).number_format = '#,##0'
K.cell(row=k1 + 1, column=3, value='TỔNG').font = BOLD
for col in 'DF':
    c = K[f'{col}{k1+1}']; c.value = f'=SUM({col}{k0}:{col}{k1})'; c.font = BOLD; c.border = BOX
K[f'F{k1+1}'].number_format = '0.0'
K.conditional_formatting.add(f'L{k0}:L{k1}', FormulaRule(formula=[f'L{k0}<>"OK"'], fill=RED))
for j, w in enumerate([20, 7, 16, 7, 8, 9, 9, 9, 9, 9, 10, 11, 30], 1): K.column_dimensions[CL(j)].width = w

# ============================================================ Chuyen
C = wb.create_sheet('Chuyen')
C['A1'] = 'KẾ HOẠCH CHUYẾN – mỗi dòng là 1 chuyến; kiện 1 nằm dưới, kiện 2–3 xếp chồng lên trên (ô chữ xanh sửa được)'
C['A1'].font = Font(name=F, bold=True, size=12)
cols = ['Chuyến', 'Tổ máy', 'Loại moóc',
        'Kiện 1 (dưới)', 'SL 1', 'Kiện 2', 'SL 2', 'Kiện 3', 'SL 3',
        'Tải chuyến (t)', 'Tải trọng moóc (t)', 'Kiểm tra tải',
        'Cao chồng hàng (mm)', 'Cao toàn bộ (mm)', 'Rộng toàn bộ (mm)', 'Dài hàng dài nhất (mm)',
        'Kiểm tra tĩnh không', 'Giấy phép quá khổ', 'Ghi chú']
header(C, 3, cols)
trips = [
 ('4A', 'Lowbed 3 trục', [('Pit Liner', 1)], ''),
 ('4A', 'Lowbed 3 trục', [('Pit Liner', 1)], ''),
 ('4A', 'Sàn phẳng 3 trục', [('Head Cover', 1)], ''),
 ('4A', 'Sàn phẳng 3 trục', [('Head Cover', 1)], ''),
 ('4A', 'Lowbed 3 trục', [('Stay Ring', 1), ('Bottom Ring', 1)], 'Bottom Ring chồng lên Stay Ring; tải sát 40 t'),
 ('4A', 'Lowbed 3 trục', [('Stay Ring', 1), ('Bottom Ring', 1)], 'Bottom Ring chồng lên Stay Ring; tải sát 40 t'),
 ('4A', 'Lowbed 3 trục', [('Control Ring', 1), ('Foundation Ring', 2)], 'Control Ring dưới cùng; rộng 5.4 m'),
 ('4A', 'Module thủy lực', [('Main Shaft', 1)], 'Tải tập trung trên 4.4 m'),
 ('4A', 'Module thủy lực', [('Runner', 1)], 'Rộng 5.1 m'),
 ('4B', 'Lowbed 3 trục', [('Pit Liner', 1)], ''),
 ('4B', 'Lowbed 3 trục', [('Pit Liner', 1)], ''),
 ('4B', 'Sàn phẳng 3 trục', [('Head Cover', 1)], ''),
 ('4B', 'Sàn phẳng 3 trục', [('Head Cover', 1)], ''),
 ('4B', 'Lowbed 3 trục', [('Stay Ring', 1), ('Bottom Ring', 1)], 'Bottom Ring chồng lên Stay Ring'),
 ('4B', 'Lowbed 3 trục', [('Stay Ring', 1), ('Bottom Ring', 1)], 'Bottom Ring chồng lên Stay Ring'),
 ('4B', 'Sàn phẳng 3 trục', [('Control Ring', 1)], 'Có thể đi chung với Main Shaft 4B (đặt nối tiếp trên lowbed) → bớt 1 chuyến'),
 ('4B', 'Lowbed 3 trục', [('Main Shaft', 1)], ''),
 ('4B', 'Lowbed 4 trục', [('Runner', 1)], 'Rộng 4.1 m'),
]
c0 = 4; c1 = c0 + len(trips) - 1
KEYS = f"'Danh sach hang'!$A${k0}:$A${k1}"
def lk(col, r, nc):   # value of item column for kiện in column nc of trip row r
    return f"IFERROR(INDEX('Danh sach hang'!${col}${k0}:${col}${k1},MATCH($B{r}&\" \"&{nc}{r},{KEYS},0)),0)"
TR = "'Gia dinh'!$A$4:$A$7"
def tl(col, r): return f"INDEX('Gia dinh'!${col}$4:${col}$7,MATCH($C{r},{TR},0))"
for i, (u, tr, load, note) in enumerate(trips):
    r = c0 + i
    v = {1: i + 1, 2: u, 3: tr}
    for p, (n, q) in enumerate(load):
        v[4 + 2 * p] = n; v[5 + 2 * p] = q
    v[10] = '=' + '+'.join(f'{s}{r}*{lk("E", r, n)}' for n, s in (('D', 'E'), ('F', 'G'), ('H', 'I')))
    v[11] = f'={tl("D", r)}'
    v[12] = f'=IF(J{r}<=K{r},"OK","QUÁ TẢI")'
    v[13] = ('=' + '+'.join(f'{s}{r}*{lk("I", r, n)}' for n, s in (('D', 'E'), ('F', 'G'), ('H', 'I')))
             + f"+'Gia dinh'!$B$14*MAX(0,E{r}+G{r}+I{r}-1)")
    v[14] = f"={tl('B', r)}+'Gia dinh'!$B$13+M{r}"
    v[15] = f'=MAX({tl("C", r)},{lk("H", r, "D")},{lk("H", r, "F")},{lk("H", r, "H")})'
    v[16] = f'=MAX({lk("G", r, "D")},{lk("G", r, "F")},{lk("G", r, "H")})'
    v[17] = f"=IF(N{r}<='Gia dinh'!$B$10,\"OK\",\"VƯỢT TĨNH KHÔNG\")"
    v[18] = f"=IF(OR(N{r}>'Gia dinh'!$B$11,O{r}>'Gia dinh'!$B$12),\"Cần phép\",\"Không\")"
    v[19] = note
    for j in range(1, 20):
        c = C.cell(row=r, column=j, value=v.get(j)); c.border = BOX
        c.font = BLUE if j in (2, 3, 4, 5, 6, 7, 8, 9) else BLK
        c.alignment = LEFT if j in (3, 4, 6, 8, 19) else WRAP
    for j in (10, 11): C.cell(row=r, column=j).number_format = '0.0'
    for j in (13, 14, 15, 16): C.cell(row=r, column=j).number_format = '#,##0'
names = sorted({it[1] for it in items})
dvn = DataValidation(type='list', formula1='"' + ','.join(names) + '"', allow_blank=True); C.add_data_validation(dvn)
for col in 'DFH': dvn.add(f'{col}{c0}:{col}{c1+10}')
dvt = DataValidation(type='list', formula1='"' + ','.join(t[0] for t in trailers) + '"'); C.add_data_validation(dvt); dvt.add(f'C{c0}:C{c1+10}')
dvu = DataValidation(type='list', formula1='"4A,4B"'); C.add_data_validation(dvu); dvu.add(f'B{c0}:B{c1+10}')
C.conditional_formatting.add(f'L{c0}:L{c1}', FormulaRule(formula=[f'L{c0}<>"OK"'], fill=RED))
C.conditional_formatting.add(f'Q{c0}:Q{c1}', FormulaRule(formula=[f'Q{c0}<>"OK"'], fill=RED))
C.conditional_formatting.add(f'R{c0}:R{c1}', FormulaRule(formula=[f'R{c0}="Cần phép"'], fill=ORG))
C.cell(row=c1 + 1, column=3, value='TỔNG').font = BOLD
c = C[f'A{c1+1}']; c.value = f'=COUNT(A{c0}:A{c1})'; c.font = BOLD
c = C[f'J{c1+1}']; c.value = f'=SUM(J{c0}:J{c1})'; c.font = BOLD; c.number_format = '0.0'
for j, w in enumerate([8, 7, 17, 15, 5, 15, 5, 15, 5, 9, 9, 9, 10, 10, 10, 10, 12, 11, 48], 1): C.column_dimensions[CL(j)].width = w
C.freeze_panes = 'D4'

# coverage check back in item list
TRG = lambda col: f"Chuyen!${col}${c0}:${col}${c1}"
for r in range(k0, k1 + 1):
    K.cell(row=r, column=11, value='=' + '+'.join(
        f'SUMIFS({TRG(q)},{TRG("B")},$B{r},{TRG(n)},$C{r})' for n, q in (('D', 'E'), ('F', 'G'), ('H', 'I')))).font = BLK

# ============================================================ Tong hop
S = wb.create_sheet('Tong hop')
S['A1'] = 'TỔNG HỢP SỐ CHUYẾN THEO LOẠI MOÓC'; S['A1'].font = Font(name=F, bold=True, size=12)
header(S, 3, ['Loại moóc', 'Chuyến 4A', 'Chuyến 4B', 'Tổng chuyến', 'Tấn hàng 4A', 'Tấn hàng 4B', 'Tổng tấn'])
for i in range(len(trailers)):
    r = 4 + i
    S.cell(row=r, column=1, value=f"='Gia dinh'!A{4+i}").font = GRN
    S.cell(row=r, column=2, value=f'=COUNTIFS({TRG("C")},$A{r},{TRG("B")},"4A")')
    S.cell(row=r, column=3, value=f'=COUNTIFS({TRG("C")},$A{r},{TRG("B")},"4B")')
    S.cell(row=r, column=4, value=f'=B{r}+C{r}')
    S.cell(row=r, column=5, value=f'=SUMIFS({TRG("J")},{TRG("C")},$A{r},{TRG("B")},"4A")')
    S.cell(row=r, column=6, value=f'=SUMIFS({TRG("J")},{TRG("C")},$A{r},{TRG("B")},"4B")')
    S.cell(row=r, column=7, value=f'=E{r}+F{r}')
    for j in range(1, 8):
        S.cell(row=r, column=j).border = BOX
        if j > 1: S.cell(row=r, column=j).font = BLK
        if j >= 5: S.cell(row=r, column=j).number_format = '0.0'
S['A8'] = 'TỔNG'; S['A8'].font = BOLD
for j, col in enumerate('BCDEFG', 2):
    c = S.cell(row=8, column=j, value=f'=SUM({col}4:{col}7)'); c.font = BOLD; c.border = BOX
    if j >= 5: c.number_format = '0.0'
S['A10'] = 'Kiểm tra tổng tấn = danh sách hàng'; S['D10'] = f"=IF(ABS(G8-'Danh sach hang'!F{k1+1})<0.001,\"OK\",\"LỆCH\")"
S['A11'] = 'Kiện chưa xếp chuyến / xếp thừa'; S['D11'] = f"=COUNTIF('Danh sach hang'!L{k0}:L{k1},\"<>OK\")"
S['A12'] = 'Chuyến cần xin phép quá khổ'; S['D12'] = f'=COUNTIF({TRG("R")},"Cần phép")'
S['A13'] = 'Chuyến vượt tĩnh không giả định'; S['D13'] = f'=COUNTIF({TRG("Q")},"<>OK")'
S['A14'] = 'Chuyến quá tải moóc'; S['D14'] = f'=COUNTIF({TRG("L")},"<>OK")'
S['A15'] = 'Cao toàn bộ lớn nhất (mm)'; S['D15'] = f'=MAX({TRG("N")})'; S['D15'].number_format = '#,##0'
S['A16'] = 'Rộng toàn bộ lớn nhất (mm)'; S['D16'] = f'=MAX({TRG("O")})'; S['D16'].number_format = '#,##0'
for r in range(10, 17): S[f'A{r}'].font = BLK; S[f'D{r}'].font = BLK
S.column_dimensions['A'].width = 38
for col in 'BCDEFG': S.column_dimensions[col].width = 13
wb.move_sheet('Tong hop', offset=-3)
wb.active = 0
wb.save('/home/user/Strength-Material/Laos_4A4B_transport_plan.xlsx')
print('saved')
