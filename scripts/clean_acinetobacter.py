"""
Acinetobacter genomic surveillance - cleaning pipeline for Tableau.

Author: Pathan Abu Hurairah Rahman

Input : NCBI Pathogen Detection metadata (PDG000000010.1956.metadata.tsv)
Output: three Tableau-ready CSV files + qc_report.txt

Usage:
    python scripts/clean_acinetobacter.py <input_tsv> <output_dir>

The raw file is never modified. Every rule below is deterministic, so
re-running the script on the same input gives identical output.

What this script does NOT do: it does not sequence, assemble or annotate
genomes, and it does not run AMRFinderPlus. AMR genotypes, AST phenotypes
and assembly statistics are taken as reported by NCBI Pathogen Detection.
The script only parses, groups and flags those reported values.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

IN_PATH = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

# Values NCBI submitters use to mean "no information"
MISSING_WORDS = {
    "", "null", "nan", "na", "n/a", "none", "missing", "not provided",
    "not collected", "not applicable", "not determined", "unknown",
    "restricted access", "not available", "-", "?",
}


def is_missing(x):
    return pd.isna(x) or str(x).strip().lower() in MISSING_WORDS


qc = []  # lines for the QC report


def log(msg):
    print(msg)
    qc.append(msg)


# --------------------------------------------------------------------------
# 1. Load raw data (everything as text, NCBI "NULL" -> missing)
# --------------------------------------------------------------------------
raw = pd.read_csv(IN_PATH, sep="\t", dtype=str, na_values=["NULL"],
                  keep_default_na=False)
log(f"Raw file: {raw.shape[0]:,} rows x {raw.shape[1]} columns")
log(f"Unique target_acc (isolate IDs): {raw['target_acc'].nunique():,}")

# --------------------------------------------------------------------------
# 2. One row per biological sample
#    Some BioSamples were assembled twice (two PDT entries). Keep the most
#    recent entry so each isolate is counted once.
# --------------------------------------------------------------------------
raw["_created"] = pd.to_datetime(raw["target_creation_date"], errors="coerce")
dup_n = raw["biosample_acc"].duplicated(keep=False).sum()
df = (raw.sort_values(["biosample_acc", "_created"])
         .drop_duplicates("biosample_acc", keep="last")
         .copy())
log(f"BioSamples with >1 entry: {dup_n} rows -> kept latest; "
    f"{raw.shape[0] - df.shape[0]} rows removed")
log(f"Isolates after de-duplication: {df.shape[0]:,}")

# --------------------------------------------------------------------------
# 3. Species (genus + species epithet only; strain names removed)
# --------------------------------------------------------------------------
sp = df["scientific_name"].str.split().str[:2].str.join(" ")
sp = sp.replace({"Acinetobacter calcoaceticus/baumannii": "Acinetobacter sp."})
df["species"] = sp
top_sp = df["species"].value_counts().head(6).index
df["species_group"] = np.where(df["species"].isin(top_sp), df["species"],
                               "Other Acinetobacter")

# --------------------------------------------------------------------------
# 4. Country and region
# --------------------------------------------------------------------------
# "Korea" (16 records) was checked by hand: 11 are "Korea: Seongnam"
# (Seoul National University Bundang Hospital) and 5 are "Korea: South",
# so all are South Korea.
COUNTRY_FIX = {
    "Viet Nam": "Vietnam", "Korea": "South Korea", "Afganistan": "Afghanistan",
    "Czech Republic": "Czechia", "Turkiye": "Turkey", "Reunion": "Reunion",
    "Cote d'Ivoire": "Ivory Coast", "Pacific Ocean": None,
    "Germany/Syria": None, "Germany/Libya": None,   # ambiguous origin
}
loc = df["geo_loc_name"]
country = loc.str.split(":").str[0].str.strip()
country = country.where(~country.apply(is_missing), None)
country = country.map(lambda c: COUNTRY_FIX.get(c, c) if c is not None else None)
df["country"] = country.fillna("Unknown")
df["region"] = loc.str.split(":", n=1).str[1].str.strip()
df.loc[df["region"].apply(is_missing), "region"] = None

# --------------------------------------------------------------------------
# 5. Collection date -> year (only when the year is unambiguous)
# --------------------------------------------------------------------------
def parse_year(s):
    """Return (year, precision). Ranges spanning >1 year give no year."""
    if is_missing(s):
        return np.nan, "missing"
    s = str(s).strip()
    if "/" in s:                       # date range e.g. 2019/2020
        a, b = s.split("/", 1)
        ya, yb = a[:4], b[:4]
        if ya.isdigit() and ya == yb:
            return int(ya), "range within one year"
        return np.nan, "multi-year range"
    m = re.match(r"^(\d{4})(-\d{2})?(-\d{2})?", s)
    if not m:
        return np.nan, "unparseable"
    if m.group(3):
        prec = "day"
    elif m.group(2):
        prec = "month"
    else:
        prec = "year"
    return int(m.group(1)), prec


parsed = df["collection_date"].apply(parse_year)
df["collection_year"] = parsed.str[0]
df["date_precision"] = parsed.str[1]
# Placeholder / impossible years
bad = (df["collection_year"] < 1900) | (df["collection_year"] > 2026)
df.loc[bad, ["collection_year"]] = np.nan
df.loc[bad, "date_precision"] = "implausible"
df["collection_year"] = df["collection_year"].astype("Int64")
df["decade"] = (df["collection_year"] // 10 * 10).astype("Int64")
log("Collection date precision:\n" +
    df["date_precision"].value_counts().to_string())

# --------------------------------------------------------------------------
# 6. Host group
# --------------------------------------------------------------------------
HOST_HUMAN = r"homo ?sapiens?|hmo sapiens|human|patient|people|sputum"
HOST_PLANT = (r"vegetable|cabbage|lettuce|wheat|maize|sorghum|oryza|rice|"
              r"urtica|lemna|populus|epilobium|aeschynomene|parthenium|"
              r"aphanamixis|diplotaxis|arachis|plant|root|leaf")
HOST_ENV = r"environment|soil|water|sewage|surface|hosptial|hospital|free-living"
HOST_LAB = r"lab strain|pure culture|acinetobacter"


def host_group(h):
    if is_missing(h):
        return "Unknown"
    h = str(h).lower()
    for grp, pat in [("Human", HOST_HUMAN), ("Plant", HOST_PLANT),
                     ("Environment", HOST_ENV), ("Unknown", HOST_LAB)]:
        if re.search(pat, h):
            return grp
    return "Animal"   # remaining hosts were checked by hand: all animals


df["host_group"] = df["host"].apply(host_group)

# --------------------------------------------------------------------------
# 7. Isolation source group (keyword rules, order matters)
# --------------------------------------------------------------------------
# Regular expressions with word boundaries, so "during" is not read as
# "urine" and "infection" is not read as "faeces". First match wins.
# "hospital" / "ICU" on their own describe the setting, not the specimen,
# so they fall into "Other / unspecified clinical".
SOURCE_RULES = [
    ("Environment", r"envi?ro|ventilator|\bsurface|\bsink|\bsoil\b|sewage|"
                    r"wastewater|\bwater\b|\bfloor|bed ?rail|bedside|"
                    r"factory|clean room|conveyor|space station|\bfood\b|"
                    r"\bplant\b|\bair\b|hospital equipment"),
    ("Rectal / faecal", r"rect|\bstool|\bfa?ec(es|al)\b|faeces|perianal|"
                        r"\banal\b|\bgut\b|intestin|\bgastr"),
    ("Blood", r"blood|bacter(a)?emia|catheter tip|line tip|\bcvc\b"),
    ("Respiratory", r"sputum|sputa|\beta\b|respirat|trache|bronch|\bbalf?\b|\blung|"
                    r"pneumon|aspirate|throat|nasal|\bnose\b|pharyn"),
    ("Urine", r"\burin|urinary"),
    ("Wound / skin / tissue", r"wound|\bskin|tissue|abscess|\bpus\b|ulcer|"
                              r"\bburn|\bbone|groin|axilla|surgical"),
    ("Other body fluid", r"fluid|\bcsf\b|cerebro|periton|\bbile\b|ascit|"
                         r"pleural|\bdrain"),
]
SOURCE_RULES = [(g, re.compile(p)) for g, p in SOURCE_RULES]


def source_group(s):
    if is_missing(s):
        return "Unknown"
    s = str(s).lower()
    for grp, pat in SOURCE_RULES:
        if pat.search(s):
            return grp
    return "Other / unspecified clinical"


df["source_group"] = df["isolation_source"].apply(source_group)

# --------------------------------------------------------------------------
# 8. Numeric fields
# --------------------------------------------------------------------------
NUM = ["number_amr_genes", "number_core_amr_genes", "number_stress_genes",
       "number_drugs_resistant", "number_drugs_intermediate",
       "number_drugs_susceptible", "number_drugs_tested",
       "asm_stats_length_bp", "asm_stats_n_contig", "asm_stats_contig_n50"]
for c in NUM:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df["genome_size_mb"] = (df["asm_stats_length_bp"] / 1e6).round(3)
df["has_ast"] = np.where(df["number_drugs_tested"] > 0, "Yes", "No")

# --------------------------------------------------------------------------
# 9. AMR genes -> long table + carbapenemase flags
# --------------------------------------------------------------------------
# Acquired carbapenemase families (conservative, well-established alleles).
# blaOXA-51-like genes are intrinsic to A. baumannii and are NOT counted.
OXA_FAMILY = {
    "OXA-23-like": [23, 27, 49, 73, 133, 146, 225, 239],
    "OXA-24/40-like": [24, 25, 26, 33, 40, 72, 160, 207],
    "OXA-58-like": [58, 96, 97, 164],
    "OXA-143-like": [143, 182, 231, 253, 255],
    "OXA-235-like": [235, 236, 237],
}
OXA_LOOKUP = {n: fam for fam, nums in OXA_FAMILY.items() for n in nums}
MBL_PREFIX = {"blaNDM": "NDM", "blaIMP": "IMP", "blaVIM": "VIM",
              "blaSIM": "SIM", "blaSPM": "SPM", "blaGIM": "GIM",
              "blaKPC": "KPC"}

CLASS_RULES = [  # (regex on base gene symbol, drug class)
    (r"^bla", "Beta-lactam"),
    (r"^(aac|aad|ant|aph|arm|rmt|npm|str|sat)", "Aminoglycoside"),
    (r"^(gyrA|parC|qnr|aac\(6'\)-Ib-cr)", "Quinolone"),
    (r"^(tet)", "Tetracycline"),
    (r"^(sul)", "Sulfonamide"),
    (r"^(dfr)", "Trimethoprim"),
    (r"^(mph|msr|erm|ere|mef|lnu)", "Macrolide / lincosamide"),
    (r"^(cat|cml|floR|fexA)", "Phenicol"),
    (r"^(mcr|pmr|lpx|eptA)", "Colistin"),
    (r"^(arr)", "Rifamycin"),
    (r"^(fos)", "Fosfomycin"),
    (r"^(ble)", "Bleomycin"),
    (r"^(ftsI)", "Beta-lactam"),
    (r"^(ade|aba|amv|qac|cra)", "Efflux / other"),
]


def drug_class(base):
    for pat, cls in CLASS_RULES:
        if re.match(pat, base):
            return cls
    return "Other"


def carbapenemase_family(base):
    m = re.match(r"^blaOXA-(\d+)$", base)
    if m:
        return OXA_LOOKUP.get(int(m.group(1)))
    for pre, fam in MBL_PREFIX.items():
        if base == pre or base.startswith(pre + "-"):
            return fam
    return None


rows = []
for tid, s in zip(df["target_acc"], df["AMR_genotypes_core"]):
    if is_missing(s):
        continue
    for g in s.strip('"').split(","):
        g = g.strip()
        if not g:
            continue
        base, _, hit = g.partition("=")
        rows.append((tid, g, base, hit or "COMPLETE"))
genes = pd.DataFrame(rows, columns=["target_acc", "gene_symbol_raw",
                                    "gene", "hit_type"])
genes["drug_class"] = genes["gene"].apply(drug_class)
genes["carbapenemase_family"] = genes["gene"].apply(carbapenemase_family)
genes["is_carbapenemase"] = np.where(genes["carbapenemase_family"].notna(),
                                     "Yes", "No")
genes["is_point_mutation"] = np.where(genes["hit_type"] == "POINT",
                                      "Yes", "No")

# Positive = at least one COMPLETE carbapenemase gene.
# Partial hits only (gene cut at a contig end) = "Uncertain".
# AMRFinderPlus not run on the genome = "Not analysed" (not "No").
cg = genes[genes["is_carbapenemase"] == "Yes"]
cg_full = cg[cg["hit_type"] == "COMPLETE"]
fam_full = (cg_full.groupby("target_acc")["carbapenemase_family"]
                   .agg(lambda x: ", ".join(sorted(set(x)))))
partial_only = set(cg["target_acc"]) - set(cg_full["target_acc"])
analysed = df["amrfinder_applied"] == "1"

df["carbapenemase_families"] = df["target_acc"].map(fam_full).fillna("None")
df["carbapenemase_positive"] = np.select(
    [~analysed, df["carbapenemase_families"] != "None",
     df["target_acc"].isin(partial_only)],
    ["Not analysed", "Yes", "Uncertain"], default="No")
n_fam = df["carbapenemase_families"].str.count(",") + 1
df["carbapenemase_profile"] = np.select(
    [df["carbapenemase_positive"] == "Not analysed",
     df["carbapenemase_positive"] == "Uncertain",
     df["carbapenemase_positive"] == "No", n_fam > 1],
    ["Not analysed", "Partial gene only", "None detected",
     "Multiple families"],
    default=df["carbapenemase_families"])
log(f"\nCarbapenemase status:\n"
    f"{df['carbapenemase_positive'].value_counts().to_string()}")

# Gene counts are meaningless where AMRFinderPlus was not applied
for c in ["number_amr_genes", "number_core_amr_genes", "number_stress_genes"]:
    df.loc[~analysed, c] = np.nan

# --------------------------------------------------------------------------
# 10. AST phenotypes -> long table (only ~2% of isolates have lab AST)
# --------------------------------------------------------------------------
ast_rows = []
for tid, s in zip(df["target_acc"], df["AST_phenotypes"]):
    if is_missing(s):
        continue
    calls = {}
    for item in s.strip('"').split(","):
        if "=" not in item:
            continue
        drug, res = item.rsplit("=", 1)
        if res == "ND":
            continue
        calls.setdefault(drug, set()).add(res)
    for drug, rs in calls.items():
        # If a drug was reported more than once, take the least susceptible
        # call: R > NS > I > S. Unrecognised codes stop the script.
        unknown = rs - {"R", "NS", "I", "S"}
        if unknown:
            raise ValueError(f"Unrecognised AST code {unknown} in {tid}")
        res = next(c for c in ["R", "NS", "I", "S"] if c in rs)
        ast_rows.append((tid, drug, res))
ast = pd.DataFrame(ast_rows, columns=["target_acc", "antibiotic", "result"])
ast["result_label"] = ast["result"].map(
    {"R": "Resistant", "NS": "Non-susceptible", "I": "Intermediate",
     "S": "Susceptible"})
ast["is_resistant"] = (ast["result"] == "R").astype(int)
ast["is_non_susceptible"] = ast["result"].isin(["R", "NS", "I"]).astype(int)

# has_ast: NCBI reports a test count for 1 isolate whose calls are all "ND"
# (not determined). Only isolates with a usable S/I/NS/R call count as AST.
df["has_ast"] = np.where(df["target_acc"].isin(ast["target_acc"]),
                         "Yes", "No")
log(f"Isolates with NCBI test count > 0: "
    f"{(df['number_drugs_tested'] > 0).sum():,}; "
    f"with usable AST calls: {(df['has_ast'] == 'Yes').sum():,}")
log(f"AST results: {ast['result'].value_counts().to_dict()}")

# --------------------------------------------------------------------------
# 11. Write outputs
# --------------------------------------------------------------------------
KEEP = ["target_acc", "biosample_acc", "asm_acc", "bioproject_acc",
        "species", "species_group", "country", "region", "collection_year",
        "decade", "date_precision", "host", "host_group", "isolation_source",
        "source_group", "epi_type", "asm_level", "genome_size_mb",
        "asm_stats_n_contig", "asm_stats_contig_n50", "number_amr_genes",
        "number_core_amr_genes", "number_stress_genes",
        "carbapenemase_positive", "carbapenemase_profile",
        "carbapenemase_families", "has_ast", "number_drugs_tested",
        "number_drugs_resistant", "number_drugs_intermediate",
        "number_drugs_susceptible", "amrfinder_analysis_type"]
iso = df[KEEP].copy()
iso["epi_type"] = iso["epi_type"].fillna("Unknown")
iso["asm_level"] = iso["asm_level"].fillna("No assembly")

iso.to_csv(OUT / "acinetobacter_isolates_clean.csv", index=False)
genes.to_csv(OUT / "acinetobacter_amr_genes_long.csv", index=False)
ast.to_csv(OUT / "acinetobacter_ast_long.csv", index=False)

log(f"\nOutput isolates table : {iso.shape[0]:,} rows x {iso.shape[1]} cols")
log(f"Output AMR gene table : {genes.shape[0]:,} rows "
    f"({genes['gene'].nunique():,} distinct genes)")
log(f"Output AST table      : {ast.shape[0]:,} rows "
    f"({ast['target_acc'].nunique():,} isolates, "
    f"{ast['antibiotic'].nunique()} antibiotics)")
log("\nMissing / Unknown after cleaning (% of isolates):")
for c in ["country", "collection_year", "host_group", "source_group",
          "epi_type"]:
    s = iso[c]
    pct = (s.isna() | s.astype(str).isin(["Unknown"])).mean() * 100
    log(f"  {c:16s} {pct:5.1f}%")

(OUT / "qc_report.txt").write_text("\n".join(qc), encoding="utf-8")
