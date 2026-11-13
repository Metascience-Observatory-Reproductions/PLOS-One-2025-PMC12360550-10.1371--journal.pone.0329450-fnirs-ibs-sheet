"""Transcribe the three sheets of sources/pone.0329450.s001.xlsx (the paper's S1 File) to CSV.

Writes PMC12360550-fnirs-ibs-sheet.csv (sheet "IBS"), behavioral_data.csv ("Behavioral data") and
basic_information.csv ("Basic information of participan"). Each CSV is the sheet cell grid: row i of
the CSV is row i of the sheet, column j is column j (A, B, ...), with no header row added. Numbers
are written with repr(float), which reproduces the stored 15 significant digits. Needs openpyxl.
"""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
wb = openpyxl.load_workbook(HERE / "sources" / "pone.0329450.s001.xlsx", data_only=True)
for sheet, out in (("IBS", "PMC12360550-fnirs-ibs-sheet.csv"), ("Behavioral data", "behavioral_data.csv"),
                   ("Basic information of participan", "basic_information.csv")):
    ws = wb[sheet]
    with open(HERE / out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=ws.max_column, values_only=True):
            w.writerow(["" if v is None else (repr(v) if isinstance(v, (int, float)) else v) for v in row])
    print(out, ws.max_row, "rows x", ws.max_column, "columns")
