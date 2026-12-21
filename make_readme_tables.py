"""Print the README's 'Published vs generated', 'Blocks by seed' and figure tables from
compare.csv and figure_comparison.csv (run replay.py and make_overlays.py first)."""

import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
comp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
cell = {(r["sheet"][-3:], r["sheet_row"], r["column"]): r for r in comp}


def gen_printed(r):
    return f"{round(float(r['generated']), int(r['printed_decimals'])):g}"


def table(sheet, cols, short, rows):
    out = ['<table>', '<tr><th rowspan="2">sheet row</th><th rowspan="2">Phi (deg)</th>' +
           "".join(f'<th colspan="2">{s}</th>' for s in short) + "</tr>",
           "<tr>" + "<th>published</th><th>generated</th>" * len(cols) + "</tr>"]
    for sr in rows:
        if sr is None:
            out.append(f'<tr><td colspan="{2 + 2 * len(cols)}">(rows omitted; all in compare.csv)</td></tr>')
            continue
        rr = [cell[(sheet, str(sr), c)] for c in cols]
        out.append(f"<tr><td>{sr}</td><td>{rr[0]['Phi (deg)']}</td>" +
                   "".join(f"<td>{r['published']}</td><td>{gen_printed(r)}</td>" for r in rr) + "</tr>")
    out.append("</table>")
    print("\n".join(out) + "\n")


table("11a", ["C_K (SOC only)", "C_K (sublattice only)", "C_K (SOC + sublattice)"],
      ["C_K (SOC only)", "C_K (sublattice only)", "C_K (SOC + sublattice)"], range(5, 21))
table("11b", ["gap (SOC only) (meV)", "gap (sublattice only) (meV)", "gap (SOC + sublattice) (meV)",
              "gap (sublattice only, Semenoff) (meV)"],
      ["gap (SOC only)", "gap (sublattice only)", "gap (SOC + sublattice)", "gap (sublattice only, Semenoff)"],
      [5, 6, 7, None, 12, 13, 14, 15, None, 34, 35])

# Blocks by seed
by = defaultdict(list)
for r in comp:
    if r["seed"]:
        by[(r["seed"], r["sheet"][-3:], r["column"])].append(r)
print("| seed | generator | sheet, column | cells | draws (0-based) | sheet cells |")
print("|---|---|---|---|---|---|")
tot = defaultdict(int)
letters = {"C_K (SOC only)": "B", "C_K (sublattice only)": "C", "C_K (SOC + sublattice)": "D",
           "gap (SOC only) (meV)": "B", "gap (sublattice only) (meV)": "C", "gap (SOC + sublattice) (meV)": "D",
           "gap (sublattice only, Semenoff) (meV)": "E"}
for (seed, sh, col), rs in sorted(by.items(), key=lambda kv: (int(kv[0][0]), int(kv[1][0]["draw"]))):
    d = [int(r["draw"]) for r in rs]
    rows = [int(r["sheet_row"]) for r in rs]
    L = letters[col]
    print(f"| {seed} | NumPy `RandomState` normal | {sh}, `{col}` | {len(rs)} | {min(d)}-{max(d)} | "
          f"{L}{min(rows)}:{L}{max(rows)} |")
    tot[seed] += len(rs)
print(f"| **total** | | | **{sum(tot.values())}** | 42: 0-47; 123: 0-123 | |\n")

fc = HERE / "figure_comparison.csv"
if fc.exists():
    print("| panel | series | file values | plotted markers measured | file values within ±tol of the marker at the same Phi | max abs(plotted − file) |")
    print("|---|---|---|---|---|---|")
    for r in csv.DictReader(open(fc, encoding="utf-8")):
        print(f"| Suppl. Fig. {r['panel'][1:]} | {r['series']} | {r['file_values']} | {r['plotted_markers_measured']} | "
              f"{r['agree_within_tol']} of {r['file_values_with_a_marker_measured']} (±{r['tol']}) | "
              f"{r['max_abs_plotted_minus_file']} |")
