# Final validation report

**Project:** Global Genomic Surveillance of Antimicrobial Resistance in *Acinetobacter*
**Author:** Pathan Abu Hurairah Rahman
**Date:** 27 December 2026. This replaces the report of 8 December 2026, which stays in the Git history.

The checks were run on Linux with Python 3.13.18 and the pinned dependencies. They were carried out with an AI assistant (Claude, Anthropic).

**Tableau was not opened.** The workbook was checked by reading the files inside it.

## Passed

| Check | Result |
|---|---|
| Automated validator | `scripts/validate_project.py`: 39 PASS, 0 WARN, 0 FAIL |
| Checksums | All four files listed in `data/checksums.sha256` match |
| Results file | Re-running `expected_results.py` gives an identical `expected_results.md` |
| Report figures | `make_figures.py` runs. Two of the seven new figures were compared by eye with the stored ones. The values match, and only text size and spacing differ. The stored figures were kept |
| Data dictionary | All 32, 8 and 6 column names match the three tables, in the same order |
| Workbook contents | Contains the dashboard, 13 worksheets and three data files identical to the repository copies |
| Workbook privacy | No email addresses or personal file paths found. Tableau adds coded author and computer IDs to the workbook |
| Dashboard documentation | Calculated fields, chart list, dashboard size and click filter match the workbook file |
| Preview | The main visible numbers in `images/dashboard.png` match `expected_results.md` |
| Links | All relative links and image paths point to files that exist |
| Credentials and private paths | None found in text files |
| Free-text data fields | A keyword search found no names, dates of birth or email addresses |
| File sizes | Largest file is 16.0 MiB, below GitHub's 25 MiB browser limit |

## Failed, then fixed

| Problem found | Fix |
|---|---|
| On a Windows clone, two CSV checksums failed (37 PASS, 2 FAIL) because Git changed the line endings | `.gitattributes` now keeps CSV files byte for byte. The same test then gave 39 PASS |
| The report and the previous validation report showed the last digits of the source checksum as `bcbb9deb0` | Corrected to `fcbb9deb0` in the Markdown and PDF reports. The full checksum elsewhere was already right |
| The README and findings listed the countries above 96% positivity without Latvia (98.0%) | Latvia added. The figure was already in `expected_results.md` |
| Three links pointed to a different GitHub account | Corrected |
| The Tableau guide described a right-hand panel that the dashboard does not have | Layout description corrected |
| Resistance to last-line agents was called "uncommon", although polymyxin B was 20.9% | Reworded in the findings and in both copies of the report |

The PDF was edited in those two places only. No dataset, workbook, figure, script or result was changed.

## Not checked

- **Tableau interaction.** Clicking, re-ranking, clearing, tooltips and the phone layout. See the list in the [Tableau guide](../docs/tableau_guide.md#7-interaction-checks-that-need-tableau).
- **The raw NCBI file.** It was not supplied this time, so the rebuild from raw data was not repeated. The 8 December audit recorded that a rebuild matched the stored tables byte for byte.
- **Historical source details.** The original download date was not recorded, and the exact download path for release 1956 is unverified.
- **External links and literature references.** Not re-checked. The 8 December audit recorded the references as correct.
- **Windows and macOS.** The Windows result above comes from simulating Windows Git settings on Linux.
- **An official assessment rubric.** None was supplied.

## Needs confirmation for public release

NCBI states that it places no restrictions of its own on its molecular data. It also says that submitters may claim rights, and that it cannot give permission on their behalf. The derived tables, and the copies inside the Tableau workbook, are shared with attribution and accession numbers and are not covered by the MIT licence. The author is responsible for deciding that this is acceptable.

## Remaining manual steps

1. Work through the seven interaction checks in the Tableau guide.
2. Fix the known presentation issues listed there. These need Tableau.
3. Optional: publish to Tableau Public and add the link to the README.
4. Check that the README displays correctly on GitHub after upload.
