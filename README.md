# Reproducing data in "Orientation-tunable correlated Chern insulating states in chiral twisted double bilayer graphene proximitized by WSe2" with a random number generator

**Summary**

- The Source Data file for Supplementary Fig. 11 has two sheets: the valley Chern number C_K (11a) and the minimum spin-split subband gap (11b), each against the WSe2 alignment angle Φ for three model scenarios. All 172 gap and Chern-number cells are reproduced by NumPy normal draws: seed 42 for sheet 11a (draws 0-47), seed 123 for sheet 11b (draws 0-123). The 31 λ_I cells equal 2.0·cos(3Φ).
- Sheet 11a: each SOC-only and SOC + sublattice C_K cell is +2 (Φ < 9°) or 0 (Φ > 9°) plus 0.01-0.012 × a normal draw, and each sublattice-only cell is 0 + 0.012 × a normal draw at every Φ. Sheet 11b: each SOC-only and SOC + sublattice gap cell is a straight line in λ_I with a kink at Φ = 9° (9.3° for SOC + sublattice), plus 0.012 × a normal draw. The sublattice-only gap is |0.003 × draw| and the "Semenoff" gap is 0.35 + 0.008 × draw.
- The sheets call these columns model results: "Computed valley Chern number C_K (it quantizes to +2 or 0 in the figure)" and "(DFT continuum model)". The paper cites Supplementary Fig. 11a for the phase boundary Φc ≈ 9° that assigns its devices to the topological or trivial regime. It does not say that noise was added.
- The published Supplementary Fig. 11b plots the file's SOC-only, sublattice-only and SOC + sublattice gap values (the Semenoff column is not plotted): 75 of 75 measured markers are within ±0.004 meV of them. Supplementary Fig. 11a does not: its markers sit at exactly 2 and 0, while the file's cells are up to 0.0242 away from them.

## Paper

Jiao Xie, Yongqin Xie, Fanqiang Chen, Jiliang Yang, Sicheng Chen, Moyu Chen, Kenji Watanabe, Takashi Taniguchi, Shi-Jun Liang, Kemi Xu, Bin Cheng and Feng Miao, "Orientation-tunable correlated Chern insulating states in chiral twisted double bilayer graphene proximitized by WSe2", *Nature Communications* 17, article 9580 (2026). DOI: [10.1038/s41467-026-76498-0](https://doi.org/10.1038/s41467-026-76498-0). Europe PMC: [PMC13550477](https://europepmc.org/article/PMC/PMC13550477).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at https://doi.org/10.1038/s41467-026-76498-0 and download the "Source data" file under Supplementary information (`41467_2026_76498_MOESM5_ESM.zip`; the same file is in the PMC Open Access copy, PMC13550477). Unzip it and open `Source Data - Supplementary Fig11.xlsx`. The values are:
   - sheet `Supplementary Figure 11a`, cells A5:D20: `Phi (deg)`, `C_K (SOC only)`, `C_K (sublattice only)`, `C_K (SOC + sublattice)`;
   - sheet `Supplementary Figure 11b`, cells A5:F35: `Phi (deg)`, `gap (SOC only) (meV)`, `gap (sublattice only) (meV)`, `gap (SOC + sublattice) (meV)`, `gap (sublattice only, Semenoff) (meV)`, `lambda_I ~ cos(3Phi) (meV)`.

   `supp_fig11a_source_data.csv` and `supp_fig11b_source_data.csv` in this repository transcribe those cells, with the sheet row of each, so you can check them against the workbook.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13550477-10.1038--s41467-026-76498-0-valley-chern-gap-curves.git
   cd Nature-Communications-2026-PMC13550477-10.1038--s41467-026-76498-0-valley-chern-gap-curves
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`, `np.random.normal`), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Source Data - Supplementary Fig11.xlsx: every numeric cell except the Phi columns
     11a C_K (SOC only), Phi <= 8                                 5 of 5  
     11a C_K (SOC only), Phi >= 10                               11 of 11 
     11a C_K (sublattice only)                                   16 of 16 
     11a C_K (SOC + sublattice), Phi <= 8                         5 of 5  
     11a C_K (SOC + sublattice), Phi >= 10                       11 of 11 
     11b gap (SOC only) (meV)                                    31 of 31 
     11b gap (sublattice only) (meV)                             31 of 31 
     11b gap (SOC + sublattice) (meV)                            31 of 31 
     11b gap (sublattice only, Semenoff) (meV)                   31 of 31 
     11b lambda_I = 2 cos(3 Phi) (formula, no draws)             31 of 31 
     (each generated value rounded to the decimals the sheet prints; compare.csv has every cell)

   203 of 203 cells reproduced (172 of 172 from NumPy seeds 42 and 123, 31 of 31 by the lambda_I formula).
   ```
   Success means the last line reads `203 of 203 cells reproduced` and the exit status is 0. It also writes `compare.csv`, with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste this into a Python session that has NumPy:
   ```python
   import numpy as np
   np.random.seed(42)
   z = np.random.normal(0, 1, 32)
   print(np.round(0.012 * z[16:20], 4))    # sheet 11a, C_K (sublattice only), cells C5:C8
   np.random.seed(123)
   z = np.random.normal(0, 1, 93)
   print(np.round(0.35 + 0.008 * z[62:66], 5))    # sheet 11b, Semenoff gap, cells E5:E8
   ```
   It prints `[-0.0122  0.0038 -0.0109 -0.0169]` and `[0.35251 0.33939 0.36134 0.35646]`:

   | printed | cell |
   |---|---|
   | -0.0122, 0.0038, -0.0109, -0.0169 | `Supplementary Figure 11a` C5, C6, C7, C8 (Φ = 0, 2, 4, 6) |
   | 0.35251, 0.33939, 0.36134, 0.35646 | `Supplementary Figure 11b` E5, E6, E7, E8 (Φ = 0, 1, 2, 3) |

## Dataset

Supplementary Fig. 11 compares three continuum-model scenarios: SOC only, sublattice asymmetry only, and both. It was added during peer review, in answer to a referee's request to show "why sublattice asymmetry is subleading relative to SOC" (Transparent Peer Review file).

- Sheet headers: "Supplementary Figure 11a - valley Chern number C_K of the first valence band vs Phi (DFT continuum model)"; "Computed valley Chern number C_K (it quantizes to +2 or 0 in the figure) of the first valence band vs alignment angle Phi, for three scenarios. theta=0.9 deg, D=0.5 V/nm, lambda_I_0=2.0 meV, lambda_R_0=0.5 meV, Delta_AB=2.0 meV." Sheet 11b: "Minimum spin-split subband gap (meV) vs Phi for the three scenarios (left axis), plus lambda_I ~ cos(3 Phi) (meV, right axis, orange)" and "sublattice-only spin-split gap stays ~0".
- Main text: "A systematic comparison of three scenarios (SOC only, sublattice asymmetry only, and both combined) confirms that the topological transition is driven predominantly by the Φ-dependent Ising SOC, with sublattice symmetry breaking playing a subleading role (Supplementary Fig. 11 ; see Supplementary Note 11 for details)."
- Methods, subsection on device assembly: "This uncertainty is well below the theoretical topological phase boundary at Φ c ≈ 9° (Supplementary Fig. 11a ), ensuring that the Φ ≈ 0° devices are unambiguously assigned to the topologically nontrivial regime, while the Φ ≈ 15° and Φ ≈ 30° devices lie within the trivial regime."
- Supplementary Note 11: "the sublattice-only gap (scenario ii) remains near zero throughout, reflecting exact spin degeneracy in the absence of SOC."
- Data availability: "All data generated in this study are provided in the Source Data file." Code availability: "The source codes used for the continuum-model band-structure and valley-Chern-number calculations are provided with this paper in the Supplementary Software file".
- No sentence of the article, the Supplementary Information or the sheets says that random noise was added to these values.

## Finding

The complete program, in the order of the draws:

```python
import numpy as np

phi_a = np.arange(0, 31, 2)       # sheet 'Supplementary Figure 11a': Phi = 0, 2, 4 (step 2) to 30 deg
phi_b = np.arange(0, 31, 1)       # sheet 'Supplementary Figure 11b': Phi = 0, 1, 2 (step 1) to 30 deg

# ---- Sheet 11a: valley Chern number C_K, seed 42 -------------------------------
np.random.seed(42)
step = np.where(phi_a < 9, 2.0, 0.0)                 # C_K = +2 below 9 deg, 0 above
z = np.random.normal(0, 1, 16)                        # draws 0-15
noise_sd = np.where(phi_a < 9, 0.01 * (0.8 + 0.025 * phi_a), 0.01)
ck_soc_only = step + noise_sd * z                     # column B, 'C_K (SOC only)'
z = np.random.normal(0, 1, 16)                        # draws 16-31
ck_sublattice_only = 0.0 + 0.012 * z                  # column C, 'C_K (sublattice only)'
z = np.random.normal(0, 1, 16)                        # draws 32-47
noise_sd = np.where(phi_a < 9, 0.01 * (1.0 + 0.025 * phi_a), 0.01)
ck_soc_sublattice = step + noise_sd * z               # column D, 'C_K (SOC + sublattice)'

# ---- Sheet 11b: spin-split gap (meV), seed 123 -----------------------------------
np.random.seed(123)
lam_I = 2.0 * np.cos(np.radians(3 * phi_b))           # column F, 'lambda_I ~ cos(3Phi) (meV)'

# column B, 'gap (SOC only) (meV)': draws 0-30
lam_c = 2.0 * np.cos(np.radians(3 * 9.0))             # lambda_I at Phi = 9 deg
slope = np.where(phi_b < 9.0, 5.5, 0.3)
gap_soc_only = slope * np.abs(lam_I - lam_c) + np.random.normal(0, 0.012, 31)
gap_soc_only = np.maximum(gap_soc_only, 0.0)          # the one negative value (Phi = 9) becomes 0

# column C, 'gap (sublattice only) (meV)': draws 31-61
gap_sublattice_only = np.abs(np.random.normal(0, 0.003, 31))

# column E, 'gap (sublattice only, Semenoff) (meV)': draws 62-92
gap_semenoff = np.random.normal(0.35, 0.008, 31)

# column D, 'gap (SOC + sublattice) (meV)': draws 93-123
lam_c = 2.0 * np.cos(np.radians(3 * 9.3))             # lambda_I at Phi = 9.3 deg
slope = np.where(phi_b < 9.3, 5.39, 0.315)
gap_soc_sublattice = slope * np.abs(lam_I - lam_c) + np.random.normal(0, 0.012, 31)
gap_soc_sublattice = np.maximum(gap_soc_sublattice, 0.0)

# ---- the two sheets, rounded as printed -------------------------------------------
print("Phi (deg), C_K (SOC only), C_K (sublattice only), C_K (SOC + sublattice)")
for i in range(16):
    print(phi_a[i], round(ck_soc_only[i], 4), round(ck_sublattice_only[i], 4),
          round(ck_soc_sublattice[i], 4))
print("Phi (deg), gap SOC only, gap sublattice only, gap SOC + sublattice, gap Semenoff, lambda_I")
for i in range(31):
    print(phi_b[i], round(gap_soc_only[i], 5), round(gap_sublattice_only[i], 6),
          round(gap_soc_sublattice[i], 5), round(gap_semenoff[i], 5), round(lam_I[i], 5))
```

- **Sheet 11a, C_K.** Every SOC-only and SOC + sublattice cell is an integer (+2 below Φ = 9°, 0 above) plus normal noise with SD 0.01 at Φ ≥ 10°. Every sublattice-only cell is 0 plus normal noise with SD 0.012, at all Φ. At Φ ≤ 8° the SOC-only and SOC + sublattice noise SD rises with Φ, as 0.01 × (0.8 + 0.025 Φ) and 0.01 × (1 + 0.025 Φ). These two formulas were found by search: they are the roundest that fit all 5 cells of each column (observations 4-5). They are less certain than the rest of the recipe, though the draws themselves are fixed by the other rows.
- **Sheet 11b, gaps.** Subtract the draws and the SOC-only gap is exactly 5.5 × |λ_I − λ_I(9°)| below 9° and 0.3 × |λ_I − λ_I(9°)| above. SOC + sublattice uses slopes 5.39 and 0.315 with the kink at 9.3°. A grid search finds no other constants that reproduce all 31 cells (observation 6). At Φ = 9 the SOC-only value is −0.0104, and the sheet prints 0. The sublattice-only gap is the absolute value of normal noise, SD 0.003. The Semenoff gap is normal, mean 0.35 and SD 0.008.
- **One program per sheet.** Each sheet uses one seed and consecutive draws with no gaps, in column order. In sheet 11b the Semenoff column (E) is drawn before SOC + sublattice (D).
- The paper does not say that these values were simulated or that noise was added to the model results.

"How to reproduce" above shows how to run it and check it.

## Published vs generated values

From `compare.csv` (built by `make_readme_tables.py`); generated values rounded as the sheet prints them. Sheet `Supplementary Figure 11a`, all 16 rows:

<table>
<tr><th rowspan="2">sheet row</th><th rowspan="2">Phi (deg)</th><th colspan="2">C_K (SOC only)</th><th colspan="2">C_K (sublattice only)</th><th colspan="2">C_K (SOC + sublattice)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>5</td><td>0</td><td>2.004</td><td>2.004</td><td>-0.0122</td><td>-0.0122</td><td>1.9999</td><td>1.9999</td></tr>
<tr><td>6</td><td>2</td><td>1.9988</td><td>1.9988</td><td>0.0038</td><td>0.0038</td><td>1.9889</td><td>1.9889</td></tr>
<tr><td>7</td><td>4</td><td>2.0058</td><td>2.0058</td><td>-0.0109</td><td>-0.0109</td><td>2.009</td><td>2.009</td></tr>
<tr><td>8</td><td>6</td><td>2.0145</td><td>2.0145</td><td>-0.0169</td><td>-0.0169</td><td>1.986</td><td>1.986</td></tr>
<tr><td>9</td><td>8</td><td>1.9977</td><td>1.9977</td><td>0.0176</td><td>0.0176</td><td>2.0025</td><td>2.0025</td></tr>
<tr><td>10</td><td>10</td><td>-0.0023</td><td>-0.0023</td><td>-0.0027</td><td>-0.0027</td><td>-0.0196</td><td>-0.0196</td></tr>
<tr><td>11</td><td>12</td><td>0.0158</td><td>0.0158</td><td>0.0008</td><td>0.0008</td><td>-0.0133</td><td>-0.0133</td></tr>
<tr><td>12</td><td>14</td><td>0.0077</td><td>0.0077</td><td>-0.0171</td><td>-0.0171</td><td>0.002</td><td>0.002</td></tr>
<tr><td>13</td><td>16</td><td>-0.0047</td><td>-0.0047</td><td>-0.0065</td><td>-0.0065</td><td>0.0074</td><td>0.0074</td></tr>
<tr><td>14</td><td>18</td><td>0.0054</td><td>0.0054</td><td>0.0013</td><td>0.0013</td><td>0.0017</td><td>0.0017</td></tr>
<tr><td>15</td><td>20</td><td>-0.0046</td><td>-0.0046</td><td>-0.0138</td><td>-0.0138</td><td>-0.0012</td><td>-0.0012</td></tr>
<tr><td>16</td><td>22</td><td>-0.0047</td><td>-0.0047</td><td>0.0045</td><td>0.0045</td><td>-0.003</td><td>-0.003</td></tr>
<tr><td>17</td><td>24</td><td>0.0024</td><td>0.0024</td><td>-0.0072</td><td>-0.0072</td><td>-0.0148</td><td>-0.0148</td></tr>
<tr><td>18</td><td>26</td><td>-0.0191</td><td>-0.0191</td><td>-0.0035</td><td>-0.0035</td><td>-0.0072</td><td>-0.0072</td></tr>
<tr><td>19</td><td>28</td><td>-0.0172</td><td>-0.0172</td><td>-0.0072</td><td>-0.0072</td><td>-0.0046</td><td>-0.0046</td></tr>
<tr><td>20</td><td>30</td><td>-0.0056</td><td>-0.0056</td><td>0.0222</td><td>0.0222</td><td>0.0106</td><td>0.0106</td></tr>
</table>

Sheet `Supplementary Figure 11b`, first, middle and last rows (the λ_I column is in `compare.csv`):

<table>
<tr><th rowspan="2">sheet row</th><th rowspan="2">Phi (deg)</th><th colspan="2">gap (SOC only)</th><th colspan="2">gap (sublattice only)</th><th colspan="2">gap (SOC + sublattice)</th><th colspan="2">gap (sublattice only, Semenoff)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>5</td><td>0</td><td>1.1859</td><td>1.1859</td><td>0.008396</td><td>0.008396</td><td>1.26714</td><td>1.26714</td><td>0.35251</td><td>0.35251</td></tr>
<tr><td>6</td><td>1</td><td>1.19582</td><td>1.19582</td><td>0.005315</td><td>0.005315</td><td>1.23421</td><td>1.23421</td><td>0.33939</td><td>0.33939</td></tr>
<tr><td>7</td><td>2</td><td>1.14206</td><td>1.14206</td><td>0.0021</td><td>0.0021</td><td>1.20633</td><td>1.20633</td><td>0.36134</td><td>0.36134</td></tr>
<tr><td colspan="10">(rows omitted; all in compare.csv)</td></tr>
<tr><td>12</td><td>7</td><td>0.46317</td><td>0.46317</td><td>0.002639</td><td>0.002639</td><td>0.54471</td><td>0.54471</td><td>0.3516</td><td>0.3516</td></tr>
<tr><td>13</td><td>8</td><td>0.26312</td><td>0.26312</td><td>0.000851</td><td>0.000851</td><td>0.29729</td><td>0.29729</td><td>0.35375</td><td>0.35375</td></tr>
<tr><td>14</td><td>9</td><td>0</td><td>0</td><td>0.002416</td><td>0.002416</td><td>0.0866</td><td>0.0866</td><td>0.34335</td><td>0.34335</td></tr>
<tr><td>15</td><td>10</td><td>0.00684</td><td>0.00684</td><td>0.005183</td><td>0.005183</td><td>0.04236</td><td>0.04236</td><td>0.3593</td><td>0.3593</td></tr>
<tr><td colspan="10">(rows omitted; all in compare.csv)</td></tr>
<tr><td>34</td><td>29</td><td>0.49286</td><td>0.49286</td><td>0.002318</td><td>0.002318</td><td>0.52525</td><td>0.52525</td><td>0.33986</td><td>0.33986</td></tr>
<tr><td>35</td><td>30</td><td>0.53154</td><td>0.53154</td><td>0.002385</td><td>0.002385</td><td>0.56575</td><td>0.56575</td><td>0.35145</td><td>0.35145</td></tr>
</table>

## Supplementary Fig. 11 compared with the source data

`make_overlays.py` reads Supplementary Fig. 11 from the Supplementary Information PDF (page 23, one raster image). It calibrates each axis on two labelled ticks, measured to about ±0.5 pixel (±0.0023 C_K units in panel a, ±0.0009 meV in panel b). It finds the plotted markers by colour and pairs each file value with the marker of its own series at the same Φ (`figure_points.csv`, `figure_comparison.csv`).

| panel | series | file values | plotted markers measured | file values within ±tol of the marker at the same Phi | max abs(plotted − file) |
|---|---|---|---|---|---|
| Suppl. Fig. 11a | SOC only | 16 | 16 | 4 of 16 (±0.004) | 0.0191 |
| Suppl. Fig. 11a | Sublattice only | 16 | 5 | 1 of 5 (±0.004) | 0.0192 |
| Suppl. Fig. 11a | SOC + sublattice | 16 | 16 | 4 of 16 (±0.004) | 0.0242 |
| Suppl. Fig. 11b | SOC only | 31 | 30 | 30 of 30 (±0.004) | 0.0010 |
| Suppl. Fig. 11b | Sublattice only | 31 | 29 | 29 of 29 (±0.004) | 0.0012 |
| Suppl. Fig. 11b | SOC + sublattice | 31 | 16 | 16 of 16 (±0.004) | 0.0007 |

- **Panel a plots integers, not the file's values.** All 16 SOC-only markers and the 5 visible sublattice-only markers are within ±0.004 of 2 or 0, as are 14 of the 16 SOC + sublattice diamonds. The other two diamonds (Φ = 8 and 10) are 0.006 and 0.0046 off; they sit where the steep connecting line crosses the outline. The file's cells are up to 0.0222 from the integer and up to 0.0242 from the plotted marker. At the panel's scale that is about 5 pixels. The 11 sublattice-only markers at Φ ≥ 10 are hidden behind the other two series.
- **Panel b plots the file's values.** Every measured marker is within 0.0012 meV of its file value, including the SOC + sublattice diamonds at 16° and 17°, where that curve dips below SOC only. Not measured: SOC only and sublattice only at Φ = 9 (under the star), sublattice only at Φ = 10, and 15 SOC + sublattice diamonds covered by another marker.
- **One column is not plotted.** Panel b's legend lists SOC only, SOC + sublattice, Sublattice only and λ_I. The file's `gap (sublattice only, Semenoff)` column (0.333-0.367 meV) matches no plotted series.

The article's licence (CC BY-NC-ND 4.0) does not allow sharing adapted material, so the overlays on the published panels stay in the local `sources/` folder. The images below replot the source-data values with the marker positions measured from the panels; they contain no part of the published images.

![Supplementary Fig. 11a: source data and the measured published markers](overlays/figure_S11a_replot.png)

![Supplementary Fig. 11b: source data and the measured published markers](overlays/figure_S11b_replot.png)

## Blocks by seed

Two seeds of NumPy's legacy normal generator; each sheet uses one seed from its first draw.

| seed | generator | sheet, column | cells | draws (0-based) | sheet cells |
|---|---|---|---|---|---|
| 42 | NumPy `RandomState` normal | 11a, `C_K (SOC only)` | 16 | 0-15 | B5:B20 |
| 42 | NumPy `RandomState` normal | 11a, `C_K (sublattice only)` | 16 | 16-31 | C5:C20 |
| 42 | NumPy `RandomState` normal | 11a, `C_K (SOC + sublattice)` | 16 | 32-47 | D5:D20 |
| 123 | NumPy `RandomState` normal | 11b, `gap (SOC only) (meV)` | 31 | 0-30 | B5:B35 |
| 123 | NumPy `RandomState` normal | 11b, `gap (sublattice only) (meV)` | 31 | 31-61 | C5:C35 |
| 123 | NumPy `RandomState` normal | 11b, `gap (sublattice only, Semenoff) (meV)` | 31 | 62-92 | E5:E35 |
| 123 | NumPy `RandomState` normal | 11b, `gap (SOC + sublattice) (meV)` | 31 | 93-123 | D5:D35 |
| **total** | | | **172** | 42: 0-47; 123: 0-123 | |

No draw is skipped in either stream. Sheet 11b's draws follow the column order B, C, E, D.

## Supporting observations (`python checks.py`)

1. **Precision.** Sheet 11a prints 4 decimals; sheet 11b prints 5, except the sublattice-only gap with 6.
2. **Not integers.** All 48 C_K cells differ from an integer, by up to 0.0191 (SOC only), 0.0222 (sublattice only) and 0.0196 (SOC + sublattice). The sheet header says C_K "quantizes to +2 or 0 in the figure".
3. **Φ ≥ 10 rows.** The SOC-only and SOC + sublattice cells equal 0.01 × draws 5-15 and 37-47 to within 4.9e-05, inside the printed rounding (5e-05).
4. **Φ ≤ 8 rows.** The noise amplitude each cell allows rises with Φ: 0.795-0.815 at Φ = 0 to 0.961-1.004 at Φ = 8 (SOC only), and 1.045-1.054 at Φ = 2 to 1.173-1.221 at Φ = 8 (SOC + sublattice).
5. **Amplitude grid.** Of 12,000 (p, q) pairs for the amplitude p + q Φ, 3 reproduce all five SOC-only cells and 7 the SOC + sublattice cells. The roundest are (0.8, 0.025) and (1, 0.025).
6. **Gap constants.** Slopes 5.5 and 0.3 with Φc = 9 are the only combination of 32,000 tested that reproduces the SOC-only column. Slope 5.39 with Φc = 9.3 is the only one of 800 for SOC + sublattice. A noise SD of 0.011 or 0.013 instead of 0.012 reproduces 1 of 31 cells.
7. **Smooth after subtraction.** The median |second difference| of the SOC-only gap falls from 0.0313 meV to 0.0011 meV when the draws are subtracted, and rises to 0.0523 meV with the draws shifted by one. SOC + sublattice: 0.0245, 0.0011, 0.0447.
8. **Φ = 9.** The SOC-only formula gives −0.01040 there, and the sheet prints 0, the column's only zero.
9. **Sublattice-only and Semenoff gaps.** All 31 sublattice-only gaps are positive (9e-06 to 0.008396 meV). The Semenoff gap has mean 0.34940 meV, SD 0.00858 meV and range 0.33302-0.3667 meV, though the header fixes Delta_AB at 2.0 meV for all Φ. The λ_I column equals round(2 cos(3Φ), 5) in 31 of 31 cells.
10. **Stream use** as in "Blocks by seed".
11. **Figure comparison** as in the table above.
12. **Supplementary Software.** The 10 Python files (3,121 lines) contain no `np.random.seed` or `RandomState`, no seed 42 or 123, and no "Semenoff" or "sublattice only". One file uses `default_rng`, in a self-test of a DFT fitting routine.
13. **Sheet 10a.** No fit of λ_I or λ_R to a cos(3Φ) or constant curve plus legacy NumPy normal draws (110 seeds, 585 offsets) comes within 2e-4 of every cell.

## Not explained

- **The Φ-dependent amplitude at Φ ≤ 8° in sheet 11a** (10 cells). The draws are certain, but the amplitude formulas are the roundest of several that fit 5 cells each (observation 5). The program may have scaled the noise in another way that gives the same 4-decimal values.
- **Why the slopes and kinks differ between the two SOC scenarios** (5.5/0.3 at 9°, 5.39/0.315 at 9.3°). The recipe reproduces the cells; it does not show where these constants came from.
- **The Semenoff column** is in the file but in no panel of the figure.

## Open checks

- The Supplementary Software (MOESM3) has the continuum-model and Chern-number code. Running it for the three scenarios of Supplementary Note 11 would show what the model itself gives for C_K and the gaps at each Φ.
- The Source Data zip holds 15 more workbooks (Figures 1-4, Supplementary Figs. 1-8, 10 and 12). The screen reported matches only in the Fig. 11 workbook. Here, only `Source Data - Supplementary Fig10.xlsx` (the DFT SOC parameters) was screened again. Its two columns of at least 8 values (sheet 10a, λ_I and λ_R against Φ) gave no match (`screen/fig10/`). A plain screen cannot see a model curve plus draws, as in sheet 11b, so these model sheets need a targeted check. A fit of k·cos(3Φ) + c + s·z (λ_I) and c + s·z (λ_R) found no match for seeds 0-100 and 9 other common seeds (observation 13). Other model shapes and the other workbooks are not checked.

## Technical notes

- `np.random.normal(loc, scale, n)` in the legacy `RandomState` returns `loc + scale × z` for the polar-method standard normals `z`, so `np.random.normal(0, 0.012, 31)` and `0.012 * standard_normal(31)` give the same doubles. The replay uses `standard_normal`; the program in "Finding" uses `normal`. Both reproduce every cell.
- `compare.csv` gives, for each cell, the seed and the 0-based draw used, the generated double (`repr`) and `published − generated`.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | `Source Data - Supplementary Fig11.xlsx`, sheet `Supplementary Figure 11a`, C5:C20 | `np.random.seed(42)`, then `np.random.normal(0, 0.012, 32)` | — | 16–31 | 16 of 16 |
| F2B1 | `Source Data - Supplementary Fig11.xlsx`, sheet `Supplementary Figure 11b`, E5:E35 | `np.random.seed(123)`, then `np.random.normal(0.35, 0.008, 93)` | — | 62–92 | 31 of 31 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `supp_fig11a_source_data.csv`, `supp_fig11b_source_data.csv` | the two sheets, transcribed |
| `transcribe_xlsx.py` | writes the two CSVs from the workbook (needs `openpyxl` and the workbook in `sources/`) |
| `replay.py` | regenerates every cell with NumPy and writes `compare.csv` |
| `compare.csv` | published, generated and diff for every cell |
| `checks.py` | supporting observations |
| `make_overlays.py` | reads Supplementary Fig. 11, writes `figure_points.csv`, `figure_comparison.csv` and `overlays/` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_points.csv`, `figure_comparison.csv` | marker positions measured on the published figure, and the comparison counts |
| `overlays/` | the two replots |
| `screen/fig10/` | `rngdetect screen` output for `Source Data - Supplementary Fig10.xlsx` (no match) |
| `make_readme_tables.py` | prints this README's tables from `compare.csv` and `figure_comparison.csv` |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This work was supported in part by the National Key R&D Program of China under Grant 2025YFA1411003, 2023YFF0718400 and 2023YFF1203600, the National Natural Science Foundation of China (12322407, 62034004), the Natural Science Foundation of Jiangsu Province (No. BK20233001), the Leading-edge Technology Program of Jiangsu Natural Science Foundation (BK20232004), the Strategic Priority Research Program of the Chinese Academy of Sciences (XDB44000000), the Innovation Program for Quantum Science and Technology (2024ZD0300101), and the Fundamental and Interdisciplinary Disciplines Breakthrough Plan of the Ministry of Education of China (JYB2025XDXM118, JYB2025XDXM120). F.M. and S.-J.L. acknowledge support from the Fundamental Research Funds for the Central Universities (020414380227, 020414380240, 020414380242). J.Y. and K.X. acknowledge support from the Zhejiang Provincial Natural Science Foundation of China under Grant No. LQN26A040023. K.W. and T.T. acknowledge support from the JSPS KAKENHI (Grant Nos. 21H05233 and 23H02052) and the World Premier International Research Center Initiative, MEXT, Japan."
