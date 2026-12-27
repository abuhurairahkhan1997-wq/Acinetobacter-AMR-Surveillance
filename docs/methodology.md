# Methodology

This document records every rule in `scripts/clean_acinetobacter.py` and the statistics in `scripts/expected_results.py`, so the results can be audited without reading the code.

## 1. Scope

- **Design:** retrospective, exploratory and descriptive analysis of publicly submitted genomic surveillance records.
- **Unit of analysis:** one isolate (BioSample).
- **Not:** a population-based prevalence study, a clinical diagnostic tool or a peer-reviewed publication.

## 2. Who produced what

| Step | Done by |
|---|---|
| Isolation, sequencing and laboratory susceptibility testing | Submitting laboratories |
| Genome assembly (where reads were submitted) and AMRFinderPlus screening | NCBI Pathogen Detection pipeline |
| Cleaning, grouping, carbapenemase classification, validation and visualisation | This project |

The project never re-runs AMRFinderPlus. Gene calls are used exactly as reported in `AMR_genotypes_core`.

## 3. Import and de-duplication

- The TSV is read with every column as text, and NCBI's `NULL` is treated as missing. The raw file is never written to.
- Values such as "missing", "not collected", "not provided", "unknown", "restricted access", "na" and "-" are treated as missing.
- 11 BioSamples appear twice (22 rows), because NCBI re-analysed them. The entry with the latest `target_creation_date` is kept, which removes 11 rows and leaves **63,329 isolates**.

## 4. Metadata cleaning

| Field | Rule |
|---|---|
| Species | First two words of `scientific_name`. "Acinetobacter calcoaceticus/baumannii" becomes "Acinetobacter sp.". |
| Species group | The six most frequent species; the rest become "Other Acinetobacter". |
| Country | Text before ":" in `geo_loc_name`. Fixes: Viet Nam → Vietnam; Korea → South Korea (all 16 records checked by hand: 11 Seongnam, 5 "Korea: South"); Czech Republic → Czechia; Turkiye → Turkey; Afganistan → Afghanistan; Cote d'Ivoire → Ivory Coast. Ambiguous origins (Germany/Syria, Germany/Libya) and "Pacific Ocean" become Unknown. |
| Collection year | First four digits of `collection_date`. A range within one year keeps that year; a multi-year range (401 isolates) gets no year. Years outside 1900–2026 are treated as implausible (none found). |
| Host group | Regular-expression rules: Human (e.g. *Homo sapiens*, patient), Plant (e.g. vegetable, wheat, rice), Environment (e.g. soil, water, hospital surface), Unknown (missing or "pure culture"), otherwise Animal. Remaining animal hosts were checked by hand. |
| Source group | Word-boundary regular expressions, checked in this order: Environment, Rectal/faecal, Blood, Respiratory, Urine, Wound/skin/tissue, Other body fluid, otherwise "Other / unspecified clinical". Missing becomes Unknown. Word boundaries stop "during" matching urine, or "infection" matching faeces. "Hospital" or "ICU" on its own describes a setting, not a specimen, so it goes to Other / unspecified clinical. |

## 5. AMR genes

- `AMR_genotypes_core` is split on commas into one row per determinant (808,313 rows; 1,092 distinct labels).
- A suffix after "=" is the AMRFinderPlus hit type (e.g. `PARTIAL_END_OF_CONTIG`, `POINT`). With no suffix, the hit is a complete gene.
- Drug class comes from symbol-prefix rules (e.g. `bla` → Beta-lactam, `aac/aad/ant/aph/arm/rmt` → Aminoglycoside, `gyrA/parC/qnr` → Quinolone, `tet` → Tetracycline, `mcr/pmr/lpx` → Colistin, `ade/aba` → Efflux/other). Nearly every isolate has a β-lactam gene because *bla*ADC and *bla*OXA-51-like genes are intrinsic.

### Acquired carbapenemase classification

| Family | Alleles counted |
|---|---|
| OXA-23-like | OXA-23, -27, -49, -73, -133, -146, -225, -239 |
| OXA-24/40-like | OXA-24, -25, -26, -33, -40, -72, -160, -207 |
| OXA-58-like | OXA-58, -96, -97, -164 |
| OXA-143-like | OXA-143, -182, -231, -253, -255 |
| OXA-235-like | OXA-235, -236, -237 |
| Metallo-β-lactamases and KPC | any allele of NDM, IMP, VIM, SIM, SPM, GIM, KPC |

Excluded on purpose:

- **OXA-51-like** genes are intrinsic to *A. baumannii*.
- **GES** variants: only some have carbapenemase activity.
- Family-level calls without an allele (e.g. `blaOXA`).

Status per isolate:

- **Yes:** at least one *complete* gene from the list.
- **Uncertain:** listed genes found only as partial hits (3 isolates).
- **Not analysed:** NCBI did not run AMRFinderPlus (`amrfinder_applied` = 0; 1 isolate). Its gene counts are set to empty.
- **No:** analysed, with no listed gene.

Positivity is Yes / (Yes + No) = 51,785 / 63,325 = **81.8%**.

## 6. Laboratory susceptibility (AST)

- `AST_phenotypes` is split into antibiotic=result pairs. "ND" (not determined) is dropped.
- Accepted codes: R, I, S and NS (non-susceptible). Any other code stops the script instead of being guessed.
- If an antibiotic appears twice for the same isolate, the least susceptible call is kept (R > NS > I > S).
- `has_ast` = Yes when at least one usable call remains: 1,230 isolates. NCBI lists 1,231 as tested, but one has only ND calls.

## 7. Statistics

| Analysis | Method |
|---|---|
| Positivity by year | Yes/(Yes+No) per year, 2005–2026. Spearman correlation of year vs positivity, as a description only. |
| Box plot | Median, quartiles and 1.5 × IQR outliers of core AMR gene count by species group. |
| Final regression (dashboard) | Ordinary least squares and Pearson correlation of core AMR gene count vs resistant / (resistant + intermediate + susceptible), using NCBI summary counts; n = 1,230. Result: r = 0.563, R² = 0.317014, slope = 0.0358 (3.58 percentage points per gene), p < 0.0001. |
| Earlier analysis (not on the dashboard) | Gene count vs number of resistant drugs: r = 0.44, R² = 0.194. Replaced because absolute counts depend on how many antibiotics each laboratory tested. |
| Source groups | Chi-square test of source group × carbapenemase status (known sources only). |

**Why the simple linear model is only descriptive:** the outcome is a bounded proportion (0–1), antibiotic panels differ between laboratories, and isolates from the same outbreak or BioProject are not independent. A beta or logistic model with clustering would be the next step.

## 8. Validation

- `scripts/expected_results.py` re-calculates every dashboard number from the CSVs.
- `scripts/validate_project.py` checks file hashes, row counts, key uniqueness, links between tables, headline numbers, the regression and the packaged workbook.
- Re-running the cleaning script on the raw file reproduced all three CSVs byte for byte (tested on 8 December 2026).
- Dashboard values were compared with the Python results by inspecting the workbook XML and the cached KPI values in the workbook (63,329 isolates; 121 countries). The dashboard itself was not click-tested as part of this comparison.
