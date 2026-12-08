"""
Independent Python reproduction of every number shown on the Tableau
dashboard, plus the supporting statistics quoted in the README and reports.

Author: Pathan Abu Hurairah Rahman

Usage:
    python scripts/expected_results.py data/clean reports/expected_results.md

The AMR gene table may be supplied either as
acinetobacter_amr_genes_long.csv or as the zipped copy
acinetobacter_amr_genes_long.zip (as stored in the GitHub repository).
"""
import sys
from pathlib import Path

import pandas as pd
from scipy import stats

CLEAN = Path(sys.argv[1])
OUT_MD = Path(sys.argv[2]) if len(sys.argv) > 2 else CLEAN / "expected_results.md"


def load_genes(folder):
    csv = folder / "acinetobacter_amr_genes_long.csv"
    return pd.read_csv(csv if csv.exists() else
                       folder / "acinetobacter_amr_genes_long.zip")


iso = pd.read_csv(CLEAN / "acinetobacter_isolates_clean.csv", low_memory=False)
genes = load_genes(CLEAN)
ast = pd.read_csv(CLEAN / "acinetobacter_ast_long.csv")

N = len(iso)
DEFINITE = ["Yes", "No"]          # denominator for carbapenemase positivity
lines = []


def h(t):
    lines.append(f"\n## {t}\n")


def tbl(df):
    lines.append(df.to_markdown(index=False))


def note(t):
    lines.append(f"\n{t}\n")


def carb_rate(s):
    s = s[s.isin(DEFINITE)]
    return round((s == "Yes").mean() * 100, 1) if len(s) else float("nan")


# ---------------------------------------------------------------- overview
h("1. Dataset overview")
tbl(pd.DataFrame({
    "Item": ["Isolates (one row per BioSample)", "AMR gene records",
             "Distinct gene/determinant labels", "AST records",
             "Isolates with usable AST calls", "Antibiotics in AST table"],
    "Value": [f"{N:,}", f"{len(genes):,}", f"{genes['gene'].nunique():,}",
              f"{len(ast):,}", f"{ast['target_acc'].nunique():,}",
              f"{ast['antibiotic'].nunique():,}"]}))

# ---------------------------------------------------------------- KPIs
known = iso[iso.country != "Unknown"]
status = iso.carbapenemase_positive.value_counts()
h("2. KPI cards (dashboard top row)")
tbl(pd.DataFrame({
    "KPI": ["Total isolates", "Isolates with AST results",
            "Median core AMR genes per isolate",
            "Carbapenemase positivity", "Total countries (known)"],
    "Expected": [f"{N:,}", f"{(iso.has_ast == 'Yes').sum():,}",
                 f"{iso.number_core_amr_genes.median():.0f}",
                 f"{carb_rate(iso.carbapenemase_positive)}%",
                 known.country.nunique()]}))
note(f"AST coverage: {(iso.has_ast == 'Yes').mean() * 100:.2f}% of isolates. "
     f"A. baumannii: {(iso.species == 'Acinetobacter baumannii').mean() * 100:.1f}% "
     "of isolates.")

# ---------------------------------------------------------------- status
h("3. Carbapenemase status (denominator for positivity)")
st = pd.DataFrame({"Status": ["Yes (positive)", "No (negative)",
                              "Uncertain (partial gene only)", "Not analysed"],
                   "Isolates": [status.get(k, 0) for k in
                                ["Yes", "No", "Uncertain", "Not analysed"]]})
tbl(st)
yes, no = status.get("Yes", 0), status.get("No", 0)
note(f"Positivity = {yes:,} / ({yes:,} + {no:,}) = "
     f"{yes / (yes + no) * 100:.2f}%. Uncertain and not-analysed isolates are "
     "excluded from the denominator, not counted as negative.")

# ---------------------------------------------------------------- profiles
h("4. Carbapenemase profile (donut chart, denominator = all isolates)")
cp = iso.carbapenemase_profile.value_counts().reset_index()
cp.columns = ["Profile", "Isolates"]
cp["% of all isolates"] = (cp.Isolates / N * 100).round(3)
tbl(cp)
fam_any = (iso.carbapenemase_families.str.split(", ").explode()
           .loc[lambda s: s != "None"].value_counts())
note("The profile categories are mutually exclusive: an isolate with two "
     "families is counted once, under 'Multiple families'. Isolates carrying "
     "each family at all (including those with more than one family):")
fa = fam_any.reset_index()
fa.columns = ["Family", "Isolates carrying (any profile)"]
tbl(fa)

# ---------------------------------------------------------------- years
h("5. Isolates by collection year (2000-2026)")
y = (iso.dropna(subset=["collection_year"]).query("collection_year >= 2000")
        .groupby("collection_year").size().reset_index(name="Isolates"))
y["collection_year"] = y["collection_year"].astype(int)
tbl(y.rename(columns={"collection_year": "Year"}))
note("2026 is a partial year.")

h("6. Carbapenemase positivity by year (2005-2026)")
cy = (iso.dropna(subset=["collection_year"]).query("collection_year >= 2005")
         .groupby("collection_year")
         .agg(Isolates=("target_acc", "size"),
              Positivity=("carbapenemase_positive", carb_rate))
         .reset_index())
cy["collection_year"] = cy["collection_year"].astype(int)
tbl(cy.rename(columns={"collection_year": "Year", "Positivity": "Positivity %"}))
rho, p = stats.spearmanr(cy.collection_year, cy.Positivity)
note(f"Spearman correlation, year vs positivity (2005-2026): rho = {rho:.2f}, "
     f"p = {p:.2g}. Descriptive only; see limitations on sampling bias.")

# ---------------------------------------------------------------- countries
h("7. Top 10 countries by isolate count")
tc = known.country.value_counts().head(10).reset_index()
tc.columns = ["Country", "Isolates"]
tc["% of all isolates"] = (tc.Isolates / N * 100).round(1)
tbl(tc)
us_cn = iso.country.isin(["USA", "China"]).sum()
note(f"USA + China = {us_cn:,} isolates ({us_cn / N * 100:.1f}% of all isolates).")

h("8. Map: countries with at least 100 isolates")
cc = (known.groupby("country")
           .agg(Isolates=("target_acc", "size"),
                Positivity=("carbapenemase_positive", carb_rate))
           .query("Isolates >= 100")
           .sort_values("Isolates", ascending=False).reset_index())
tbl(cc.rename(columns={"country": "Country", "Positivity": "Positivity %"}))
note(f"{len(cc)} countries meet the threshold. 'Unknown' "
     f"({(iso.country == 'Unknown').sum():,} isolates) has no location and "
     "is not mapped.")

# ---------------------------------------------------------------- genes
h("9. Top 10 core AMR genes (isolates carrying the gene)")
tg = (genes.groupby("gene").target_acc.nunique()
           .sort_values(ascending=False).head(10).reset_index())
tg.columns = ["Gene", "Isolates"]
tg["% of all isolates"] = (tg.Isolates / N * 100).round(1)
tbl(tg)
note("Some top genes are intrinsic to A. baumannii (e.g. blaADC, "
     "blaOXA-51-like alleles such as blaOXA-66), so high counts do not "
     "always mean acquired resistance.")

# ---------------------------------------------------------------- box plot
h("10. Core AMR gene count by species group (box plot)")
bx = []
for g, s in iso.groupby("species_group").number_core_amr_genes:
    s = s.dropna()
    q1, q3 = s.quantile([.25, .75])
    iqr = q3 - q1
    out = ((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum()
    bx.append([g, len(s), s.median(), q1, q3, out])
tbl(pd.DataFrame(bx, columns=["Species group", "n", "Median", "Q1", "Q3",
                              "Outliers (1.5 x IQR)"])
    .sort_values("n", ascending=False))

# ---------------------------------------------------------------- regression
h("11. FINAL dashboard regression: core AMR genes vs % resistant")
a = iso[iso.has_ast == "Yes"].copy()
a["determinate"] = (a.number_drugs_resistant + a.number_drugs_intermediate
                    + a.number_drugs_susceptible)
a["pct_resistant"] = a.number_drugs_resistant / a.determinate.where(a.determinate > 0)
a = a.dropna(subset=["number_core_amr_genes", "pct_resistant"])
r, pr = stats.pearsonr(a.number_core_amr_genes, a.pct_resistant)
lr = stats.linregress(a.number_core_amr_genes, a.pct_resistant)
rs, ps = stats.spearmanr(a.number_core_amr_genes, a.pct_resistant)
note("Y = resistant / (resistant + intermediate + susceptible), using the "
     "NCBI-reported summary counts; null when the denominator is 0.")
tbl(pd.DataFrame({
    "Statistic": ["n (isolates)", "Pearson r", "R-squared", "p-value",
                  "Slope (proportion per gene)", "Slope (percentage points per gene)",
                  "Intercept (proportion)", "Spearman rho"],
    "Value": [f"{len(a):,}", f"{r:.3f}", f"{r ** 2:.6f}", f"{pr:.2e}",
              f"{lr.slope:.7f}", f"{lr.slope * 100:.2f}", f"{lr.intercept:.4f}",
              f"{rs:.3f}"]}))
note("Tableau's linear trend line on the scatter plot should report the same "
     "R-squared when one mark is drawn per isolate.")

h("12. EARLIER analysis (not on the dashboard): genes vs number of resistant drugs")
r2, p2 = stats.pearsonr(a.number_core_amr_genes, a.number_drugs_resistant)
lr2 = stats.linregress(a.number_core_amr_genes, a.number_drugs_resistant)
note(f"Kept for transparency only. n = {len(a):,}; Pearson r = {r2:.3f}; "
     f"R-squared = {r2 ** 2:.3f}; slope = {lr2.slope:.3f} drugs per gene. This "
     "uses absolute counts, which depend on how many antibiotics each lab "
     "tested, so the dashboard uses the percentage version in section 11.")

# ---------------------------------------------------------------- AST
h("13. Genotype vs phenotype for carbapenems (lab AST)")
m = (ast[ast.antibiotic.isin(["imipenem", "meropenem"])]
     .merge(iso[["target_acc", "carbapenemase_positive"]], on="target_acc"))
m = m[m.carbapenemase_positive.isin(DEFINITE)]
gp = (m.groupby(["antibiotic", "carbapenemase_positive"])
       .agg(Tested=("result", "size"), Resistant=("is_resistant", "sum"))
       .reset_index())
gp["% resistant"] = (gp.Resistant / gp.Tested * 100).round(1)
tbl(gp)

h("14. % resistant by antibiotic (lab AST, at least 200 isolates tested)")
ab = (ast.groupby("antibiotic")
         .agg(Tested=("result", "size"), Resistant=("is_resistant", "sum"),
              NonSusc=("is_non_susceptible", "sum")))
ab = ab[ab.Tested >= 200].copy()
ab["% resistant"] = (ab.Resistant / ab.Tested * 100).round(1)
ab["% non-susceptible (R+I+NS)"] = (ab.NonSusc / ab.Tested * 100).round(1)
tbl(ab.drop(columns="NonSusc").sort_values("% resistant", ascending=False)
      .reset_index())

# ---------------------------------------------------------------- metadata
h("15. Metadata completeness")
dp = iso.date_precision.value_counts()
rows = [
    ["Country", "Unknown (not provided by submitter)",
     (iso.country == "Unknown").sum()],
    ["Collection year", "Missing in source", dp.get("missing", 0)],
    ["Collection year", "Excluded by rule: multi-year range",
     dp.get("multi-year range", 0)],
    ["Collection year", "Excluded by rule: unparseable",
     dp.get("unparseable", 0)],
    ["Host group", "Unknown", (iso.host_group == "Unknown").sum()],
    ["Isolation source group", "Unknown",
     (iso.source_group == "Unknown").sum()],
    ["AMRFinderPlus results", "Not analysed by NCBI",
     (iso.carbapenemase_positive == "Not analysed").sum()],
]
md = pd.DataFrame(rows, columns=["Field", "Reason", "Isolates"])
md["% of isolates"] = (md.Isolates / N * 100).round(1)
tbl(md)
note(f"Collection year unusable in total: "
     f"{iso.collection_year.isna().sum():,} isolates "
     f"({iso.collection_year.isna().mean() * 100:.1f}%).")

h("16. Carbapenemase positivity by isolation source (known sources)")
sub = iso[(iso.source_group != "Unknown")
          & iso.carbapenemase_positive.isin(DEFINITE)]
sg = (sub.groupby("source_group")
         .agg(Isolates=("target_acc", "size"),
              Positivity=("carbapenemase_positive", carb_rate))
         .sort_values("Positivity", ascending=False).reset_index())
tbl(sg.rename(columns={"source_group": "Source group",
                       "Positivity": "Positivity %"}))
chi2, pc, dof, _ = stats.chi2_contingency(
    pd.crosstab(sub.source_group, sub.carbapenemase_positive))
p_txt = "< 1e-300" if pc == 0 else f"= {pc:.2g}"
note(f"Chi-square: chi2 = {chi2:.0f}, df = {dof}, p {p_txt}. With groups this "
     "large almost any difference is 'significant'; the size of the gap "
     "(Environment 49.8% vs clinical 76-91%) is the more useful message.")

OUT_MD.parent.mkdir(parents=True, exist_ok=True)
OUT_MD.write_text(
    "# Expected results\n\nGenerated by `scripts/expected_results.py` from "
    "the cleaned data. Use these numbers to check the Tableau dashboard.\n"
    + "\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
