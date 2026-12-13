"""Build powerbi/NHS_RTT_data.xlsx: one workbook with every table, for upload to Power BI Web.

Power BI Web turns one uploaded workbook into one semantic model, so all tables go in one file.
Each sheet holds an Excel Table (required for the import). Needs openpyxl (not in the standard library).
"""
import csv, datetime as dt, pathlib
from openpyxl import Workbook
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
wb = Workbook(); wb.remove(wb.active)


def add(name, header, rows):
    ws = wb.create_sheet(name)
    ws.append(header)
    for r in rows:
        ws.append(r)
    ref = f"A1:{chr(64 + len(header))}{len(rows) + 1}"
    t = Table(displayName=name, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=False)
    ws.add_table(t)
    return ws


def read(name, casts):
    rd = csv.reader(open(CLEAN / f"{name}.csv", encoding="utf-8-sig"))
    h = next(rd)
    return h, [[c(v) for c, v in zip(casts, row)] for row in rd]


h, rows = read("fact_rtt", [lambda v: dt.date.fromisoformat(v), str, str, str, int])
ws = add("fact_rtt", h, rows)
for cell in ws["A"][1:]:
    cell.number_format = "yyyy-mm-dd"
add("dim_provider", *read("dim_provider", [str, str]))
add("dim_specialty", *read("dim_specialty", [str, str]))
add("dim_band", *read("dim_band", [str, int]))

days, d = [], dt.date(2024, 11, 1)
while d <= dt.date(2026, 10, 31):
    days.append([d, d.year, d.month, d.strftime("%b"), d.strftime("%b %Y"), d.year * 12 + d.month])
    d += dt.timedelta(days=1)
ws = add("dim_date", ["Date", "Year", "Month Number", "Month Name", "Month Label", "Month Index"], days)
for cell in ws["A"][1:]:
    cell.number_format = "yyyy-mm-dd"
out = ROOT / "powerbi" / "NHS_RTT_data.xlsx"
wb.save(out)
print(out, f"{out.stat().st_size/1e6:.1f} MB", {s.title: s.max_row - 1 for s in wb})
