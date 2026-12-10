import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.comments import Comment

F = 'Arial'
BLUE = Font(name=F, color='0000FF'); BLK = Font(name=F); BOLD = Font(name=F, bold=True)
GRN = Font(name=F, color='008000')
HDR = PatternFill('solid', fgColor='D9E1F2'); YEL = PatternFill('solid', fgColor='FFFF00')
thin = Side(style='thin', color='999999'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical='center', horizontal='center')
LEFT = Alignment(wrap_text=True, vertical='center')

wb = openpyxl.Workbook()
# ------------------------------------------------------------------ Assumptions
A = wb.active; A.title = 'Gia dinh'
A['A1'] = 'GIẢ ĐỊNH – loại moóc và giới hạn tuyến (ô chữ xanh = nhập/sửa được)'; A['A1'].font = Font(name=F, bold=True, size=12)
hdr = ['Loại moóc', 'Chiều cao sàn (mm)', 'Bề rộng sàn (mm)', 'Tải trọng hàng (t)', 'Chiều dài sàn hữu ích (mm)', 'Ghi chú']
for j, h in enumerate(hdr, 1):
    c = A.cell(row=3, column=j, value=h); c.font = BOLD; c.fill = HDR; c.alignment = WRAP; c.border = BOX
trailers = [
    ('Sàn phẳng 3 trục', 1550, 2500, 30, 12000, 'Sơ mi rơ moóc sàn phẳng 40ft; hàng nhẹ, thấp'),
    ('Lowbed 3 trục', 900, 3000, 40, 9000, 'Mooc lùn cổ ngỗng 3 trục; hàng cao (pit liner, stay ring)'),
    ('Lowbed 4 trục', 900, 3000, 60, 9000, 'Mooc lùn cổ ngỗng 4 trục; hàng nặng 40–60 t'),
    ('Module thủy lực', 1150, 3000, None, 12000, 'Rơ moóc thủy lực module (THP/Goldhofer); tải theo số dòng trục, xem B14:B15'),
]
for i, t in enumerate(trailers):
    r = 4 + i
    for j, v in enumerate(t, 1):
        c = A.cell(row=r, column=j, value=v); c.border = BOX
        c.font = BLUE if j in (2, 3, 4, 5) else BLK
        c.alignment = LEFT if j in (1, 6) else WRAP
A['D7'] = '=Ke_hoach_note'  # placeholder replaced below
A['D7'] = 'theo dòng trục'; A['D7'].font = BLK
lim = [
    (10, 'Tĩnh không tuyến đường (mm)', 4750, 'Giả định 4.75 m (tĩnh không cầu vượt/đường dây thường gặp) – cần khảo sát tuyến thực tế'),
    (11, 'Chiều cao xếp hàng cho phép không cần phép (mm)', 4200, 'TT 46/2015/TT-BGTVT (VN); tuyến Lào cần kiểm tra'),
    (12, 'Bề rộng cho phép không cần phép (mm)', 2500, 'TT 46/2015/TT-BGTVT (VN)'),
    (13, 'Chiều cao kê/chèn lót dưới hàng (mm)', 100, 'Gỗ kê, giá đỡ (cradle)'),
    (14, 'Tải cho phép mỗi dòng trục module (t)', 14, 'Gồm cả tự trọng module; theo cầu yếu nhất trên tuyến – cần kiểm tra'),
    (15, 'Tự trọng mỗi dòng trục module (t)', 3.5, 'Tham khảo THP/SL'),
]
for r, name, v, note in lim:
    A.cell(row=r, column=1, value=name).font = BLK
    c = A.cell(row=r, column=2, value=v); c.font = BLUE; c.fill = YEL
    A.cell(row=r, column=6, value=note).font = Font(name=F, italic=True, color='666666')
A['A9'] = 'Giới hạn tuyến'; A['A9'].font = BOLD
A.column_dimensions['A'].width = 44
for col, w in zip('BCDEF', (16, 16, 16, 18, 70)): A.column_dimensions[col].width = w

# ------------------------------------------------------------------ Plan
P = wb.create_sheet('Ke hoach')
P['A1'] = 'KẾ HOẠCH VẬN CHUYỂN HÀNG SIÊU TRƯỜNG SIÊU TRỌNG – LAOS 4A / 4B'; P['A1'].font = Font(name=F, bold=True, size=12)
P['A2'] = 'Nguồn số liệu: Laos_4A4B_project_oversize_heavy_cargo_list_EN.xlsx (khách hàng gửi). Ô chữ xanh = nhập/sửa được.'
P['A2'].font = Font(name=F, italic=True, color='666666')
cols = ['Tổ máy', 'No.', 'Cấu kiện', 'SL (kiện)', 'GW/kiện (t)', 'Tổng GW (t)',
        'Dài khi chở (mm)', 'Rộng khi chở (mm)', 'Cao khi chở (mm)', 'Cách xếp',
        'Loại moóc', 'Kiện/chuyến', 'Xếp chồng?', 'Số chuyến', 'Tải/chuyến (t)',
        'Số dòng trục (module)', 'Tải trọng moóc (t)', 'Kiểm tra tải',
        'Cao sàn (mm)', 'Cao toàn bộ (mm)', 'Rộng toàn bộ (mm)',
        'Kiểm tra tĩnh không', 'Giấy phép quá khổ', 'Ghi chú']
HR = 4
for j, h in enumerate(cols, 1):
    c = P.cell(row=HR, column=j, value=h); c.font = BOLD; c.fill = HDR; c.alignment = WRAP; c.border = BOX
P.row_dimensions[HR].height = 45

# (unit, no, name, qty, gw, L, W, H, how, trailer, per_trip, stack, note)
items = [
 ('4A', 1, 'Pit Liner', 2, 8, 7700, 3750, 3500, 'Nằm, 1 nửa/chuyến', 'Lowbed 3 trục', 1, 'Không', 'Hàng cao 3.5 m → phải dùng mooc lùn; cao toàn bộ ~4.5 m'),
 ('4A', 2, 'Head Cover', 2, 28, 7100, 3550, 1500, 'Nằm', 'Sàn phẳng 3 trục', 1, 'Không', 'Chi tiết gia công – không xếp chồng'),
 ('4A', 3, 'Bottom Ring', 2, 8, 6300, 3150, 450, '2 nửa xếp chồng', 'Sàn phẳng 3 trục', 2, 'Có', 'Xếp chồng 2 nửa, kê gỗ'),
 ('4A', 4, 'Control Ring', 1, 9, 5800, 5400, 900, 'Nằm phẳng', 'Sàn phẳng 3 trục', 1, 'Không', 'Rộng 5.4 m – cần hộ tống, xin phép quá khổ đặc biệt; xem khả năng chở nghiêng trên giá'),
 ('4A', 5, 'Stay Ring', 2, 32, 8200, 4100, 3000, 'Nằm, 1 nửa/chuyến', 'Lowbed 3 trục', 1, 'Không', 'Rộng 4.1 m'),
 ('4A', 6, 'Foundation Ring', 2, 9, 6700, 3350, 1000, '2 nửa xếp chồng', 'Sàn phẳng 3 trục', 2, 'Có', 'Xếp chồng 2 nửa, kê gỗ'),
 ('4A', 7, 'Main Shaft', 1, 56, 4400, 1700, 1700, 'Nằm ngang trên giá đỡ', 'Module thủy lực', 1, 'Không', 'Ø1700 x 4400; tải tập trung lớn trên chiều dài ngắn → dùng module'),
 ('4A', 8, 'Runner', 1, 90, 5100, 5100, 3100, 'Nằm, trục đứng', 'Module thủy lực', 1, 'Không', 'Ø5100 – rộng 5.1 m, kiện nặng nhất'),
 ('4B', 1, 'Pit Liner', 2, 5, 6300, 3150, 3500, 'Nằm, 1 nửa/chuyến', 'Lowbed 3 trục', 1, 'Không', 'Hàng cao 3.5 m → mooc lùn'),
 ('4B', 2, 'Head Cover', 2, 19, 5600, 2800, 1500, 'Nằm', 'Sàn phẳng 3 trục', 1, 'Không', 'Chi tiết gia công – không xếp chồng'),
 ('4B', 3, 'Bottom Ring', 2, 5, 5400, 2700, 500, '2 nửa xếp chồng', 'Sàn phẳng 3 trục', 2, 'Có', 'Xếp chồng 2 nửa, kê gỗ'),
 ('4B', 4, 'Control Ring', 1, 5, 3800, 3500, 800, 'Nằm phẳng', 'Sàn phẳng 3 trục', 1, 'Không', 'Có thể ghép chung chuyến với Bottom Ring 4B nếu chấp nhận xếp chồng → bớt 1 chuyến'),
 ('4B', 5, 'Stay Ring', 2, 20, 6500, 3250, 3000, 'Nằm, 1 nửa/chuyến', 'Lowbed 3 trục', 1, 'Không', 'Cao 3.0 m → mooc lùn'),
 ('4B', 6, 'Main Shaft', 1, 25, 4000, 1600, 1600, 'Nằm ngang trên giá đỡ', 'Lowbed 3 trục', 1, 'Không', 'Ø1600 x 4000'),
 ('4B', 7, 'Runner', 1, 45, 4100, 4100, 2500, 'Nằm, trục đứng', 'Lowbed 4 trục', 1, 'Không', 'Ø4100 – rộng 4.1 m'),
]
TR = "'Gia dinh'!$A$4:$A$7"
def look(col, r): return f"INDEX('Gia dinh'!${col}$4:${col}$7,MATCH($K{r},{TR},0))"
first = HR + 1
for i, it in enumerate(items):
    r = first + i
    unit, no, name, qty, gw, L, W, H, how, tr, per, stack, note = it
    vals = {
        1: unit, 2: no, 3: name, 4: qty, 5: gw, 6: f'=D{r}*E{r}', 7: L, 8: W, 9: H, 10: how,
        11: tr, 12: per, 13: stack,
        14: f'=ROUNDUP(D{r}/L{r},0)',
        15: f'=E{r}*L{r}',
        16: f"=IF(K{r}=\"Module thủy lực\",ROUNDUP(O{r}/('Gia dinh'!$B$14-'Gia dinh'!$B$15),0),\"\")",
        17: f"=IF(K{r}=\"Module thủy lực\",P{r}*('Gia dinh'!$B$14-'Gia dinh'!$B$15),{look('D', r)})",
        18: f'=IF(O{r}<=Q{r},"OK","QUÁ TẢI")',
        19: f'={look("B", r)}',
        20: f"=S{r}+'Gia dinh'!$B$13+IF(M{r}=\"Có\",I{r}*L{r},I{r})",
        21: f'=MAX(H{r},{look("C", r)})',
        22: f"=IF(T{r}<='Gia dinh'!$B$10,\"OK\",\"VƯỢT TĨNH KHÔNG\")",
        23: f"=IF(OR(T{r}>'Gia dinh'!$B$11,U{r}>'Gia dinh'!$B$12),\"Cần phép\",\"Không\")",
        24: note,
    }
    for j, v in vals.items():
        c = P.cell(row=r, column=j, value=v); c.border = BOX
        c.alignment = LEFT if j in (3, 10, 11, 24) else WRAP
        c.font = BLUE if j in (4, 5, 7, 8, 9, 11, 12, 13) else BLK
    for j in (6, 15, 17): P.cell(row=r, column=j).number_format = '0.0'
    for j in (7, 8, 9, 19, 20, 21): P.cell(row=r, column=j).number_format = '#,##0'
last = first + len(items) - 1
tr_list = '"Sàn phẳng 3 trục,Lowbed 3 trục,Lowbed 4 trục,Module thủy lực"'
dv = DataValidation(type='list', formula1=tr_list, allow_blank=False); P.add_data_validation(dv); dv.add(f'K{first}:K{last}')
dv2 = DataValidation(type='list', formula1='"Có,Không"'); P.add_data_validation(dv2); dv2.add(f'M{first}:M{last}')
tot = last + 1
P.cell(row=tot, column=3, value='TỔNG').font = BOLD
for col in ('D', 'F', 'N'):
    c = P[f'{col}{tot}']; c.value = f'=SUM({col}{first}:{col}{last})'; c.font = BOLD; c.border = BOX
P[f'F{tot}'].number_format = '0.0'
red = PatternFill('solid', fgColor='F8CBAD'); org = PatternFill('solid', fgColor='FCE4D6')
P.conditional_formatting.add(f'R{first}:R{last}', FormulaRule(formula=[f'R{first}<>"OK"'], fill=red))
P.conditional_formatting.add(f'V{first}:V{last}', FormulaRule(formula=[f'V{first}<>"OK"'], fill=red))
P.conditional_formatting.add(f'W{first}:W{last}', FormulaRule(formula=[f'W{first}="Cần phép"'], fill=org))
P[f'H{first+7}'].comment = Comment('Runner: đường kính Ø5100 khi nằm → dài = rộng = 5100', 'VGT')
P[f'I{first+6}'].comment = Comment('Main shaft chở nằm ngang: 4400 là chiều dài trục, cao = đường kính 1700', 'VGT')
widths = [7, 5, 16, 7, 8, 8, 9, 9, 9, 17, 18, 8, 8, 8, 9, 9, 9, 9, 8, 9, 9, 12, 11, 55]
for j, w in enumerate(widths, 1): P.column_dimensions[openpyxl.utils.get_column_letter(j)].width = w
P.freeze_panes = P.cell(row=first, column=4)

# ------------------------------------------------------------------ Summary
S = wb.create_sheet('Tong hop')
S['A1'] = 'TỔNG HỢP SỐ CHUYẾN THEO LOẠI MOÓC'; S['A1'].font = Font(name=F, bold=True, size=12)
for j, h in enumerate(['Loại moóc', 'Chuyến 4A', 'Chuyến 4B', 'Tổng chuyến', 'Tấn hàng 4A', 'Tấn hàng 4B', 'Tổng tấn'], 1):
    c = S.cell(row=3, column=j, value=h); c.font = BOLD; c.fill = HDR; c.alignment = WRAP; c.border = BOX
rng = lambda col: f"'Ke hoach'!${col}${first}:${col}${last}"
for i, t in enumerate(trailers):
    r = 4 + i
    S.cell(row=r, column=1, value=f"='Gia dinh'!A{4+i}").font = GRN
    S.cell(row=r, column=2, value=f'=SUMIFS({rng("N")},{rng("K")},$A{r},{rng("A")},"4A")')
    S.cell(row=r, column=3, value=f'=SUMIFS({rng("N")},{rng("K")},$A{r},{rng("A")},"4B")')
    S.cell(row=r, column=4, value=f'=B{r}+C{r}')
    S.cell(row=r, column=5, value=f'=SUMIFS({rng("F")},{rng("K")},$A{r},{rng("A")},"4A")')
    S.cell(row=r, column=6, value=f'=SUMIFS({rng("F")},{rng("K")},$A{r},{rng("A")},"4B")')
    S.cell(row=r, column=7, value=f'=E{r}+F{r}')
    for j in range(1, 8):
        S.cell(row=r, column=j).border = BOX
        if j > 1: S.cell(row=r, column=j).font = BLK
    for j in (5, 6, 7): S.cell(row=r, column=j).number_format = '0.0'
r = 8
S.cell(row=r, column=1, value='TỔNG').font = BOLD
for j, col in enumerate('BCDEFG', 2):
    c = S.cell(row=r, column=j, value=f'=SUM({col}4:{col}7)'); c.font = BOLD; c.border = BOX
    if j >= 5: c.number_format = '0.0'
S['A10'] = 'Số chuyến cần xin phép quá khổ'; S['D10'] = f"=SUMIFS({rng('N')},{rng('W')},\"Cần phép\")"
S['A11'] = 'Số chuyến vượt tĩnh không giả định'; S['D11'] = f"=SUMIFS({rng('N')},{rng('V')},\"VƯỢT TĨNH KHÔNG\")"
S['A12'] = 'Kiện rộng nhất (mm)'; S['D12'] = f"=MAX({rng('U')})"
S['A13'] = 'Kiện cao nhất khi đã chất lên moóc (mm)'; S['D13'] = f"=MAX({rng('T')})"
for a in ('A10', 'A11', 'A12', 'A13'): S[a].font = BLK
for a in ('D12', 'D13'): S[a].number_format = '#,##0'
S.column_dimensions['A'].width = 40
for col in 'BCDEFG': S.column_dimensions[col].width = 13
wb.move_sheet('Tong hop', offset=-2)
wb.active = 0
wb.save('/home/user/Strength-Material/Laos_4A4B_transport_plan.xlsx')
print('saved')
