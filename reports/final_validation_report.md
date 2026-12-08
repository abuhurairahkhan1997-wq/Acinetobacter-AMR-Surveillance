# Final validation report

**Project:** Global Genomic Surveillance of Antimicrobial Resistance in *Acinetobacter*
**Author:** Pathan Abu Hurairah Rahman
**Audit date:** 8 December 2026
**Inputs audited:** `PDG000000010.1956.metadata.tsv` (raw data), `Acinetobacter_AMR_Surveillance.twbx` (final workbook), the Python scripts and the earlier package.

## Original audit methods (as recorded in the initial report)

| Method | Used for |
|---|---|
| Running Python (fresh virtual environment, pinned versions) | Pipeline, recalculation of all numbers, checksums, regression, validation script |
| Inspecting the workbook XML inside the `.twbx` | Calculated fields, filters, action, context filter, dashboard size, packaged data, file paths |
| Rendering to images (LibreOffice) | Presentation and PDF report layout |
| Web checks of official sources | NCBI terms, GitHub file limits, literature references |
| **Not available here** | Tableau Desktop. The dashboard was **not opened, rendered or clicked**. |

Status key: **PASS** verified · **WARNING** works but needs your action or judgement · **FAIL** must be fixed · **NOT TESTED** could not be tested here · **NOT APPLICABLE**

## Results

| Area | Status | Evidence / action |
|---|---|---|
| Dataset authenticity | PASS | Raw file SHA-256 `81dd42a0…bcbb9deb0` and size 61,254,656 bytes match your records; 63,340 × 67. |
| Provenance details | WARNING | The exact FTP path for release 1956 and your download date could not be verified (NCBI blocks automated FTP listing). Both README files now honestly record that the original download date was not recorded. The exact historical download path remains unverified. |
| Numerical consistency | PASS | All headline values reproduced: 63,329; 121; 14; 1,230 (1.94%); 81.8% (51,785/63,325); 97.0%; USA 24,966; China 12,090; 58.5%; OXA-23-like 37,377. The KPI values cached in the workbook (63,329; 121) match. |
| Final regression | PASS | n = 1,230; r = 0.5630; R² = 0.317014; slope = 0.0358204 (3.58 points per gene); p = 8.6 × 10⁻¹⁰⁴. The workbook formula uses the R + I + S denominator. |
| Earlier regression kept apart | PASS | The count-based analysis (r = 0.44, R² = 0.194) is labelled "earlier, not on the dashboard" in `expected_results.md` and `findings.md`. |
| Reproducibility | PASS | Rebuilding in a fresh virtual environment reproduces all three CSVs byte for byte; `expected_results.md` is identical on re-run. |
| Python pipeline execution | PASS | `clean_acinetobacter.py` about 6 s; `expected_results.py` about 2 s; `make_figures.py` and `validate_project.py` run without error. |
| Table relationships and identifiers | PASS | `target_acc` and `biosample_acc` are unique; every gene and AST row links to an isolate; one AST row per isolate–antibiotic. |
| Scientific interpretation | PASS | 81.8% is described as the share of submitted isolates with a definite call, not prevalence. Limitations, causation and clustering caveats appear in the README, report, slides and dashboard. |
| Tableau calculated fields | PASS (XML) | Seven fields checked, including COUNTD-based totals, the definite-call positivity and the R/(R+I+S) resistance share. |
| Workbook portability | PASS (XML) | Packaged `.twbx` (6.2 MiB) contains all three CSVs, identical to the repository versions; relative paths only; no personal file paths found. Built in Tableau 2026.2, so older Tableau versions may not open it. |
| Dashboard interaction | NOT TESTED | Configuration checked in the XML: one filter action (source: map and Top 10 Countries; targets: all other sheets); country action added to context on Top 10 AMR Genes. Please click-test in Tableau, e.g. Japan should give 14.9%. |
| Data redistribution | WARNING | NCBI places no restrictions of its own on its molecular data, but submitters may claim rights. Derived tables are shared with attribution and identifiers, and are not relicensed. Public redistribution suitability and absence of confidential or identifying information must be confirmed before making the repository public. |
| Repository structure | PASS | README, CITATION, requirements, scripts, data, tableau, docs, reports and dashboard preview are present. Exclude the local virtual environment and generated caches from the release. |
| File-size compatibility | PASS | Largest file 16.0 MiB (isolates CSV), under GitHub's 25 MiB browser limit. The 52.8 MB gene table is stored as a 3.0 MiB zip. |
| README quality | PASS | Main, Tableau and data README files updated; no outstanding publication placeholders in the checked README files. Tableau Public is deferred. The dashboard preview is present at `images/dashboard.png`, assembled from authentic Tableau captures rather than a native full-dashboard export. |
| Documentation consistency | PASS | Name used consistently ("Pathan Abu Hurairah Rahman"); no obsolete figures (old R², "ADD LINK", "1,231 AST isolates") remain. |
| Citation accuracy | PASS | References checked against WHO, PubMed Central and publisher records. `CITATION.cff` passes schema validation (cffconvert); no DOI invented. Check that the name split (family name "Pathan") is how you want to be cited. |
| LinkedIn accuracy | PASS | Claims match the verified results and say clearly that the study is unpublished and non-clinical. GitHub and Tableau links are placeholders until confirmed. |
| Presentation quality | PASS | 15 slides, 16:9, native editable charts, speaker notes on every slide; passes the OOXML validator; rendered and visually checked. Slide 8 shows a layout schematic drawn from the workbook, not a screenshot (you can swap one in). |
| Scientific report | PASS | Markdown + 9-page PDF; figures drawn from the cleaned data; 6 verified references. |
| Licence | PASS | MIT licence added for code and documentation (approved 8 December 2026). NCBI-derived data are excluded from it. |
| Official assessment rubric | NOT APPLICABLE | No rubric was supplied, so none was assessed. |

## Final validation update (8 December 2026)

- The original audit reported 39 PASS, 2 WARN and 0 FAIL with the raw source included; the two publication warnings have since been addressed.
- The author's Windows PowerShell screenshot confirms 39 PASS, 0 WARN and 0 FAIL using Python 3.13.17 and the pinned dependencies, without the optional raw-source argument.
- The subsequent ZIP review identified a stale workbook checksum. The actual SHA-256 of the packaged workbook in that ZIP is `45e5e1f98f1b656afb9a087c5bdbd489f097796a1831199055b8a5f5c6d9c0c3`.
- After correcting this checksum in a temporary extracted copy of the ZIP, the validation script was independently rerun: **39 PASS, 0 WARN, 0 FAIL** (without the raw-source argument). No data or workbook changes were made for that rerun.
- The main README now specifies Python 3.13; the reproducibility guide should match it. The static preview is available, and online Tableau Public publication is deferred.

These checks establish the tested file and numerical consistency, not public redistribution permission, live Tableau interaction on the final package, or compliance with an assessment rubric. Re-run the validator locally after saving all edits.

## Changes made in this audit

- Repository renamed and reorganised as `Acinetobacter-AMR-Surveillance` with the final `.twbx` in `tableau/`.
- `expected_results.py` rewritten to reproduce the final dashboard regression and to report status counts, any-carriage counts, metadata completeness (missing vs excluded) and the earlier analysis, clearly labelled.
- New `validate_project.py`: 41 automated checks covering hashes, tables, headline numbers, regression and workbook.
- New `make_figures.py`, so the report and slide figures are reproducible.
- Corrected a provenance statement: NCBI assembles reads where needed; it does not sequence.
- Pinned dependency versions as tested; added `.gitignore`, `CITATION.cff` and checksums.
- New documentation: data README, data dictionary, methodology, Tableau guide, reproducibility guide, updated findings.
- The author name is now consistent everywhere.
- MIT licence added (code and documentation only).

## Remaining release checks

1. Save the updated checksum and documentation, then rerun the local validator and confirm 39 PASS, 0 WARN, 0 FAIL.
2. Exclude `.venv/`, `__pycache__/`, temporary files and duplicate workbooks from the GitHub upload.
3. Confirm that the final packaged workbook opens and that country selection, re-ranking and clearing work in Tableau. Live interaction was not independently tested by the file audit.
4. Confirm public redistribution suitability of the NCBI-derived data, including the embedded workbook data. Retain source attribution and the separate data terms. If uncertain, keep the repository private pending review.
5. Confirm the preferred citation name format and test repository links and rendering after upload.

The original download date and exact historical download URL remain unverified. Tableau Public publication is optional and deferred; the packaged workbook and static preview are provided instead. No official assessment rubric was supplied.

## Readiness verdict

The analytical package passes all 39 automated checks in the corrected temporary copy. No further scientific or dashboard redesign is indicated by those checks. Final GitHub release is conditional on the local rerun, packaging hygiene and the manual checks above. This is an independent exploratory portfolio project, not a peer-reviewed or clinically validated study.
