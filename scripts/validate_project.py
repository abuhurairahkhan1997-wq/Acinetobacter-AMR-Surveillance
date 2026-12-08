"""
Automated checks for the repository: file integrity, table relationships,
headline numbers, the final regression and the Tableau package.

Author: Pathan Abu Hurairah Rahman

Usage (from the repository root):
    python scripts/validate_project.py
    python scripts/validate_project.py --raw path/to/PDG000000010.1956.metadata.tsv

Each check prints PASS, FAIL or WARN. The script exits with code 1 if any
check fails. WARN items need a manual action but do not break anything.
"""
import argparse
import hashlib
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
TWBX = ROOT / "tableau" / "Acinetobacter_AMR_Surveillance.twbx"

RAW_SHA256 = "81dd42a0ed9cc91b978767198c00c03fd425e453718d9a28ba74d43fcbb9deb0"
RAW_ROWS, RAW_COLS = 63_340, 67

results = []


def check(name, ok, detail="", warn=False):
    status = "PASS" if ok else ("WARN" if warn else "FAIL")
    results.append(status)
    print(f"[{status}] {name}" + (f" - {detail}" if detail else ""))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def close(a, b, tol):
    return abs(a - b) <= tol


ap = argparse.ArgumentParser()
ap.add_argument("--raw", help="optional path to the original NCBI TSV")
args = ap.parse_args()

print("== 1. File integrity")
sums_file = ROOT / "data" / "checksums.sha256"
for line in sums_file.read_text().splitlines():
    if not line.strip() or line.startswith("#"):
        continue
    digest, rel = line.split(maxsplit=1)
    path = ROOT / rel.strip().lstrip("*")
    check(f"checksum {rel}", path.exists() and sha256(path) == digest)

GENES_CSV_SHA256 = "4e0811f99830cdd1cb289ed46c1170e31a99d43b0b233ca5b8f5ab81c394a175"
if (CLEAN / "acinetobacter_amr_genes_long.csv").exists():
    check("checksum of unzipped AMR gene table",
          sha256(CLEAN / "acinetobacter_amr_genes_long.csv") == GENES_CSV_SHA256)

if args.raw:
    raw = Path(args.raw)
    check("raw TSV SHA-256", sha256(raw) == RAW_SHA256)
    df_raw = pd.read_csv(raw, sep="\t", dtype=str, na_values=["NULL"],
                         keep_default_na=False)
    check("raw TSV shape", df_raw.shape == (RAW_ROWS, RAW_COLS),
          f"{df_raw.shape}")

print("\n== 2. Tables and relationships")
iso = pd.read_csv(CLEAN / "acinetobacter_isolates_clean.csv", low_memory=False)
gcsv = CLEAN / "acinetobacter_amr_genes_long.csv"
genes = pd.read_csv(gcsv if gcsv.exists() else
                    CLEAN / "acinetobacter_amr_genes_long.zip")
ast = pd.read_csv(CLEAN / "acinetobacter_ast_long.csv")
check("isolates rows = 63,329", len(iso) == 63_329, f"{len(iso):,}")
check("isolates columns = 32", iso.shape[1] == 32, f"{iso.shape[1]}")
check("AMR gene rows = 808,313", len(genes) == 808_313, f"{len(genes):,}")
check("AST rows = 18,704", len(ast) == 18_704, f"{len(ast):,}")
check("target_acc unique in isolates", iso.target_acc.is_unique)
check("biosample_acc unique in isolates", iso.biosample_acc.is_unique)
check("target_acc format PDT#########.#",
      iso.target_acc.str.fullmatch(r"PDT\d{9}\.\d+").all())
ids = set(iso.target_acc)
check("every gene row links to an isolate", genes.target_acc.isin(ids).all())
check("every AST row links to an isolate", ast.target_acc.isin(ids).all())
check("one AST row per isolate-antibiotic",
      not ast.duplicated(["target_acc", "antibiotic"]).any())

print("\n== 3. Headline numbers")
definite = iso.carbapenemase_positive.isin(["Yes", "No"])
pos = (iso.loc[definite, "carbapenemase_positive"] == "Yes").mean() * 100
status = iso.carbapenemase_positive.value_counts()
check("carbapenemase status counts 51,785 / 11,540 / 3 / 1",
      [status.get(k, 0) for k in ["Yes", "No", "Uncertain", "Not analysed"]]
      == [51_785, 11_540, 3, 1])
check("carbapenemase positivity 81.8%", close(pos, 81.8, 0.05), f"{pos:.2f}%")
check("known countries = 121",
      iso.loc[iso.country != "Unknown", "country"].nunique() == 121)
check("median core AMR genes = 14", iso.number_core_amr_genes.median() == 14)
check("isolates with AST = 1,230", (iso.has_ast == "Yes").sum() == 1_230)
check("USA = 24,966 and China = 12,090",
      (iso.country == "USA").sum() == 24_966
      and (iso.country == "China").sum() == 12_090)
check("OXA-23-like profile = 37,377",
      (iso.carbapenemase_profile == "OXA-23-like").sum() == 37_377)
check("distinct gene labels = 1,092", genes.gene.nunique() == 1_092)
check("antibiotics in AST = 50", ast.antibiotic.nunique() == 50)

print("\n== 4. Final regression (dashboard scatter plot)")
a = iso[iso.has_ast == "Yes"].copy()
den = (a.number_drugs_resistant + a.number_drugs_intermediate
       + a.number_drugs_susceptible)
a["pct"] = a.number_drugs_resistant / den.where(den > 0)
a = a.dropna(subset=["pct", "number_core_amr_genes"])
r, p = stats.pearsonr(a.number_core_amr_genes, a.pct)
lr = stats.linregress(a.number_core_amr_genes, a.pct)
check("regression n = 1,230", len(a) == 1_230, f"{len(a):,}")
check("R-squared = 0.317014", close(r ** 2, 0.317014, 5e-7), f"{r ** 2:.6f}")
check("Pearson r ~ 0.563", close(r, 0.563, 0.0005), f"{r:.4f}")
check("slope ~ 0.0358204", close(lr.slope, 0.0358204, 5e-7), f"{lr.slope:.7f}")
check("p < 0.0001", p < 1e-4, f"{p:.2e}")

print("\n== 5. Tableau package")
check("packaged workbook present", TWBX.exists())
if TWBX.exists():
    size_mb = TWBX.stat().st_size / 2 ** 20
    check("workbook under 25 MiB (GitHub browser limit)", size_mb < 25,
          f"{size_mb:.1f} MiB")
    with zipfile.ZipFile(TWBX) as z:
        names = z.namelist()
        twb = [n for n in names if n.endswith(".twb")]
        for f in ["acinetobacter_isolates_clean.csv",
                  "acinetobacter_amr_genes_long.csv",
                  "acinetobacter_ast_long.csv"]:
            check(f"packaged data includes {f}",
                  any(n.endswith(f) for n in names))
        xml = z.read(twb[0]).decode("utf-8") if twb else ""
    check("no absolute Windows/Unix user paths in workbook",
          not re.search(r"[A-Za-z]:[\\/]Users|/home/|/Users/", xml))
    check("context filter on Top 10 AMR Genes",
          "Action (Country)]' context='true'" in xml
          or re.search(r"Action \(Country\)\]'[^>]*context='true'", xml)
          is not None)
    check("scatter formula uses R+I+S denominator",
          "[number_drugs_intermediate]" in xml)

print("\n== 6. Publication items needing a manual step")
img = ROOT / "images" / "dashboard.png"
check("images/dashboard.png exported from Tableau", img.exists(),
      "export it from Tableau before uploading", warn=True)
docs_text = "".join((ROOT / f).read_text(encoding="utf-8")
                    for f in ["README.md", "data/README.md"])
check("README files have no unfilled placeholders",
      "TODO-" not in docs_text,
      "search README.md and data/README.md for 'TODO-'", warn=True)
check("LICENSE file present", (ROOT / "LICENSE").exists(),
      "add once you have chosen a licence", warn=True)

n_fail, n_warn = results.count("FAIL"), results.count("WARN")
print(f"\nSummary: {results.count('PASS')} PASS, {n_warn} WARN, {n_fail} FAIL")
sys.exit(1 if n_fail else 0)
