# Findings

*Acinetobacter* genomic surveillance, NCBI Pathogen Detection release `PDG000000010.1956`, 63,329 isolates. Every number below is reproduced by `scripts/expected_results.py` (see `expected_results.md`).

## Key findings

1. **The data come mostly from *A. baumannii* and from two countries.** *A. baumannii* makes up 97.0% of isolates. The USA (24,966; 39.4%) and China (12,090; 19.1%) together supply 58.5%, so global summaries lean towards these two surveillance systems.

2. **Most isolates with a definite call carry an acquired carbapenemase gene: 81.8%** (51,785 of 63,325; 3 uncertain and 1 not-analysed isolate are excluded from the denominator).

3. **OXA-23-like dominates.** It is the only carbapenemase family in 37,377 isolates (59.0% of all isolates) and is present in 40,882 isolates once co-carriage is counted. Next come OXA-24/40-like (sole family in 8,288; present in 8,751) and NDM (sole family in 752, but present in 4,073, mostly alongside OXA-23-like). 3,912 isolates (6.2%) carry more than one family.

4. **The positive share rises over time**, from 30.7% of isolates collected in 2005 to 91.1% in 2025 (Spearman ρ = 0.94 across 2005–2026). This is a description of submitted isolates only and may partly reflect changes in what laboratories chose to sequence.

5. **Countries differ widely.** Among the 46 countries with at least 100 isolates, positivity ranges from 14.9% (Japan), 36.3% (France) and 41.8% (Spain) to above 96% (Vietnam, Greece, Nepal, Latvia, Serbia).

6. **Common determinants include intrinsic genes.** The most frequent core determinants are ant(3'')-IIa (97.2%), the quinolone-resistance mutations gyrA_S81L (87.9%) and parC_S84L (80.0%), and blaOXA-23 (64.2%). blaOXA-66, an intrinsic OXA-51-like allele, is also in the top 10, so frequency alone does not mean acquired resistance.

7. ***A. baumannii* carries many more core AMR genes** (median 14, IQR 10–16) than the other species (median 2–3).

8. **Gene burden is moderately associated with phenotype** (dashboard scatter plot). In the 1,230 isolates with laboratory AST, each additional core AMR gene is associated with about 3.6 percentage points more resistant antibiotics (as a share of R + I + S results): Pearson r = 0.563, R² = 0.317, p < 0.0001. About two-thirds of the variation is not explained by gene count.

9. **For carbapenems, genotype and phenotype agree in most tested isolates, but not all.** 75.1% of carbapenemase-positive isolates were imipenem-resistant, compared with 6.0% of negative isolates. For meropenem the figures were 67.5% and 14.8%.

10. **Reported resistance was lower for three last-line agents:** tigecycline 1.5%, colistin 8.1% and polymyxin B 20.9%. Each was tested in only 335 to 388 isolates, so these figures describe that small subset and are not treatment guidance.

11. **Environmental isolates differ.** They are less often carbapenemase-positive (49.8%) than clinical source groups (76.2–91.0%).

## What these findings do and do not show

- **They show** the resistance-gene content of genomes that laboratories chose to sequence and share, and how it varies by year, country, species and source.
- **They do not show** how common carbapenem resistance is among patients, or in any country, and they do not show that genes *cause* the observed phenotypes.

## Limitations

- **Selection bias.** Resistant and outbreak isolates are more likely to be sequenced.
- **Geographic imbalance.** Two countries contribute 58.5% of isolates. Country percentages based on small numbers are unstable, which is why the map uses a threshold of at least 100 isolates.
- **Missing metadata.** Country is unknown for 8.2% of isolates. Collection year is unusable for 10.9% (10.3% missing; 0.6% are multi-year ranges excluded by rule). Host is unknown for 15.3% and isolation source for 24.9%.
- **Phenotype coverage.** Only 1.94% of isolates have AST results, 59% of them from the USA. Antibiotic panels and breakpoints differ between laboratories.
- **Non-independence.** Isolates from the same outbreak, lineage or BioProject are correlated, so p-values are optimistic.
- **Model choice.** The outcome is a bounded proportion, so a simple linear model is descriptive only.
- **Gene calls.** Presence does not prove expression (for example, IS*Aba1* promoters were not assessed). Partial hits are reported separately, and the carbapenemase list is deliberately conservative (GES and OXA-51-like are excluded).
- **Keyword grouping.** Isolation-source and host groups come from free-text rules and may misclassify some records.
- **2026** is a partial year.
- **No external validation** against clinical or population surveillance (e.g. WHO GLASS) has been done.

## Change from the earlier draft

An earlier draft related gene count to the **number** of resistant antibiotics (r = 0.44, R² = 0.194). The final dashboard uses the **percentage** of resistant results among R + I + S, because absolute counts depend on how many antibiotics each laboratory tested. Both are reported in `expected_results.md` (sections 11 and 12), but only the percentage analysis is a headline result.
