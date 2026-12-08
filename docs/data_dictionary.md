# Data dictionary

All three tables share the key **`target_acc`**. "NCBI" means the value is copied from the NCBI Pathogen Detection metadata (possibly with light cleaning). "Derived" means it was created by `scripts/clean_acinetobacter.py`.

## 1. `acinetobacter_isolates_clean.csv` (63,329 rows × 32 columns)

One row per isolate (BioSample).

| Column | Type | Origin | Description |
|---|---|---|---|
| `target_acc` | text | NCBI | Pathogen Detection isolate accession (`PDT#########.#`). Unique. Key to the other tables. |
| `biosample_acc` | text | NCBI | BioSample accession. Unique after de-duplication. |
| `asm_acc` | text | NCBI | GenBank assembly accession. Empty for 5,302 isolates that NCBI assembled from reads without a public assembly. |
| `bioproject_acc` | text | NCBI | Submitting BioProject (2,627 distinct). Useful for spotting clustered submissions. |
| `species` | text | Derived | Genus + species from `scientific_name`, with strain names removed. |
| `species_group` | text | Derived | The six most common species; all others are "Other Acinetobacter". |
| `country` | text | Derived | Country part of `geo_loc_name`, with spellings standardised (e.g. Viet Nam → Vietnam, Korea → South Korea). "Unknown" if missing. |
| `region` | text | Derived | Text after the colon in `geo_loc_name` (city or region), if given. |
| `collection_year` | integer | Derived | Year from `collection_date`. Empty if missing, or if the date is a range spanning more than one year. |
| `decade` | integer | Derived | `collection_year` rounded down to the decade. |
| `date_precision` | text | Derived | day, month, year, range within one year, multi-year range or missing. |
| `host` | text | NCBI | Host as submitted. |
| `host_group` | text | Derived | Human, Animal, Plant, Environment or Unknown (keyword rules). |
| `isolation_source` | text | NCBI | Isolation source as submitted (free text). |
| `source_group` | text | Derived | Blood, Respiratory, Urine, Wound/skin/tissue, Rectal/faecal, Other body fluid, Environment, Other/unspecified clinical or Unknown (keyword rules). |
| `epi_type` | text | NCBI | clinical, environmental/other or Unknown. |
| `asm_level` | text | NCBI | Contig, Scaffold, Chromosome, Complete Genome or "No assembly". |
| `genome_size_mb` | number | Derived | Assembly length in megabases. |
| `asm_stats_n_contig` | integer | NCBI | Number of contigs. |
| `asm_stats_contig_n50` | integer | NCBI | Contig N50 (bp). |
| `number_amr_genes` | number | NCBI | All AMR elements reported by AMRFinderPlus (including "plus" elements). Empty if not analysed. |
| `number_core_amr_genes` | number | NCBI | Core AMR elements reported by AMRFinderPlus. **Used on the dashboard.** Empty if not analysed. |
| `number_stress_genes` | number | NCBI | Stress-response elements (metal, biocide, heat). |
| `carbapenemase_positive` | text | Derived | Yes (≥1 complete acquired carbapenemase gene), No, Uncertain (partial hits only) or Not analysed. |
| `carbapenemase_profile` | text | Derived | Mutually exclusive category: one family name, "Multiple families", "None detected", "Partial gene only" or "Not analysed". |
| `carbapenemase_families` | text | Derived | Comma-separated list of complete carbapenemase families, or "None". (Note: pandas reads "None" as missing by default.) |
| `has_ast` | text | Derived | Yes if the isolate has at least one usable laboratory AST call (R, I, S or NS). |
| `number_drugs_tested` | integer | NCBI | Antibiotics listed in the AST record (can include "not determined"). |
| `number_drugs_resistant` | integer | NCBI | Antibiotics reported resistant. |
| `number_drugs_intermediate` | integer | NCBI | Antibiotics reported intermediate. |
| `number_drugs_susceptible` | integer | NCBI | Antibiotics reported susceptible. |
| `amrfinder_analysis_type` | text | NCBI | COMBINED (protein + nucleotide) or NUCLEOTIDE. Empty for the one isolate not analysed. |

## 2. `acinetobacter_amr_genes_long` (808,313 rows × 8 columns)

One row per isolate × core AMR determinant, from NCBI's `AMR_genotypes_core` field.

| Column | Description |
|---|---|
| `target_acc` | Isolate key. |
| `gene_symbol_raw` | Symbol as reported, including any hit-type suffix (e.g. `blaOXA-23=PARTIAL_END_OF_CONTIG`). |
| `gene` | Symbol without the suffix (1,092 distinct labels). |
| `hit_type` | COMPLETE (no suffix), POINT (point mutation), or the AMRFinderPlus partial or mistranslation tag. |
| `drug_class` | Broad drug class from symbol-prefix rules (e.g. `bla` → Beta-lactam, `aac/aph/ant` → Aminoglycoside). |
| `carbapenemase_family` | Acquired carbapenemase family if the allele is on the documented list, otherwise empty. |
| `is_carbapenemase` | Yes / No. |
| `is_point_mutation` | Yes / No. |

## 3. `acinetobacter_ast_long.csv` (18,704 rows × 6 columns)

One row per isolate × antibiotic, from NCBI's `AST_phenotypes` field. "Not determined" calls are dropped. If an antibiotic was reported more than once, the least susceptible call is kept (R > NS > I > S).

| Column | Description |
|---|---|
| `target_acc` | Isolate key. |
| `antibiotic` | Antibiotic name (50 distinct). |
| `result` | R, I, S or NS. |
| `result_label` | Resistant, Intermediate, Susceptible or Non-susceptible. |
| `is_resistant` | 1 if R, else 0. |
| `is_non_susceptible` | 1 if R, I or NS, else 0. |
