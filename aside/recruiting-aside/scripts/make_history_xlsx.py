# Derived from recruiting-automation (MIT) - see ../README.md
"""Create the cumulative candidate-history workbook (one sheet, table tblCandidates, result dropdown).

usage: python make_history_xlsx.py [후보이력.xlsx]   (needs openpyxl)
Upload the file to SharePoint/OneDrive, then point the Power Automate 'Add a row into a table' step at it.
"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo

COLS = [("추천일", 12), ("회차", 12), ("포지션", 12), ("순위", 6), ("후보", 12), ("현 직장", 20),
        ("경력(년)", 8), ("추천 사유 요약", 60), ("지원 가능성", 10), ("LinkedIn", 40),
        ("결과", 10), ("메모", 30), ("입력자", 10)]
RESULTS = "연락함,보류,제외,면접,채용"

out = sys.argv[1] if len(sys.argv) > 1 else "후보이력.xlsx"
wb = Workbook()
ws = wb.active
ws.title = "후보이력"
for i, (name, w) in enumerate(COLS, 1):
    ws.cell(1, i, name).font = Font(bold=True)
    ws.column_dimensions[ws.cell(1, i).column_letter].width = w
# one blank row so the table has a body; Power Automate appends below it
ws.append([""] * len(COLS))
tab = Table(displayName="tblCandidates", ref="A1:%s2" % ws.cell(1, len(COLS)).column_letter)
tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
ws.add_table(tab)
res_col = ws.cell(1, 11).column_letter
dv = DataValidation(type="list", formula1='"%s"' % RESULTS, allow_blank=True)
ws.add_data_validation(dv)
dv.add("%s2:%s5000" % (res_col, res_col))
yellow = PatternFill("solid", fgColor="FFF4C2")
for r in range(2, 302):
    ws["%s%d" % (res_col, r)].fill = yellow
    ws["H%d" % r].alignment = Alignment(wrap_text=True, vertical="top")
ws.freeze_panes = "A2"

g = wb.create_sheet("안내")
for line in ["매주 추천 후보가 '후보이력' 시트에 자동으로 누적됩니다.",
             "연락 후 노란 '결과' 칸에서 연락함/보류/제외/면접/채용 중 하나를 선택하고, 필요하면 메모와 입력자를 적어 주세요.",
             "한 번 추천된 후보는 다음 주부터 다시 추천되지 않습니다.",
             "열 이름과 표(tblCandidates) 이름은 바꾸지 마세요. 자동 기록이 멈춥니다."]:
    g.append([line])
g.column_dimensions["A"].width = 110
wb.save(out)
print("saved", out)
