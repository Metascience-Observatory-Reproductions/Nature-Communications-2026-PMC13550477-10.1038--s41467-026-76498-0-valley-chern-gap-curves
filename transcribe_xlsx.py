"""Transcribe the two sheets of 'Source Data - Supplementary Fig11.xlsx' into CSV.

Reads sources/Source Data - Supplementary Fig11.xlsx (the Source Data file of the article,
41467_2026_76498_MOESM5_ESM.zip) and writes, with the sheets' own column names and every row:

  supp_fig11a_source_data.csv  sheet 'Supplementary Figure 11a', cells A5:D20
  supp_fig11b_source_data.csv  sheet 'Supplementary Figure 11b', cells A5:F35

Each value is written as Python's repr of the number stored in the cell.
Needs openpyxl (not in requirements.txt: the CSVs are committed, so replay.py does not need it).
"""

import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
XLSX = HERE / "sources" / "Source Data - Supplementary Fig11.xlsx"

SHEETS = [
    ("Supplementary Figure 11a", "ABCD", 5, 20, "supp_fig11a_source_data.csv"),
    ("Supplementary Figure 11b", "ABCDEF", 5, 35, "supp_fig11b_source_data.csv"),
]

wb = openpyxl.load_workbook(XLSX)
for sheet, cols, first, last, out in SHEETS:
    ws = wb[sheet]
    header = ["sheet_row"] + [ws[f"{c}4"].value for c in cols]
    with open(HERE / out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in range(first, last + 1):
            w.writerow([r] + [repr(ws[f"{c}{r}"].value) for c in cols])
    print(f"{out}: {last - first + 1} rows, columns {header[1:]}")
