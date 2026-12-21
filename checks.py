"""Consistency checks on 'Source Data - Supplementary Fig11.xlsx' that need no generator
(observations 1-4, 9-10), plus two that test how tightly the recipe's constants are fixed
(5-6), the figure comparison written by make_overlays.py (7-8) and a scan of the
Supplementary Software (11, only if sources/ holds the zip).

Run replay.py first (it writes compare.csv); make_overlays.py writes figure_comparison.csv.
"""

import csv
import re
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def load(name):
    rows = list(csv.DictReader(open(HERE / name, encoding="utf-8")))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}, rows


A, rows_a = load("supp_fig11a_source_data.csv")
B, rows_b = load("supp_fig11b_source_data.csv")
phi_a, phi_b = A["Phi (deg)"], B["Phi (deg)"]
z42 = np.random.RandomState(42).standard_normal(48)
z123 = np.random.RandomState(123).standard_normal(125)
lam = 2.0 * np.cos(np.radians(3 * phi_b))
CA = ["C_K (SOC only)", "C_K (sublattice only)", "C_K (SOC + sublattice)"]
GB = ["gap (SOC only) (meV)", "gap (sublattice only) (meV)", "gap (SOC + sublattice) (meV)",
      "gap (sublattice only, Semenoff) (meV)", "lambda_I ~ cos(3Phi) (meV)"]


def decimals(text):
    t = text.lower()
    if "e-" in t:
        m, e = t.split("e-")
        return int(e) + (len(m.split(".")[1]) if "." in m else 0)
    return len(t.split(".")[1]) if "." in t else 0


print("1. Printed precision (most decimals in any cell of the column):")
for rows, cols, s in [(rows_a, CA, "11a"), (rows_b, GB, "11b")]:
    for c in cols:
        print(f"   {s} {c:<40} {max(decimals(r[c]) for r in rows)} decimals")

print("\n2. Sheet 11a: the header says C_K 'quantizes to +2 or 0'. Distance of each cell from the")
print("   nearest integer:")
for c in CA:
    d = A[c] - np.round(A[c])
    print(f"   {c:<26} {int((d != 0).sum())} of {len(d)} cells not an integer; "
          f"max |cell - integer| = {np.max(np.abs(d)):.4f}; SD of (cell - integer) = {np.std(d, ddof=1):.4f}")

print("\n3. Sheet 11a, rows Phi >= 10 (C_K = 0): cell / 0.01 against the seed-42 normal draws:")
hi = phi_a >= 10
for c, off in [("C_K (SOC only)", 0), ("C_K (SOC + sublattice)", 32)]:
    z = z42[off:off + 16][hi]
    print(f"   {c:<26} draws {off + 5}-{off + 15}: max |cell - 0.01 z| = {np.max(np.abs(A[c][hi] - 0.01 * z)):.2e} "
          f"(half the printed step is 5e-05)")
z = z42[16:32]
print(f"   C_K (sublattice only)      draws 16-31, all rows: max |cell - 0.012 z| = "
      f"{np.max(np.abs(A['C_K (sublattice only)'] - 0.012 * z)):.2e}")

print("\n4. Sheet 11a, rows Phi <= 8 (C_K = 2): (cell - 2) / (0.01 z), the noise amplitude per row,")
print("   with its range allowed by the printed rounding:")
lo = phi_a < 9
for c, off in [("C_K (SOC only)", 0), ("C_K (SOC + sublattice)", 32)]:
    z = z42[off:off + 5]
    d = A[c][lo] - 2
    lo_b = np.minimum((d - 5e-5) / (0.01 * z), (d + 5e-5) / (0.01 * z))
    hi_b = np.maximum((d - 5e-5) / (0.01 * z), (d + 5e-5) / (0.01 * z))
    print(f"   {c:<26} " + ", ".join(f"Phi {int(p)}: {a:.3f}-{b:.3f}" for p, a, b in zip(phi_a[lo], lo_b, hi_b)))
print("   Both rise with Phi by about 0.025 per degree: 0.8 + 0.025 Phi (SOC only) and 1 + 0.025 Phi")
print("   (SOC + sublattice) fit every row; at Phi >= 10 the amplitude is 1 for both.")

print("\n5. Sheet 11a, Phi <= 8: amplitude p + q Phi on a grid (p step 0.005, q step 0.0005) that")
print("   reproduces all 5 cells at 4 decimals:")
for c, off in [("C_K (SOC only)", 0), ("C_K (SOC + sublattice)", 32)]:
    ok = [(p, q) for p in np.round(np.arange(0.70, 1.30, 0.005), 4) for q in np.round(np.arange(0, 0.05, 0.0005), 5)
          if np.all(np.round(2 + 0.01 * z42[off:off + 5] * (p + q * phi_a[lo]), 4) == A[c][lo])]
    print(f"   {c:<26} {len(ok)} of {120 * 100} grid points: " + ", ".join(f"({p:g}, {q:g})" for p, q in ok))

print("\n6. Sheet 11b gap curves: constants of |lambda_I - lambda_I(Phi_c)| x slope + 0.012 z that")
print("   reproduce all 31 cells, searched on a grid:")
ok = [(k1, k2, pc) for k1 in np.round(np.arange(5.40, 5.60, 0.005), 4) for k2 in np.round(np.arange(0.28, 0.32, 0.001), 4)
      for pc in np.round(np.arange(8.9, 9.1, 0.01), 3)
      if np.all(np.round(np.maximum(np.where(phi_b < pc, k1, k2) * np.abs(lam - 2 * np.cos(np.radians(3 * pc)))
                                    + 0.012 * z123[0:31], 0), 5) == B[GB[0]])]
print(f"   SOC only: slopes 5.40-5.60 (step 0.005) and 0.280-0.320 (step 0.001), Phi_c 8.90-9.10 (step 0.01):"
      f" {len(ok)} of {40 * 40 * 20}: {[tuple(float(v) for v in t) for t in ok]}")
ok = [(k1, pc) for k1 in np.round(np.arange(5.30, 5.50, 0.005), 4) for pc in np.round(np.arange(9.20, 9.40, 0.01), 3)
      if np.all(np.round(np.maximum(np.where(phi_b < pc, k1, 0.315) * np.abs(lam - 2 * np.cos(np.radians(3 * pc)))
                                    + 0.012 * z123[93:124], 0), 5) == B[GB[2]])]
print(f"   SOC + sublattice: slope 5.30-5.50 (step 0.005), Phi_c 9.20-9.40 (step 0.01), upper slope 0.315: "
      f"{len(ok)} of {40 * 20}: {[tuple(float(v) for v in t) for t in ok]}")
for s in [0.011, 0.012, 0.013]:
    g = np.maximum(np.where(phi_b < 9, 5.5, 0.3) * np.abs(lam - 2 * np.cos(np.radians(27))) + s * z123[0:31], 0)
    print(f"   SOC only with noise SD {s}: {int((np.round(g, 5) == B[GB[0]]).sum())} of 31 cells")

print("\n7. Without the draws the gap columns are smooth. Median |second difference| (meV), rows away")
print("   from the kink at Phi 8-10:")
keep = np.ones(29, bool)
keep[7:10] = False
for c, off in [(GB[0], 0), (GB[2], 93)]:
    raw = np.median(np.abs(np.diff(B[c], 2)[keep]))
    clean = np.median(np.abs(np.diff(B[c] - 0.012 * z123[off:off + 31], 2)[keep]))
    shift = np.median(np.abs(np.diff(B[c] - 0.012 * z123[off + 1:off + 32], 2)[keep]))
    print(f"   {c:<30} published {raw:.5f}; minus 0.012 z (draws {off}-{off + 30}) {clean:.5f}; "
          f"minus draws shifted by one {shift:.5f}")

print("\n8. Sheet 11b, SOC only at Phi = 9: the formula gives "
      f"{0.012 * z123[9]:.5f} (curve 0 plus 0.012 z, draw 9);")
print(f"   the sheet prints {B[GB[0]][9]:g}, the only cell of the column equal to 0 "
      f"({int((B[GB[0]] == 0).sum())} zero cell).")

print("\n9. Sheet 11b, sublattice-only gap: all cells positive, as |0.003 z| (draws 31-61):")
c = GB[1]
print(f"   {int((B[c] > 0).sum())} of 31 cells > 0; min {B[c].min():g}, max {B[c].max():g} meV;"
      f" mean {B[c].mean():.6f} (|0.003 z| has mean 0.003 x 0.798 = 0.002394)")
c = GB[3]
print(f"   Semenoff column: mean {B[c].mean():.5f}, SD {B[c].std(ddof=1):.5f}, range {B[c].min():g}-{B[c].max():g} meV"
      f" for Phi 0-30 with Delta_AB fixed at 2.0 meV (sheet header)")
c = GB[4]
print(f"   lambda_I column: {int((np.round(lam, 5) == B[c]).sum())} of 31 cells equal round(2 cos(3 Phi), 5)")

print("\n10. Stream use: sheet 11a takes seed-42 draws 0-47 (three columns of 16, in column order);")
print("    sheet 11b takes seed-123 draws 0-123 (SOC only 0-30, sublattice only 31-61, Semenoff 62-92,")
print("    SOC + sublattice 93-123). No draw is skipped in either stream.")

fc = HERE / "figure_comparison.csv"
if fc.exists():
    print("\n11. Figure comparison (make_overlays.py; tolerance in the axis' own units):")
    for r in csv.DictReader(open(fc, encoding="utf-8")):
        extra = (f"; markers within +-{r['tol']} of an integer: {r['markers_within_tol_of_an_integer']} of "
                 f"{r['plotted_markers_measured']}") if r["panel"] == "S11a" else ""
        print(f"    {r['panel']} {r['series']:<17} markers measured {r['plotted_markers_measured']:>2}, file values "
              f"{r['file_values']}, paired {r['file_values_with_a_marker_measured']:>2}, agree within "
              f"+-{r['tol']}: {r['agree_within_tol']:>2}, max |plotted - file| {r['max_abs_plotted_minus_file']}{extra}")
else:
    print("\n11. Figure comparison: run make_overlays.py (needs sources/41467_2026_76498_MOESM1_ESM.pdf).")

zp = HERE / "sources" / "41467_2026_76498_MOESM3_ESM.zip"
if zp.exists():
    print("\n12. Supplementary Software (41467_2026_76498_MOESM3_ESM.zip), Python files:")
    pats = {"np.random.seed / RandomState": r"np\.random\.seed|RandomState", "default_rng": r"default_rng",
            "seed 42 or 123": r"seed\(\s*(42|123)\s*\)|RandomState\(\s*(42|123)\s*\)",
            "'Semenoff'": r"Semenoff", "'sublattice only'": r"sublattice[ _]only", "Phi_c / 9.3": r"9\.3\b"}
    with zipfile.ZipFile(zp) as z:
        files = [n for n in z.namelist() if n.endswith(".py") and "__MACOSX" not in n]
        texts = {n: z.read(n).decode("utf-8", "replace") for n in files}
    print(f"    {len(files)} files, {sum(t.count(chr(10)) for t in texts.values())} lines")
    for k, p in pats.items():
        hits = [Path(n).name for n, t in texts.items() if re.search(p, t)]
        print(f"    {k:<30} {len(hits)} files {hits}")
else:
    print("\n12. Supplementary Software scan skipped (sources/41467_2026_76498_MOESM3_ESM.zip not present).")

fig10 = HERE / "sources" / "srcdata" / "Source Data" / "Source Data - Supplementary Fig10.xlsx"
if fig10.exists():
    import openpyxl   # only for this observation; the workbook is unzipped from 41467_2026_76498_MOESM5_ESM.zip
    ws = openpyxl.load_workbook(fig10)["Supplementary Figure 10a"]
    rows = [r for r in ws.iter_rows(min_row=5, values_only=True) if isinstance(r[0], (int, float))]
    P = np.array([r[0] for r in rows], float)
    LI, LR = np.array([r[1] for r in rows], float), np.array([r[2] for r in rows], float)
    n, c3 = len(P), np.cos(np.radians(3 * P))
    seeds = list(range(101)) + [123, 777, 999, 1234, 2023, 2024, 2025, 2026, 12345]
    hits = []
    for s in seeds:
        zz = np.random.RandomState(s).standard_normal(600)
        for off in range(600 - n):
            x = zz[off:off + n]
            for nm, y, X in [("lambda_I", LI, np.c_[c3, np.ones(n), x]), ("lambda_R", LR, np.c_[np.ones(n), x])]:
                co = np.linalg.lstsq(X, y, rcond=None)[0]
                if np.max(np.abs(y - X @ co)) < 2e-4:
                    hits.append((nm, s, off))
    print(f"\n13. Sheet 10a (DFT SOC vs Phi, {n} rows): k cos(3 Phi) + c + s z (lambda_I) and c + s z (lambda_R),")
    print(f"    z = legacy NumPy normal draws at offsets 0-{599 - n} of {len(seeds)} seeds (0-100 and 9 others):"
          f" {len(hits)} fits within 2e-4 of every cell {hits}")
else:
    print("\n13. Sheet 10a check skipped (unzip 41467_2026_76498_MOESM5_ESM.zip into sources/srcdata/).")
