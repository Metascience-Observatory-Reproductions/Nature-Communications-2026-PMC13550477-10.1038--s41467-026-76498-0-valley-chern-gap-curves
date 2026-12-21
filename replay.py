"""Regenerate every numeric cell of 'Source Data - Supplementary Fig11.xlsx' and compare.

NumPy only (legacy RandomState, the stream behind np.random.seed / np.random.normal).
Reads supp_fig11a_source_data.csv and supp_fig11b_source_data.csv (transcriptions of the two
sheets), writes compare.csv (published, generated, diff for every cell) and exits non-zero
unless every cell equals the generated value rounded to the decimals the sheet prints.

Sheet 'Supplementary Figure 11a' (16 rows, Phi = 0, 2, ..., 30 deg): seed 42, 48 normal draws.
Sheet 'Supplementary Figure 11b' (31 rows, Phi = 0, 1, ..., 30 deg): seed 123, 124 normal draws.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def load(name):
    rows = list(csv.DictReader(open(HERE / name, encoding="utf-8")))
    return rows, {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


rows_a, A = load("supp_fig11a_source_data.csv")
rows_b, B = load("supp_fig11b_source_data.csv")

# ---------------------------------------------------------------- sheet 11a, seed 42
phi_a = A["Phi (deg)"]
z42 = np.random.RandomState(42).standard_normal(48)      # = np.random.seed(42); np.random.normal(0, 1, 48)
step = np.where(phi_a < 9, 2.0, 0.0)                      # C_K = +2 below Phi_c = 9 deg, 0 above
amp_soc = np.where(phi_a < 9, 0.01 * (0.8 + 0.025 * phi_a), 0.01)   # noise SD, SOC only
amp_both = np.where(phi_a < 9, 0.01 * (1.0 + 0.025 * phi_a), 0.01)  # noise SD, SOC + sublattice
gen_a = {
    "C_K (SOC only)": step + amp_soc * z42[0:16],          # draws 0-15
    "C_K (sublattice only)": 0.0 + 0.012 * z42[16:32],    # draws 16-31
    "C_K (SOC + sublattice)": step + amp_both * z42[32:48],  # draws 32-47
}
dec_a = {"C_K (SOC only)": 4, "C_K (sublattice only)": 4, "C_K (SOC + sublattice)": 4}

# ---------------------------------------------------------------- sheet 11b, seed 123
phi_b = B["Phi (deg)"]
z123 = np.random.RandomState(123).standard_normal(124)
lam_I = 2.0 * np.cos(np.radians(3 * phi_b))               # lambda_I = 2.0 meV * cos(3 Phi)
lam_c9 = 2.0 * np.cos(np.radians(3 * 9.0))                # lambda_I at Phi = 9 deg
lam_c93 = 2.0 * np.cos(np.radians(3 * 9.3))               # lambda_I at Phi = 9.3 deg
soc_only = np.where(phi_b < 9.0, 5.5, 0.3) * np.abs(lam_I - lam_c9) + 0.012 * z123[0:31]       # draws 0-30
sub_only = np.abs(0.003 * z123[31:62])                                                         # draws 31-61
semenoff = 0.35 + 0.008 * z123[62:93]                                                          # draws 62-92
soc_sub = np.where(phi_b < 9.3, 5.39, 0.315) * np.abs(lam_I - lam_c93) + 0.012 * z123[93:124]  # draws 93-123
gen_b = {
    "gap (SOC only) (meV)": np.maximum(soc_only, 0.0),    # one negative value (Phi = 9) set to 0
    "gap (sublattice only) (meV)": sub_only,
    "gap (SOC + sublattice) (meV)": np.maximum(soc_sub, 0.0),
    "gap (sublattice only, Semenoff) (meV)": semenoff,
    "lambda_I ~ cos(3Phi) (meV)": lam_I,                   # a formula, no random draws
}
dec_b = {"gap (SOC only) (meV)": 5, "gap (sublattice only) (meV)": 6, "gap (SOC + sublattice) (meV)": 5,
         "gap (sublattice only, Semenoff) (meV)": 5, "lambda_I ~ cos(3Phi) (meV)": 5}

# which draws each cell uses (for compare.csv)
draws_a = {"C_K (SOC only)": 0, "C_K (sublattice only)": 16, "C_K (SOC + sublattice)": 32}
draws_b = {"gap (SOC only) (meV)": 0, "gap (sublattice only) (meV)": 31, "gap (SOC + sublattice) (meV)": 93,
           "gap (sublattice only, Semenoff) (meV)": 62, "lambda_I ~ cos(3Phi) (meV)": None}
seed = {"a": 42, "b": 123}


def group(sheet, col, phi):
    """Label used in the printed tally."""
    if col.startswith("lambda_I"):
        return "11b lambda_I = 2 cos(3 Phi) (formula, no draws)"
    if sheet == "a" and col != "C_K (sublattice only)":
        return f"11a {col}, Phi {'<= 8' if phi < 9 else '>= 10'}"
    return f"11{sheet} {col}"


out, tally, bad = [], {}, []
for sheet, rows, gen, dec, draws, phi in [("a", rows_a, gen_a, dec_a, draws_a, phi_a),
                                          ("b", rows_b, gen_b, dec_b, draws_b, phi_b)]:
    for col in gen:
        for i, r in enumerate(rows):
            pub = float(r[col])
            g = float(gen[col][i])
            ok = round(g, dec[col]) == pub
            d = pub - g
            k = tally.setdefault(group(sheet, col, phi[i]), [0, 0])
            k[0] += ok
            k[1] += 1
            if not ok:
                bad.append((sheet, r["sheet_row"], col, pub, g))
            out.append({
                "sheet": f"Supplementary Figure 11{sheet}", "sheet_row": r["sheet_row"],
                "Phi (deg)": r["Phi (deg)"], "column": col,
                "seed": "" if draws[col] is None else seed[sheet],
                "draw": "" if draws[col] is None else draws[col] + i,
                "published": r[col], "generated": repr(g),
                "diff": "0" if d == 0 else f"{d:.2e}", "printed_decimals": dec[col],
            })

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)

print("Source Data - Supplementary Fig11.xlsx: every numeric cell except the Phi columns")
for g, (n_ok, n) in tally.items():
    print(f"  {g:<58} {n_ok:>3} of {n:<3}")
print("  (each generated value rounded to the decimals the sheet prints; compare.csv has every cell)")
for b in bad:
    print("NOT REPRODUCED:", b)
n_ok = sum(v[0] for v in tally.values())
n = sum(v[1] for v in tally.values())
n_rng = sum(v[1] for g, v in tally.items() if "formula" not in g)
n_rng_ok = sum(v[0] for g, v in tally.items() if "formula" not in g)
print()
print(f"{n_ok} of {n} cells reproduced ({n_rng_ok} of {n_rng} from NumPy seeds 42 and 123, "
      f"{n_ok - n_rng_ok} of {n - n_rng} by the lambda_I formula).")
sys.exit(0 if n_ok == n else 1)
