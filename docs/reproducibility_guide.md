# Reproducibility guide

## Environment tested

| Component | Version |
|---|---|
| Python | 3.13.17 (Windows); 3.13.18 (original Linux audit) |
| pandas | 3.0.5 |
| NumPy | 2.5.3 |
| SciPy | 1.18.1 |
| tabulate | 0.10.0 |
| Matplotlib | 3.11.2 |
| Tableau | 2026.2 (workbook format 18.1) |

Python 3.13 is recommended to reproduce the validated environment. Python 3.11 is incompatible with the pinned NumPy dependency.

Use the exact versions specified in `requirements.txt` to maintain reproducibility.

## Option A: Check the stored results

Download or clone the repository:

```bash
git clone https://github.com/abuhurairahkhan1997-wq/Acinetobacter-AMR-Surveillance.git
cd Acinetobacter-AMR-Surveillance
```

If you have already downloaded the project, open a terminal in the repository root instead.

### Windows PowerShell

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/validate_project.py
```

### Linux or macOS

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/validate_project.py
```

Expected result for the distributed package:

```text
Summary: 39 PASS, 0 WARN, 0 FAIL
```

The stored datasets, scientific results, regression statistics, workbook structure and publication file presence are checked automatically.

This was the result on Windows with Python 3.13.17 (8 December 2026) and on Linux with Python 3.13.18 (27 December 2026).

Automated validation does not replace live Tableau interaction testing, scientific peer review or confirmation of third-party data redistribution rights.

## Option B: Rebuild from the original NCBI file

1. Obtain `PDG000000010.1956.metadata.tsv` using the instructions in `data/README.md`.
2. Confirm that its SHA-256 checksum matches the recorded source checksum.
3. Using the configured Python environment, run:

```bash
python scripts/clean_acinetobacter.py path/to/PDG000000010.1956.metadata.tsv data/clean
python scripts/expected_results.py data/clean reports/expected_results.md
python scripts/make_figures.py data/clean reports/figures
python scripts/validate_project.py --raw path/to/PDG000000010.1956.metadata.tsv
```

On Windows, replace `python` with `.\.venv\Scripts\python.exe` if the virtual environment is not activated.

The cleaning script generates `qc_report.txt` inside `data/clean/`. The report can be moved to `reports/` when updating the stored quality-control documentation.

The original Linux audit reproduced the cleaned CSV files byte for byte. File hashes can differ if operating-system line endings or file serialization change; scientific values should remain consistent.

A newer NCBI release represents a different analysis and will not necessarily reproduce these results.

## Opening the Tableau workbook

1. Install a compatible version of Tableau Desktop or Tableau Public Desktop Edition.
2. Open `tableau/Acinetobacter_AMR_Surveillance.twbx`.
3. Select the Acinetobacter AMR Surveillance Dashboard tab.
4. Explore the country filters and analytical visualisations.
5. Clear selections to restore the global overview.

All three required data tables are packaged inside the workbook.

Online publication to Tableau Public is currently deferred. The interactive workbook and static dashboard preview are available within the repository.

## Rebuilding the Tableau workbook

The packaged workbook does not require rebuilding for normal use.

If the underlying data are intentionally changed:

1. Extract `data/clean/acinetobacter_amr_genes_long.zip`.
2. Update the three data connections in Tableau.
3. Verify the calculations, relationships and dashboard interactions.
4. Save the workbook as a Tableau Packaged Workbook (`.twbx`).
5. Recalculate the checksums for any intentionally modified files.
6. Update the expected results and documentation where applicable.

## Common problems

| Problem | Solution |
|---|---|
| NumPy installation fails | Use Python 3.13 and the pinned dependencies. |
| ModuleNotFoundError | Install the dependencies from `requirements.txt` in the project environment. |
| CSV checksum failure | Check whether the file was modified or re-saved, for example in Excel. Restore the original repository copy if necessary. |
| Two CSV checksums fail straight after cloning on Windows | Git changed the line endings. The `.gitattributes` file now prevents this. If you cloned an older version, clone the repository again. |
| Workbook checksum failure | Verify whether Tableau has re-saved the workbook. Inspect changes before updating its checksum. |
| Raw TSV checksum failure | Confirm that the correct NCBI release was obtained. |
| Workbook will not open | Use a compatible Tableau version. The static preview is available in `images/dashboard.png`. |
| Dashboard filters are active | Clear country selections to restore the global overview. |

## Repository hygiene

Do not upload the following to GitHub:

- `.venv/`
- `__pycache__/`
- Temporary or backup files
- The original raw NCBI TSV
- Unnecessary duplicate workbooks
- The uncompressed AMR gene CSV

The `.gitignore` file documents these exclusions. For browser-based GitHub uploads, exclude these files and folders manually.

## Scientific reproducibility

This project is an exploratory analysis of publicly submitted Acinetobacter surveillance isolates.

The findings should not be interpreted as population-level resistance prevalence, clinical diagnostic performance or evidence of causation.

For additional details, see:

- [Methodology](methodology.md)
- [Data dictionary](data_dictionary.md)
- [Tableau guide](tableau_guide.md)
- [Data provenance](../data/README.md)
- [Expected results](../reports/expected_results.md)
