# Tableau workbook

`Acinetobacter_AMR_Surveillance.twbx` is a **packaged** workbook. It contains the dashboard and its three data files, so it opens on any computer without changing file paths.

| Item | Detail |
|---|---|
| Built with | Tableau 2026.2 (workbook format 18.1) |
| File size | 6.2 MB |
| Packaged data | `acinetobacter_isolates_clean.csv`, `acinetobacter_amr_genes_long.csv`, `acinetobacter_ast_long.csv` (identical to the repository versions; see `data/checksums.sha256`) |
| Dashboard | *Acinetobacter AMR Surveillance Dashboard*, fixed size 1400 × 2300 px |
| Worksheets | 13 (5 KPI cards + 8 charts) |

## How to open

1. Install **Tableau Desktop** or the free **Tableau Public** desktop app.
2. Open `Acinetobacter_AMR_Surveillance.twbx`.
3. Go to the dashboard tab *Acinetobacter AMR Surveillance Dashboard*.

Older Tableau versions may not open a 2026.2 workbook. Please use a compatible version of Tableau Desktop or Tableau Public Desktop Edition. A static dashboard preview is available in the main repository README.

## How it was built

See [`../docs/tableau_guide.md`](../docs/tableau_guide.md) for the data model, calculated fields, each chart's settings and the expected value to check each one against.
