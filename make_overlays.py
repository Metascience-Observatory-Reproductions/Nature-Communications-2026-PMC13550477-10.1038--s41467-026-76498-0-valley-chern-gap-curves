"""Compare 'Source Data - Supplementary Fig11.xlsx' with the published Supplementary Fig. 11.

Reads the Supplementary Information PDF (sources/41467_2026_76498_MOESM1_ESM.pdf; page 23
holds Supplementary Fig. 11 as one embedded PNG, 3239 x 1178 pixels), the two transcribed
sheets and compare.csv (run replay.py first).

* Axis calibration: two labelled ticks per axis, measured in the embedded PNG's pixels (the
  constants below: centres of the tick marks outside the plot frame). Nothing is fitted to
  the data.
* Published markers, found by colour inside each plot frame:
  - SOC only: filled blue circles (largest inscribed circle of the blue mask, radius >= 7 px);
  - Sublattice only: filled red squares (same, radius >= 7 px);
  - SOC + sublattice: open green diamonds. Panel a: centroid of the green outline around each
    blue circle (the circle sits inside the diamond). Panel b: the white interior of the
    diamond; only interiors at least 13 px tall (not covered by another marker) are measured.
  Positions are written to figure_points.csv.
* Pairing: each file value is paired with the marker of its own series at the same Phi
  (within 0.25 deg). Agreement means |plotted - file| <= TOL in the axis's own units.
  Counts go to figure_comparison.csv.
* Images:
  - overlays/figure_S11a_replot.png, overlays/figure_S11b_replot.png (committed): the file's
    values replotted on the figure's axis limits, with the marker positions measured from
    the published panel. No part of the published image is reproduced in them.
  - sources/overlays_local/figure_S11{a,b}_overlay.png (not committed: the article's
    licence, CC BY-NC-ND 4.0, does not allow sharing adapted figures): the published panel,
    and the same panel with the file's values drawn on top.
"""

import csv
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf
from PIL import Image
from scipy import ndimage as nd

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "41467_2026_76498_MOESM1_ESM.pdf"
PAGE = 22                      # PDF page 23

PANELS = {
    "S11a": dict(
        # x: tick "0" at column 202.0, tick "30" at column 1454.5
        X_TICK_A=(0.0, 202.0), X_TICK_B=(30.0, 1454.5),
        # y: tick "3" at row 123.0, tick "-1" at row 1011.0
        Y_TICK_A=(3.0, 123.0), Y_TICK_B=(-1.0, 1011.0),
        frame=(164, 127, 1493, 1008),          # inside of the plot frame (x0, y0, x1, y1)
        legend=(880, 127, 1493, 330),          # legend box, excluded from marker search
        crop=(0, 0, 1560, 1178),
        xlim=(-0.99, 30.99), ylim=(-1.0, 3.0),
        ylabel="Valley Chern number", TOL=0.004,
        csv="supp_fig11a_source_data.csv",
        series={"SOC only": "C_K (SOC only)", "Sublattice only": "C_K (sublattice only)",
                "SOC + sublattice": "C_K (SOC + sublattice)"},
        title="Supplementary Fig. 11a",
    ),
    "S11b": dict(
        # x: tick "0" at column 1783.5, tick "30" at column 2981.5
        X_TICK_A=(0.0, 1783.5), X_TICK_B=(30.0, 2981.5),
        # left y: tick "0.0" at row 974.0, tick "1.2" at row 269.5
        Y_TICK_A=(0.0, 974.0), Y_TICK_B=(1.2, 269.5),
        frame=(1748, 127, 3018, 1000),
        legend=(2400, 127, 3018, 470),
        crop=(1560, 0, 3239, 1178),
        xlim=(-0.99, 30.99), ylim=(-0.0494, 1.449),
        ylabel="Spin-split subband gap (meV)", TOL=0.004,
        csv="supp_fig11b_source_data.csv",
        series={"SOC only": "gap (SOC only) (meV)", "Sublattice only": "gap (sublattice only) (meV)",
                "SOC + sublattice": "gap (SOC + sublattice) (meV)"},
        title="Supplementary Fig. 11b",
    ),
}
STYLE = {"SOC only": ("o", "tab:blue"), "Sublattice only": ("s", "tab:red"), "SOC + sublattice": ("D", "tab:green")}


def page_image():
    doc = pymupdf.open(PDF)
    xref = doc[PAGE].get_images(full=True)[0][0]
    return Image.open(io.BytesIO(doc.extract_image(xref)["image"])).convert("RGB")


def to_data(p, px, py):
    (xa, pxa), (xb, pxb) = p["X_TICK_A"], p["X_TICK_B"]
    (ya, pya), (yb, pyb) = p["Y_TICK_A"], p["Y_TICK_B"]
    return xa + (px - pxa) * (xb - xa) / (pxb - pxa), ya + (py - pya) * (yb - ya) / (pyb - pya)


def to_pixel(p, x, y):
    (xa, pxa), (xb, pxb) = p["X_TICK_A"], p["X_TICK_B"]
    (ya, pya), (yb, pyb) = p["Y_TICK_A"], p["Y_TICK_B"]
    return pxa + (x - xa) * (pxb - pxa) / (xb - xa), pya + (y - ya) * (pyb - pya) / (yb - ya)


def in_frame(p, mask):
    x0, y0, x1, y1 = p["frame"]
    m = np.zeros_like(mask)
    m[y0:y1, x0:x1] = mask[y0:y1, x0:x1]
    lx0, ly0, lx1, ly1 = p["legend"]
    m[ly0:ly1, lx0:lx1] = False
    return m


def filled_markers(mask, min_r=7):
    """Centres of filled markers: largest inscribed circles of the mask, one per marker."""
    dt = nd.distance_transform_edt(nd.binary_closing(mask, np.ones((3, 3))))
    pk = (dt == nd.maximum_filter(dt, size=9)) & (dt >= min_r)
    lab, n = nd.label(pk)
    out = []
    for cy, cx in sorted(nd.center_of_mass(pk, lab, range(1, n + 1)), key=lambda c: c[1]):
        if out and abs(cx - out[-1][0]) < 8 and abs(cy - out[-1][1]) < 8:
            continue
        out.append((cx, cy))
    return out


def find_markers(img, key, p):
    a = np.asarray(img).astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    blue = in_frame(p, (B > 130) & (B - R > 80) & (B - G > 30))
    red = in_frame(p, (R > 170) & (R - G > 90) & (R - B > 90) & (G < 120))
    green = in_frame(p, (G > 110) & (G - R > 60) & (G - B > 10) & (B < 150))
    found = {"SOC only": filled_markers(blue), "Sublattice only": filled_markers(red)}
    dia = []
    if key == "S11a":
        for cx, cy in found["SOC only"]:            # each diamond encloses a blue circle
            y0, y1, x0, x1 = int(cy) - 26, int(cy) + 27, int(cx) - 26, int(cx) + 27
            ys, xs = np.nonzero(green[y0:y1, x0:x1])
            if len(ys) > 50:
                dia.append((x0 + xs.mean(), y0 + ys.mean()))
    else:
        white = in_frame(p, (R > 235) & (G > 235) & (B > 235) & (abs(R - B) < 12) & (abs(R - G) < 12))
        lab, n = nd.label(white)
        for sl in nd.find_objects(lab):
            h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            if 13 <= h <= 17 and 9 <= w <= 17:      # an uncovered diamond interior
                dia.append(((sl[1].start + sl[1].stop - 1) / 2, (sl[0].start + sl[0].stop - 1) / 2))
    found["SOC + sublattice"] = sorted(dia)
    return {s: [(px, py) + to_data(p, px, py) for px, py in v] for s, v in found.items()}


def main():
    comp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    reproduced = {(r["sheet"][-3:], r["sheet_row"], r["column"]): round(float(r["generated"]),
                  int(r["printed_decimals"])) == float(r["published"]) for r in comp}
    img = page_image()
    (HERE / "overlays").mkdir(exist_ok=True)
    local = HERE / "sources" / "overlays_local"
    local.mkdir(exist_ok=True)
    pts_rows, cmp_rows = [], []
    for key, p in PANELS.items():
        data = list(csv.DictReader(open(HERE / p["csv"], encoding="utf-8")))
        phi = np.array([float(r["Phi (deg)"]) for r in data])
        found = find_markers(img, key, p)
        pairs = {}
        for series, col in p["series"].items():
            pub = found[series]
            for px, py, x, y in pub:
                pts_rows.append({"panel": key, "series": series, "px": f"{px:.1f}", "py": f"{py:.1f}",
                                 "Phi_deg": f"{x:.3f}", "value": f"{y:.4f}"})
            vals = np.array([float(r[col]) for r in data])
            diffs = []
            for i, x in enumerate(phi):
                hit = [d for d in pub if abs(d[2] - x) <= 0.25]
                diffs.append(hit[0][3] - vals[i] if hit else np.nan)
            diffs = np.array(diffs)
            pairs[series] = (vals, diffs)
            have = ~np.isnan(diffs)
            near_int = [abs(d[3] - round(d[3])) <= p["TOL"] for d in pub]
            n_rep = sum(reproduced[(key[1:], r["sheet_row"], col)] for r in data)   # key[1:] = "11a"
            cmp_rows.append({
                "panel": key, "series": series, "file_column": col,
                "file_values": len(vals), "file_values_reproduced": n_rep,
                "plotted_markers_measured": len(pub),
                "file_values_with_a_marker_measured": int(have.sum()),
                "agree_within_tol": int((np.abs(diffs[have]) <= p["TOL"]).sum()),
                "tol": p["TOL"],
                "max_abs_plotted_minus_file": f"{np.nanmax(np.abs(diffs)):.4f}" if have.any() else "",
                "max_abs_file_minus_nearest_integer": f"{np.max(np.abs(vals - np.round(vals))):.4f}",
                "markers_within_tol_of_an_integer": sum(near_int) if key == "S11a" else "",
            })
        replot(key, p, data, phi, found, pairs)
        overlay(key, p, img, data, phi)
    with open(HERE / "figure_points.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pts_rows[0]))
        w.writeheader()
        w.writerows(pts_rows)
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(cmp_rows[0]))
        w.writeheader()
        w.writerows(cmp_rows)
    for r in cmp_rows:
        print(f"{r['panel']} {r['series']:<17} markers {r['plotted_markers_measured']:>2}, file values "
              f"{r['file_values']}, paired {r['file_values_with_a_marker_measured']:>2}, agree within "
              f"+-{r['tol']}: {r['agree_within_tol']:>2}, max |plotted - file| {r['max_abs_plotted_minus_file']}")


def title_counts(key, p, pairs):
    n = sum(int((np.abs(d[~np.isnan(d)]) <= p["TOL"]).sum()) for _, d in pairs.values())
    m = sum(int((~np.isnan(d)).sum()) for _, d in pairs.values())
    return n, m


def replot(key, p, data, phi, found, pairs):
    n, m = title_counts(key, p, pairs)
    if key == "S11a":
        fig, (ax, ax2) = plt.subplots(2, 1, figsize=(7.5, 7.5), gridspec_kw={"height_ratios": [3, 2]})
    else:
        fig, ax = plt.subplots(figsize=(7.5, 5.2))
    for series, col in p["series"].items():
        mk, c = STYLE[series]
        vals = np.array([float(r[col]) for r in data])
        ax.plot(phi, vals, mk, ms=4, color="red", zorder=3)
        pub = found[series]
        ax.plot([d[2] for d in pub], [d[3] for d in pub], mk, ms=9, mfc="none", mec=c, mew=1.2, zorder=2,
                label=f"{series}: marker measured on the published panel")
    ax.plot([], [], "o", ms=4, color="red", label="file value (reproduced by the generator)")
    if key == "S11b":
        lam = np.array([float(r["lambda_I ~ cos(3Phi) (meV)"]) for r in data])
        ax.plot(phi, lam * 0.0, alpha=0)        # keep the left axis; lambda_I has its own axis below
        ax_r = ax.twinx()
        ax_r.plot(phi, lam, "-", color="tab:blue", lw=1, label="file lambda_I (formula, right axis)")
        ax_r.set_ylim(-0.0823, 2.415)            # right axis: 0.0 and 2.0 at the left axis' 0.0 and 1.2
        ax_r.set_ylabel("lambda_I (meV), file column F")
        ax_r.legend(loc="center right", fontsize=7, frameon=False)
    ax.set_xlim(*p["xlim"])
    ax.set_ylim(*p["ylim"])
    ax.set_xlabel("Phi (deg)")
    ax.set_ylabel(p["ylabel"])
    ax.legend(fontsize=7, loc="center right" if key == "S11a" else "upper right", frameon=False)
    ax.set_title(f"{p['title']} replotted from the source data:\n{n} of {m} file values within "
                 f"+-{p['TOL']} of the published marker at the same Phi", fontsize=9)
    if key == "S11a":
        for series, (vals, diffs) in pairs.items():
            mk, c = STYLE[series]
            ax2.plot(phi, -diffs, mk + "-", ms=5, color=c, mfc="none" if mk == "D" else c, lw=0.8,
                     label=f"{series}: file value - published marker")
        ax2.axhline(0, color="k", lw=0.6)
        ax2.axhspan(-p["TOL"], p["TOL"], color="0.85", label=f"+-{p['TOL']} (agreement)")
        ax2.set_xlim(*p["xlim"])
        ax2.set_xlabel("Phi (deg)")
        ax2.set_ylabel("file - published marker")
        ax2.legend(fontsize=7, ncol=2, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(HERE / "overlays" / f"figure_{key}_replot.png", dpi=130)
    plt.close(fig)


def overlay(key, p, img, data, phi):
    x0, y0, x1, y1 = p["crop"]
    sub = np.asarray(img)[y0:y1, x0:x1]
    fig, axes = plt.subplots(1, 2, figsize=(16, 16 * (y1 - y0) / (2 * (x1 - x0)) + 0.6))
    for ax in axes:
        ax.imshow(sub)
        ax.axis("off")
    axes[0].set_title(f"{p['title']} as published")
    for series, col in p["series"].items():
        mk, _ = STYLE[series]
        vals = np.array([float(r[col]) for r in data])
        xs, ys = to_pixel(p, phi, vals)
        axes[1].plot(np.asarray(xs) - x0, np.asarray(ys) - y0, mk, ms=2.5, color="red")
    axes[1].plot([], [], "o", ms=3, color="red", label="file values (reproduced by the generator)")
    axes[1].legend(loc="upper center", fontsize=8)
    axes[1].set_title(f"{p['title']} with the source-data values drawn on top")
    fig.tight_layout()
    fig.savefig(HERE / "sources" / "overlays_local" / f"figure_{key}_overlay.png", dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    main()
