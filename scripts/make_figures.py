"""
Static figures for the report and presentation, drawn directly from the
cleaned data (no simulated values).

Author: Pathan Abu Hurairah Rahman

Usage:
    python scripts/make_figures.py data/clean reports/figures
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

CLEAN, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": INK2,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "axes.titlesize": 13, "axes.titlecolor": INK,
    "figure.dpi": 200, "savefig.bbox": "tight", "savefig.facecolor": "white"})
SOURCE = "Source: NCBI Pathogen Detection, release PDG000000010.1956"

iso = pd.read_csv(CLEAN / "acinetobacter_isolates_clean.csv", low_memory=False)
gcsv = CLEAN / "acinetobacter_amr_genes_long.csv"
genes = pd.read_csv(gcsv if gcsv.exists() else
                    CLEAN / "acinetobacter_amr_genes_long.zip")
N = len(iso)


def finish(fig, ax, name, note=SOURCE):
    ax.grid(axis="y" if ax.get_xlabel() != "" or True else "x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    fig.text(0.0, -0.02, note, fontsize=8, color=INK2, ha="left")
    fig.savefig(OUT / name)
    plt.close(fig)


def hbar(ax, labels, values, fmt, color=BLUE):
    y = np.arange(len(labels))[::-1]
    ax.barh(y, values, color=color, height=0.7, edgecolor="white", lw=2)
    ax.set_yticks(y, labels)
    for yi, v in zip(y, values):
        ax.text(v, yi, " " + fmt(v), va="center", fontsize=9, color=INK)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)
    ax.margins(x=0.15)


# 1. Isolates by collection year ------------------------------------------
y = (iso.dropna(subset=["collection_year"]).query("collection_year >= 2000")
        .groupby("collection_year").size())
fig, ax = plt.subplots(figsize=(8, 4))
cols = [BLUE] * (len(y) - 1) + ["#a8c9f0"]
ax.bar(y.index.astype(int), y.values, color=cols, edgecolor="white", lw=1.5)
ax.set_title("Sequenced isolates by collection year, 2000-2026", loc="left")
ax.set_ylabel("Isolates")
ax.text(2026, y.iloc[-1], "2026\npartial", ha="center", va="bottom",
        fontsize=8, color=INK2)
ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
fig.text(0, -0.02, SOURCE + ". Isolates without a usable year (10.9%) not shown.",
         fontsize=8, color=INK2)
fig.savefig(OUT / "fig1_isolates_by_year.png"); plt.close(fig)

# 2. Positivity by year ----------------------------------------------------
d = iso[iso.carbapenemase_positive.isin(["Yes", "No"])].dropna(
    subset=["collection_year"]).query("collection_year >= 2005")
py = d.groupby("collection_year").carbapenemase_positive.apply(
    lambda s: (s == "Yes").mean() * 100)
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(py.index.astype(int), py.values, color=BLUE, lw=2, marker="o", ms=4)
for yr in (2005, 2025):
    ax.annotate(f"{py.loc[yr]:.1f}%", (yr, py.loc[yr]), textcoords="offset points",
                xytext=(0, 8), ha="center", fontsize=9, color=INK)
ax.set_ylim(0, 100); ax.set_ylabel("Carbapenemase-positive (%)")
ax.set_title("Acquired carbapenemase positivity by collection year", loc="left")
ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
fig.text(0, -0.02, SOURCE + ". Denominator: isolates with a definite Yes/No "
         "call. 2026 is a partial year.", fontsize=8, color=INK2)
fig.savefig(OUT / "fig2_positivity_by_year.png"); plt.close(fig)

# 3. Top 10 countries ----------------------------------------------------------
tc = iso[iso.country != "Unknown"].country.value_counts().head(10)
fig, ax = plt.subplots(figsize=(7, 4.2))
hbar(ax, tc.index, tc.values, lambda v: f"{v:,}")
ax.set_title("Top 10 countries by number of isolates", loc="left")
ax.set_xlabel("Isolates")
fig.text(0, -0.02, SOURCE + f". USA + China = 58.5% of {N:,} isolates.",
         fontsize=8, color=INK2)
fig.savefig(OUT / "fig3_top_countries.png"); plt.close(fig)

# 4. Carbapenemase profiles ------------------------------------------------------
cp = iso.carbapenemase_profile.value_counts()
main = cp.head(7)
other = cp.iloc[7:].sum()
cp2 = pd.concat([main, pd.Series({"Other (7 small groups)": other})])
fig, ax = plt.subplots(figsize=(7, 4.2))
hbar(ax, cp2.index, cp2.values / N * 100, lambda v: f"{v:.1f}%")
ax.set_title("Carbapenemase profile of all isolates", loc="left")
ax.set_xlabel("% of all isolates (n = 63,329)")
fig.text(0, -0.02, SOURCE + ". Categories are mutually exclusive.",
         fontsize=8, color=INK2)
fig.savefig(OUT / "fig4_carbapenemase_profiles.png"); plt.close(fig)

# 5. Top 10 genes --------------------------------------------------------------
tg = genes.groupby("gene").target_acc.nunique().sort_values(ascending=False).head(10)
fig, ax = plt.subplots(figsize=(7, 4.2))
hbar(ax, tg.index, tg.values / N * 100, lambda v: f"{v:.1f}%")
ax.set_title("Ten most frequent core AMR determinants", loc="left")
ax.set_xlabel("% of isolates carrying the determinant")
fig.text(0, -0.02, SOURCE + ". blaOXA-66 is an intrinsic OXA-51-like allele.",
         fontsize=8, color=INK2)
fig.savefig(OUT / "fig5_top_genes.png"); plt.close(fig)

# 6. Regression scatter ----------------------------------------------------------
a = iso[iso.has_ast == "Yes"].copy()
den = a.number_drugs_resistant + a.number_drugs_intermediate + a.number_drugs_susceptible
a["pct"] = a.number_drugs_resistant / den.where(den > 0) * 100
a = a.dropna(subset=["pct", "number_core_amr_genes"])
lr = stats.linregress(a.number_core_amr_genes, a.pct)
r = lr.rvalue
fig, ax = plt.subplots(figsize=(7.5, 4.6))
ax.scatter(a.number_core_amr_genes, a.pct, s=14, color=BLUE, alpha=0.35,
           edgecolor="none")
lo, hi = a.number_core_amr_genes.quantile([0.01, 0.99])
xs = np.linspace(lo, hi, 50)  # fitted line drawn over the central 98% of x
ax.plot(xs, lr.intercept + lr.slope * xs, color=ORANGE, lw=2)
ax.text(0.98, 0.04, f"n = {len(a):,}   r = {r:.3f}   R² = {r * r:.3f}\n"
        f"slope = {lr.slope:.2f} percentage points per gene",
        transform=ax.transAxes, va="bottom", ha="right", fontsize=9, color=INK,
        bbox=dict(fc="white", ec=GRID))
ax.set_xlabel("Core AMR genes per isolate")
ax.set_ylabel("Resistant antibiotics\n(% of R + I + S results)")
ax.set_ylim(-3, 103)
ax.set_title("Core AMR gene count vs share of resistant antibiotics", loc="left")
ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
fig.text(0, -0.02, SOURCE + ". Isolates with laboratory AST only. Points overlap; "
         "each dot is one isolate.", fontsize=8, color=INK2)
fig.savefig(OUT / "fig6_genes_vs_resistance.png"); plt.close(fig)

# 7. Box plot by species ----------------------------------------------------------
order = iso.species_group.value_counts().index.tolist()
data = [iso.loc[iso.species_group == g, "number_core_amr_genes"].dropna()
        for g in order]
labels = [f"{g.replace('Acinetobacter', 'A.')}\n(n={len(s):,})"
          for g, s in zip(order, data)]
fig, ax = plt.subplots(figsize=(9, 4.4))
bp = ax.boxplot(data, patch_artist=True, widths=0.55,
                flierprops=dict(marker="o", ms=3, mfc=INK2, mec="none", alpha=0.5),
                medianprops=dict(color=INK, lw=2))
for b in bp["boxes"]:
    b.set(facecolor="#cfe1f7", edgecolor=BLUE)
ax.set_xticks(range(1, len(order) + 1), labels, fontsize=8.5)
ax.set_ylabel("Core AMR genes per isolate")
ax.set_title("Core AMR gene count by species group", loc="left")
ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
fig.text(0, -0.04, SOURCE + ". Box = interquartile range, line = median, "
         "dots = outliers beyond 1.5 x IQR.", fontsize=8, color=INK2)
fig.savefig(OUT / "fig7_genes_by_species.png"); plt.close(fig)

print("Figures written to", OUT)
