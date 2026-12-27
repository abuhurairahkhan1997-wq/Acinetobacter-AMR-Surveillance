# Global Genomic Surveillance of Antimicrobial Resistance in *Acinetobacter*: A Python and Tableau-Based Exploratory Analysis

**Pathan Abu Hurairah Rahman**
MSc Bioinformatics (University of Liverpool) · MSc Medical Biotechnology · BSc Biotechnology

Technical report, version 1.0, December 2026. Independent portfolio study; not peer reviewed. Not affiliated with or endorsed by NCBI or the University of Liverpool.

## Abstract

**Background.** Carbapenem-resistant *Acinetobacter baumannii* is a critical-priority pathogen, and its resistance is driven mainly by acquired OXA-type carbapenemase genes. Public genome collections such as NCBI Pathogen Detection make it possible to describe resistance-gene content across many countries and years.

**Methods.** The full *Acinetobacter* metadata release PDG000000010.1956 (63,340 records, 67 fields) was cleaned with a reproducible Python pipeline and de-duplicated by BioSample (63,329 isolates). The NCBI-reported AMRFinderPlus core genotypes were reshaped into 808,313 isolate–gene rows. Acquired carbapenemases were classified with a conservative, documented allele list, and laboratory susceptibility results were reshaped into 18,704 isolate–antibiotic rows. The results were visualised in an interactive Tableau dashboard and every figure was re-calculated independently in Python.

**Results.** *A. baumannii* made up 97.0% of isolates, and the USA and China together supplied 58.5%. Among isolates with a definite call, 81.8% (51,785/63,325) carried an acquired carbapenemase gene. OXA-23-like was the sole family in 37,377 isolates (59.0%) and was present in 40,882. The positive share rose from 30.7% (2005) to 91.1% (2025) of submitted isolates. Median core AMR gene count was 14 in *A. baumannii* and 2–3 in other species. In 1,230 isolates with laboratory results, core gene count was positively associated with the share of resistant antibiotics (r = 0.563, R² = 0.317; 3.58 percentage points per gene).

**Conclusions.** Submitted *Acinetobacter* genomes are dominated by OXA-23-like carbapenemase carriers, and gene burden tracks phenotype only partly. Because the data reflect which isolates were chosen for sequencing, these figures describe the database, not population prevalence.

## 1. Introduction

*Acinetobacter baumannii* is a Gram-negative opportunistic pathogen strongly associated with hospital infections. The WHO Bacterial Priority Pathogens List 2024 keeps carbapenem-resistant *A. baumannii* in its critical group [1].

In this species, carbapenem resistance arises mainly through carbapenem-hydrolysing class D β-lactamases. The acquired OXA-23-like, OXA-24/40-like and OXA-58-like enzymes are carried on mobile elements. Every *A. baumannii* genome also carries a chromosomal OXA-51-like gene, which confers resistance only when strongly expressed [2]. Analyses of public genomes have identified *bla*OXA-23 as the most widespread carbapenem-resistance determinant across clonal types [3].

NCBI Pathogen Detection gathers bacterial genomes submitted by laboratories worldwide and screens them with AMRFinderPlus, which uses a curated reference catalogue of resistance genes and point mutations [4, 5]. Its downloadable metadata files make it possible to take a reproducible, whole-database view of resistance-gene content.

This project shows how such a release can be turned into a validated analytical dataset and an interactive dashboard, while being clear about what the data can and cannot say.

## 2. Objectives

1. Describe the geographic and temporal distribution of submitted isolates.
2. Quantify acquired carbapenemase carriage and its families.
3. Identify the most frequent core AMR determinants.
4. Compare AMR gene burden between species groups.
5. Assess the association between core gene count and phenotypic resistance in isolates with laboratory results.
6. Build a reproducible pipeline and an interactive dashboard whose numbers can be checked independently.

## 3. Materials and methods

### 3.1 Data source and provenance

The input was `PDG000000010.1956.metadata.tsv`, from NCBI Pathogen Detection (*Acinetobacter*): 61,254,656 bytes, 63,340 rows, 67 columns, SHA-256 `81dd42a0…fcbb9deb0`.

NCBI places no restrictions of its own on the use of its molecular data, but individual submitters may claim rights [6]. Isolate, BioSample and BioProject identifiers were kept so that every record can be traced to its submitter.

The author did not sequence, assemble or annotate genomes, and did not perform susceptibility testing. Genotypes and phenotypes are as reported by NCBI and the submitting laboratories.

### 3.2 Cleaning and quality control

All processing is in `clean_acinetobacter.py`, and the rules are documented in the repository (`docs/methodology.md`).

- **De-duplication.** Eleven BioSamples appeared twice; the latest entry was kept.
- **Standardisation.** Country names were standardised. Collection year was derived only when unambiguous: 401 multi-year ranges were excluded, and 6,517 dates were missing.
- **Grouping.** Host and isolation source were grouped with word-boundary keyword rules, and unknown values were kept as Unknown.
- **Carbapenemase status.**
  - **Positive:** at least one *complete* gene from a conservative list of acquired families (OXA-23/24-40/58/143/235-like, NDM, IMP, VIM, SIM, SPM, GIM, KPC).
  - **Uncertain:** partial hits only (3 isolates).
  - **Not analysed:** no AMRFinderPlus result (1 isolate).
  - **Excluded from the list:** OXA-51-like genes (intrinsic) and GES variants.
- **Susceptibility results.** Calls were reshaped to one row per isolate and antibiotic. Calls of "not determined" were dropped. Unrecognised codes stop the pipeline.

Re-running the pipeline on the raw file reproduces the stored tables byte for byte.

### 3.3 Statistical analysis

- **Proportions.** Carbapenemase positivity uses Yes/(Yes + No).
- **Trend over time.** Summarised with Spearman's ρ as a description only.
- **Gene count and resistance.** Modelled with ordinary least squares and Pearson's r in isolates with laboratory results. The outcome is resistant/(resistant + intermediate + susceptible), from the NCBI summary counts.
- **Source groups.** Compared with a χ² test.

All analyses used Python 3.13 (pandas 3.0.5, SciPy 1.18.1). The dashboard was built in Tableau 2026.2 and its values were cross-checked against `expected_results.py`.

## 4. Results

### 4.1 Dataset

| Table | Rows | Notes |
|---|---:|---|
| Isolates | 63,329 | 32 fields; 121 countries with known location |
| AMR determinants | 808,313 | 1,092 distinct labels |
| Laboratory AST | 18,704 | 1,230 isolates (1.94%), 50 antibiotics |

Metadata were incomplete:

| Field | Unknown or unusable |
|---|---:|
| Country | 8.2% |
| Collection year | 10.9% |
| Host | 15.3% |
| Isolation source | 24.9% |

### 4.2 Geography and time

The USA (24,966; 39.4%) and China (12,090; 19.1%) dominated. Saudi Arabia, India and Germany followed with 1,132–1,784 isolates each (Figure 2). Submissions rose sharply after 2018, peaking at 6,780 isolates collected in 2024 (Figure 1).

![Figure 1. Isolates by collection year.](figures/fig1_isolates_by_year.png)

![Figure 2. Top 10 contributing countries.](figures/fig3_top_countries.png)

### 4.3 Carbapenemase carriage

Of 63,325 isolates with a definite call, 51,785 (81.8%) carried an acquired carbapenemase gene.

- **Profiles** (mutually exclusive; Figure 3): OXA-23-like alone 59.0%, none detected 18.2%, OXA-24/40-like alone 13.1%, multiple families 6.2%.
- **Any carriage**, counting isolates with more than one family: OXA-23-like 40,882 isolates, OXA-24/40-like 8,751 and NDM 4,073. Most NDM carriers also carry OXA-23-like.
- **By country** (countries with ≥100 isolates): positivity ranged from 14.9% (Japan) to 99.1% (Serbia).
- **Over time**, positivity rose from 30.7% (2005) to 91.1% (2025) (ρ = 0.94; Figure 4).

![Figure 3. Carbapenemase profile of all isolates.](figures/fig4_carbapenemase_profiles.png)

![Figure 4. Carbapenemase positivity by collection year.](figures/fig2_positivity_by_year.png)

### 4.4 AMR determinants and species

The most frequent core determinants were:

- ant(3'')-IIa: 97.2%
- gyrA_S81L: 87.9%
- parC_S84L: 80.0%
- blaOXA-23: 64.2%

The intrinsic OXA-51-like allele blaOXA-66 (59.7%) was also in the top ten (Figure 5).

*A. baumannii* carried a median of 14 core determinants (IQR 10–16), compared with medians of 2–3 in *A. pittii*, *A. nosocomialis*, *A. seifertii* and other species (Figure 6).

![Figure 5. Most frequent core AMR determinants.](figures/fig5_top_genes.png)

![Figure 6. Core AMR gene count by species group.](figures/fig7_genes_by_species.png)

### 4.5 Genotype and phenotype

In the 1,230 isolates with laboratory results, the share of resistant antibiotics rose with core gene count (Figure 7):

| Statistic | Value |
|---|---|
| Pearson r | 0.563 |
| R² | 0.317 |
| Slope | 0.0358 (3.58 percentage points per gene) |
| p | < 0.0001 |

For carbapenems specifically:

| Antibiotic | Carbapenemase-positive isolates resistant | Carbapenemase-negative isolates resistant |
|---|---:|---:|
| Imipenem | 75.1% | 6.0% |
| Meropenem | 67.5% | 14.8% |

Reported resistance to three last-line agents:

| Antibiotic | Resistant |
|---|---:|
| Tigecycline | 1.5% |
| Colistin | 8.1% |
| Polymyxin B | 20.9% |

![Figure 7. Core AMR gene count vs share of resistant antibiotics.](figures/fig6_genes_vs_resistance.png)

### 4.6 Isolation source

Among isolates with a known source group, carbapenemase positivity ranged from 76.2% to 91.0% across the clinical groups. Environmental isolates were much lower, at 49.8% (χ² = 2,252, df = 7, p < 0.001).

## 5. Discussion

**Carbapenemase content.** The dominance of OXA-23-like genes agrees with earlier analyses of public *A. baumannii* genomes [3]. The finding that most NDM carriers also carry OXA-23-like shows why mutually exclusive profiles and any-carriage counts must be reported separately.

**Trend over time.** The rising positive share is striking, but it should not be read as a rising prevalence. Sequencing may increasingly have been directed at resistant and outbreak isolates, and a few large national programmes contribute most recent isolates.

**Genotype and phenotype.** The association is consistent but moderate. About two-thirds of the variance is unexplained, as expected when:

- antibiotic panels differ between laboratories;
- gene presence does not guarantee expression (for example, IS*Aba1*-driven promoters were not assessed);
- non-genetic mechanisms, such as efflux and porin loss, are not captured by gene counts.

Within carbapenems, carbapenemase status separated resistant from susceptible phenotypes well, which supports the classification rules.

**Value of the workflow.** The main contribution is methodological. A large, messy public metadata file is turned into a traceable, validated dataset, and every dashboard number can be reproduced by a script.

## 6. Limitations

- **Selection and submission bias.** The data are not population-based.
- **Geographic concentration.** Two countries supply 58.5% of isolates, and small-country estimates are unstable.
- **Missing metadata.** Source is unknown for 24.9% of isolates.
- **Limited, heterogeneous phenotype data.** Only 1.94% of isolates have laboratory results, and 59% of those come from the USA.
- **Non-independence.** Isolates from the same outbreak, lineage or BioProject are correlated, so p-values are optimistic.
- **Model form.** A linear model fitted to a bounded proportion is descriptive only.
- **Rule-based classification.** Keyword grouping and a deliberately conservative carbapenemase list may misclassify some records.
- **Partial year.** 2026 is incomplete.
- **No external validation** against clinical or population surveillance.

## 7. Conclusion

In this public collection of 63,329 *Acinetobacter* genomes, acquired carbapenemase genes, overwhelmingly OXA-23-like, are present in most isolates with a definite call. *A. baumannii* carries far more resistance determinants than related species. Gene burden is moderately associated with the share of antibiotics that laboratories report as resistant.

The project shows a reproducible path from raw surveillance metadata to validated, interactive results. It is also explicit that the results describe submitted genomes, not the burden of resistance in populations.

## 8. Future work

- Adjust for clustering, for example with one isolate per SNP cluster or random effects for BioProject.
- Add sequence type or international clone and compare trends within clones.
- Use beta or logistic regression with country, year and source as covariates.
- Analyse resistance antibiotic by antibiotic, with breakpoint metadata.
- Compare with WHO GLASS or national surveillance data.

## References

1. World Health Organization. *WHO bacterial priority pathogens list, 2024: bacterial pathogens of public health importance to guide research, development and strategies to prevent and control antimicrobial resistance.* Geneva: WHO; 2024. ISBN 9789240093461. https://www.who.int/publications/i/item/9789240093461
2. Evans BA, Amyes SGB. OXA β-lactamases. *Clin Microbiol Rev.* 2014;27(2):241–263. doi:10.1128/CMR.00117-13
3. Hamidian M, Nigro SJ. Emergence, molecular mechanisms and global spread of carbapenem-resistant *Acinetobacter baumannii*. *Microb Genom.* 2019;5(10):e000306. doi:10.1099/mgen.0.000306
4. Feldgarden M, Brover V, Gonzalez-Escalona N, *et al.* AMRFinderPlus and the Reference Gene Catalog facilitate examination of the genomic links among antimicrobial resistance, stress response, and virulence. *Sci Rep.* 2021;11:12728. doi:10.1038/s41598-021-91456-0
5. National Center for Biotechnology Information. NCBI Pathogen Detection: *Acinetobacter*, release PDG000000010.1956. Bethesda (MD): U.S. National Library of Medicine. https://www.ncbi.nlm.nih.gov/pathogens/
6. National Center for Biotechnology Information. NCBI Website and Data Usage Policies and Disclaimers. https://www.ncbi.nlm.nih.gov/home/about/policies/

**Data and code availability.** Cleaned tables, scripts, the packaged Tableau workbook and validation outputs are in the project's GitHub repository.
