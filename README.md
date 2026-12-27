# Global Genomic Surveillance of Antimicrobial Resistance in *Acinetobacter*

**A Python and Tableau-based exploratory analysis of 63,329 isolates from NCBI Pathogen Detection**

Author: **Pathan Abu Hurairah Rahman** · MSc Bioinformatics (University of Liverpool) · MSc Medical Biotechnology · BSc Biotechnology

> Independent portfolio project, made alongside my SkillVersed Data Analytics and Gen AI programme (PGDA0526). It is not affiliated with, sponsored by or endorsed by NCBI, the National Library of Medicine, the University of Liverpool or SkillVersed, and it has not been peer reviewed.

---

## Executive summary

This project takes the full public NCBI Pathogen Detection metadata release for *Acinetobacter* (version `PDG000000010.1956`, 63,340 records) and turns it into a clean, reproducible dataset and an interactive Tableau dashboard about antimicrobial resistance (AMR).

| Result | Value |
|---|---|
| Unique isolates after de-duplication | 63,329 |
| Countries with a known location | 121 |
| *A. baumannii* share of isolates | 97.0% |
| Acquired carbapenemase positivity (definite calls only) | 81.8% (51,785 of 63,325) |
| Most common carbapenemase profile | OXA-23-like (37,377 isolates, 59.0%) |
| Median core AMR genes per isolate | 14 |
| Isolates with laboratory AST results | 1,230 (1.94%) |
| Core AMR genes vs % resistant antibiotics | Pearson r = 0.563, R² = 0.317, n = 1,230 |

All percentages describe **isolates that were sequenced and submitted to NCBI**. They are not estimates of how common resistance is in patients or countries.

## Dashboard

![Acinetobacter AMR Surveillance Dashboard](images/dashboard.png)

*Static preview with no country selected, assembled from Tableau captures. Text spacing can look slightly different in Tableau.*

- **Interactive dashboard:** Available through the downloadable Tableau packaged workbook below. Online publication to Tableau Public is currently deferred.
- **Workbook:** [`tableau/Acinetobacter_AMR_Surveillance.twbx`](tableau/Acinetobacter_AMR_Surveillance.twbx) (packaged with its data, opens in Tableau Desktop or the free Tableau Public app)

## Background

*Acinetobacter baumannii* is a hospital-associated Gram-negative bacterium that often resists many antibiotics. Carbapenem-resistant *A. baumannii* is in the **critical** group of the WHO Bacterial Priority Pathogens List 2024. In this species, carbapenem resistance is mainly caused by acquired class D β-lactamase (OXA) genes, especially *bla*OXA-23. Every *A. baumannii* genome also carries an intrinsic *bla*OXA-51-like gene, which is why this project counts only acquired carbapenemase families.

NCBI Pathogen Detection collects bacterial genomes submitted by laboratories worldwide and screens each one with AMRFinderPlus. That makes it a large, open resource for looking at resistance genes across countries and years.

## Research questions

1. Where do the submitted isolates come from, and how have isolate collection patterns changed over time?
2. How often do isolates carry an acquired carbapenemase gene, and which families dominate?
3. Which core AMR determinants are most common?
4. Does the AMR gene burden differ between *Acinetobacter* species?
5. In isolates with laboratory susceptibility results, is a higher gene count associated with a higher share of resistant antibiotics?
6. Can genomic and phenotypic data be combined in one interactive, reproducible dashboard?

## Data source and provenance

| Item | Detail |
|---|---|
| Source | NCBI Pathogen Detection, *Acinetobacter* (National Center for Biotechnology Information, U.S. National Library of Medicine) |
| Dataset | `PDG000000010`, version `PDG000000010.1956` |
| File | `PDG000000010.1956.metadata.tsv`: 61,254,656 bytes, 63,340 rows, 67 columns |
| SHA-256 | `81dd42a0ed9cc91b978767198c00c03fd425e453718d9a28ba74d43fcbb9deb0` |
| Portal | https://www.ncbi.nlm.nih.gov/pathogens/ |
| Accessed | Original download date not recorded |

The raw file is not stored here; see [`data/README.md`](data/README.md) for how to obtain it, the terms of use and attribution. NCBI keeps only a limited history of Pathogen Detection releases, so version 1956 may no longer be downloadable. The checksum above lets anyone confirm they have the same file.

**What NCBI did and what this project did.** Laboratories worldwide submitted sequencing reads or assemblies. NCBI's pipeline assembled the reads where needed, ran AMRFinderPlus and attached any laboratory susceptibility results the submitters provided. This project did not sequence, assemble or run AMRFinderPlus, and it did not perform any laboratory testing. It took the NCBI-reported genotypes and susceptibility results and then cleaned, classified, validated and visualised them.

## Method

```mermaid
flowchart LR
    A[NCBI metadata TSV<br/>63,340 x 67] --> B[clean_acinetobacter.py]
    B --> C[Isolates table<br/>63,329 rows]
    B --> D[AMR gene table<br/>808,313 rows]
    B --> E[AST table<br/>18,704 rows]
    B --> Q[qc_report.txt]
    C & D & E --> F[Tableau data model<br/>related on target_acc]
    F --> G[Interactive dashboard]
    C & D & E --> H[expected_results.py<br/>validate_project.py]
    H --> I[Independent check of<br/>every dashboard number]
```

**Cleaning steps** (details in [`docs/methodology.md`](docs/methodology.md)):

1. Read the TSV as text and treat NCBI `NULL` as missing. The raw file is never changed.
2. De-duplicate by BioSample, keeping the most recent entry (11 rows removed, giving 63,329 isolates).
3. Standardise species, country and region. Derive the collection year only when it is unambiguous (multi-year ranges are excluded).
4. Group host and isolation source using documented keyword rules. Unknown values stay **Unknown**.
5. Split the AMRFinderPlus core genotypes into one row per isolate and gene, and map each gene to a drug class.
6. Flag acquired carbapenemases with a conservative allele list: OXA-23, -24/40, -58, -143 and -235-like, plus NDM, IMP, VIM, KPC, SIM, SPM and GIM. Intrinsic OXA-51-like genes and GES are excluded. Only **complete** gene hits count as positive. Partial hits are **Uncertain**, and the one genome NCBI did not analyse is **Not analysed**.
7. Reshape laboratory susceptibility calls into one row per isolate and antibiotic (R, I, S, NS).
8. Re-calculate every dashboard number independently in Python.

## Tableau data model

The three tables are linked with Tableau **relationships** on `target_acc` (the NCBI isolate ID): one isolate row relates to many gene rows and to many AST rows. They are three views of the **same** isolates, not separate populations. Because one isolate appears in many gene rows, every count uses `COUNTD([target_acc])` to avoid inflated totals.

Key calculated fields:

| Field | Formula (simplified) |
|---|---|
| Total Isolates | `COUNTD([target_acc])` |
| Carbapenemase Positive % | `COUNTD(isolates = "Yes") / COUNTD(isolates = "Yes" or "No")` |
| Isolates Carrying Gene | `COUNTD([target_acc (genes table)])` |
| Median Core AMR Genes | `MEDIAN([number_core_amr_genes])` |
| Resistant % (determinate) | `R / (R + I + S)`, null when the denominator is 0 |

## Dashboard contents

Size: 1400 × 2300 px. Five KPI cards and eight charts:

| Chart | Question | Note |
|---|---|---|
| Isolates by Collection Year (line) | How has submission changed? | 2000–2026; 2026 is a partial year |
| Carbapenemase Positivity by Year (line) | Has the positive share changed? | 2005–2026; Yes/(Yes+No) |
| Top 10 Countries (bar) | Who contributes the data? | USA + China = 58.5% |
| Top 10 AMR Genes (bar) | Which determinants are common? | Re-ranks for the selected country |
| Global Carbapenemase Distribution (map) | How does positivity vary by country? | Countries with ≥100 isolates |
| Carbapenemase Profile (donut) | Which families dominate? | Denominator = all isolates |
| Core AMR Genes vs Resistance (scatter + trend line) | Is gene count associated with resistance? | AST subset, n = 1,230 |
| Core AMR Genes by Species Group (box plot) | Does gene burden differ by species? | Outliers beyond 1.5 × IQR |

**Interaction:** click a country on the map or the country bar chart to filter the KPIs and other charts, and click again to clear. There are no drop-down filters or date sliders. Click-testing in Tableau is listed as a manual check in [`docs/tableau_guide.md`](docs/tableau_guide.md).

## Main findings

- **Carbapenemase genes are very common among submitted isolates.** 81.8% of isolates with a definite call carry one. OXA-23-like is by far the most common family: it is the sole family in 37,377 isolates and is present in 40,882 isolates overall.
- **The positive share rises over time**, from 30.7% of isolates collected in 2005 to 91.1% in 2025. This may partly reflect which isolates laboratories chose to sequence.
- **Countries differ widely**, from 14.9% (Japan) to over 96% (Vietnam, Greece, Nepal, Latvia, Serbia) among countries with at least 100 isolates.
- ***A. baumannii* carries far more core AMR genes** (median 14) than the other species (median 2–3).
- **Gene burden tracks phenotype, but only partly.** Each additional core gene is associated with about 3.6 percentage points more resistant antibiotics (R² = 0.317). In the AST subset, 75.1% of carbapenemase-positive isolates were imipenem-resistant, compared with 6.0% of negative isolates.

A short technical report is in [`reports/scientific_report.pdf`](reports/scientific_report.pdf). More detail is in [`reports/findings.md`](reports/findings.md), and every number can be checked in [`reports/expected_results.md`](reports/expected_results.md).

## Limitations

- **Selection bias.** The data are isolates someone chose to sequence, often resistant or outbreak strains. The percentages are not population prevalence.
- **Uneven geography.** Two countries supply 58.5% of isolates, and small-country percentages are unstable.
- **Missing metadata.** Country is unknown for 8.2% of isolates, collection year is unusable for 10.9%, host for 15.3% and isolation source for 24.9%.
- **Limited phenotype data.** Only 1.94% of isolates have laboratory AST results, and each laboratory tested a different set of antibiotics.
- **Clustered isolates.** Isolates from the same outbreak, lineage or BioProject are not independent, so the regression p-value is optimistic.
- **Gene presence is not expression.** For example, promoter elements such as IS*Aba1* were not assessed.
- **Rule-based grouping.** Isolation-source groups come from keyword rules on free text, and the carbapenemase list is deliberately conservative.
- **Association is not causation.** The regression is descriptive, not a predictive or diagnostic model.

## Repository structure

```
Acinetobacter-AMR-Surveillance/
├── README.md
├── CITATION.cff
├── LICENSE
├── requirements.txt
├── scripts/
│   ├── clean_acinetobacter.py   raw TSV -> 3 clean tables + QC report
│   ├── expected_results.py      re-calculates every dashboard number
│   ├── validate_project.py      integrity, relationship and result checks
│   └── make_figures.py          static figures for the report
├── data/
│   ├── README.md                provenance, terms of use, how to get the raw file
│   ├── checksums.sha256
│   └── clean/                   isolates CSV, AST CSV, AMR gene table (zipped)
├── tableau/
│   ├── Acinetobacter_AMR_Surveillance.twbx
│   └── README.md
├── images/dashboard.png
├── docs/                        methodology, data dictionary, Tableau guide, reproducibility
└── reports/                     QC report, expected results, findings, technical report
                                 (Markdown + PDF), figures, validation report
```

## How to reproduce

Requires Python 3.13 (validated on Python 3.13.17 with the pinned dependencies). From the repository root:

```bash
python -m pip install -r requirements.txt

# 1. Check the stored files and headline results (no raw file needed)
python scripts/validate_project.py

# 2. Optional: rebuild everything from the raw NCBI file
python scripts/clean_acinetobacter.py path/to/PDG000000010.1956.metadata.tsv data/clean
python scripts/expected_results.py data/clean reports/expected_results.md
python scripts/make_figures.py data/clean reports/figures
python scripts/validate_project.py --raw path/to/PDG000000010.1956.metadata.tsv
```

Rebuilding from the raw file reproduces the stored CSVs byte for byte. Full steps are in [`docs/reproducibility_guide.md`](docs/reproducibility_guide.md).

**Opening the workbook:** install Tableau Desktop or the free Tableau Public app, then open `tableau/Acinetobacter_AMR_Surveillance.twbx`. The data are packaged inside, so no path changes are needed.

## Tools

Python (pandas, NumPy, SciPy) · Tableau · NCBI Pathogen Detection · AMRFinderPlus results (as reported by NCBI) · Git and GitHub

## Future work

- Account for clustering, for example by keeping one isolate per SNP cluster or modelling BioProject as a random effect.
- Add sequence type and international clone, and compare trends between clones.
- Use logistic or beta regression with country, year and source as covariates instead of a simple linear fit.
- Compare with external surveillance such as WHO GLASS.

## Citation and attribution

If you use this work, please cite it using [`CITATION.cff`](CITATION.cff). Please also acknowledge the data source:

- NCBI Pathogen Detection, *Acinetobacter*, release `PDG000000010.1956`. National Center for Biotechnology Information, U.S. National Library of Medicine. https://www.ncbi.nlm.nih.gov/pathogens/
- Feldgarden M, *et al.* AMRFinderPlus and the Reference Gene Catalog facilitate examination of the genomic links among antimicrobial resistance, stress response, and virulence. *Sci Rep* 2021;11:12728. https://doi.org/10.1038/s41598-021-91456-0
- The original data were generated and submitted by many laboratories, whose BioProject and BioSample records are listed in the cleaned data (`bioproject_acc`, `biosample_acc`).

## Licence

- **Code and documentation:** MIT (see [`LICENSE`](LICENSE))
- **Data:** the NCBI-derived tables are **not** covered by the code licence. NCBI places no restrictions of its own on the use or redistribution of its molecular data, but individual submitters may claim rights in their data. See [`data/README.md`](data/README.md).

## Author

**Pathan Abu Hurairah Rahman**
Bioinformatics and data analytics · Liverpool, United Kingdom
[GitHub](https://github.com/abuhurairahkhan1997-wq) · [LinkedIn](https://www.linkedin.com/in/pathan-abuhurairah-rahman-1997-khan)
