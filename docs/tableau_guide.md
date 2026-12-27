# Tableau guide: how the dashboard is built

This describes the workbook as it stands in `tableau/Acinetobacter_AMR_Surveillance.twbx`. It comes from an inspection of the workbook XML (December 2026). The **Check** values come from `scripts/expected_results.py`; use them after any edit to confirm nothing has changed.

## 1. Data model

| Table | Role | Relationship |
|---|---|---|
| `acinetobacter_isolates_clean.csv` | Base table (one row per isolate) | — |
| `acinetobacter_amr_genes_long.csv` | Many rows per isolate | `target_acc` = `target_acc` |
| `acinetobacter_ast_long.csv` | Many rows per isolate | `target_acc` = `target_acc` |

Relationships (not joins) are used, so Tableau only queries the tables a sheet needs. Counts use `COUNTD` on the isolate key so that one isolate with 14 genes is still counted once.

## 2. Calculated fields

| Name | Formula | Check |
|---|---|---|
| Total Isolates | `COUNTD([target_acc])` | 63,329 |
| Total Countries | `COUNTD(IF [country] != "Unknown" THEN [country] END)` | 121 |
| Total AST Isolates | `COUNTD(IF [has_ast] = "Yes" THEN [target_acc] END)` | 1,230 |
| Median AMR Gene Count | `MEDIAN([number_core_amr_genes])` | 14 |
| Carbapenemase Positive Percentage | `COUNTD(IF [carbapenemase_positive] = "Yes" THEN [target_acc] END) / COUNTD(IF [carbapenemase_positive] IN ("Yes","No") THEN [target_acc] END)` | 81.8% |
| Isolates Carrying Gene | `COUNTD([target_acc (acinetobacter_amr_genes_long.csv)])` | blaOXA-23 = 40,639 |
| Antibiotic Resistance Percentage | `IF (R + I + S) > 0 THEN R / (R + I + S) END`, using `number_drugs_resistant`, `_intermediate` and `_susceptible` | see scatter |

## 3. Worksheets

| Sheet | Build | Filters | Check |
|---|---|---|---|
| KPI – Total Isolates | Total Isolates on Text | country action | 63,329 |
| KPI – Isolates with AST Results | Total AST Isolates on Text | country action | 1,230 |
| KPI – Median AMR Gene Count | Median on Text | country action | 14 |
| KPI – Carbapenemase Positive | Positivity on Text | country action | 81.8% (Japan 14.9%) |
| KPI – Total Countries | Total Countries on Text | country action | 121 |
| Isolates by Collection Year | Year (continuous) × Total Isolates, line | year 2000–2026 | 2024 = 6,780; 2025 = 6,702 |
| Carbapenemase Positive by Year | Year × Positivity, line | year 2005–2026 | 2005 = 30.7%; 2025 = 91.1% |
| Top 10 Countries by Isolate Count | Country × Total Isolates, bar, sorted | Top 10 by isolates; Unknown excluded | USA 24,966; China 12,090 |
| Top 10 AMR Genes | Gene × Isolates Carrying Gene, bar | Top 10; country action **added to context**, so the top 10 is recalculated for the selected country | ant(3'')-IIa 61,552 |
| Global Carbapenemase Distribution | Symbol map, colour = positivity, size = isolates | Total Isolates ≥ 100; unresolved locations hidden | up to 46 countries; Greece 96.7% |
| Carbapenemase Profile Donut Chart | Dual-axis pie + white circle (`MIN(1)` twice), percent of total | country action | OXA-23-like 59.020%; smallest 0.002% |
| AMR Gene Count vs Antibiotic Resistance | Core genes × resistance %, one mark per isolate, linear trend line | has_ast = Yes | n = 1,230; R² = 0.317 |
| AMR Gene Count by Species Group | Species group × core genes, box plot, one mark per isolate | non-null gene count | *A. baumannii* median 14; others 2–3 |

## 4. Dashboard

- **Size:** fixed, 1400 × 2300 px. The workbook also has a phone layout with vertical scroll.
- **Layout, top to bottom:** title and a one-line instruction; a row of five KPI cards; the two year charts; the two Top 10 charts; the map and donut; the scatter and box plot; and a footer with the data source, limitations and release (`PDG000000010.1956`).
- **Legends:** the map's colour and size legends sit under the map. The donut's legend sits to its right.
- **Action:** *Filter 1*. Selecting a mark on **Global Carbapenemase Distribution** or **Top 10 Countries by Isolate Count** filters every other sheet by country. Clearing the selection shows all data again.
- **No quick-filter controls** are on the dashboard. Interaction is by click only.

## 5. Things to check after editing

1. Clear all selections and confirm the five KPI values in section 3.
2. Click Japan on the map: positivity should read 14.9%.
3. Hover the scatter trend line: R² ≈ 0.317.
4. Run `python scripts/validate_project.py`. If you re-export the workbook, update `data/checksums.sha256`.

## 6. How to read the dashboard

- Every number describes isolates that laboratories submitted to NCBI. None is a prevalence estimate for a country or for patients.
- A country with a high positivity may simply sequence more resistant or outbreak isolates.
- The scatter plot shows an association. It does not show that extra genes cause resistance.
- When a country is selected, some charts can rest on very few isolates. Read the *Isolates with AST Results* card before you read the scatter plot.
- The dashboard is not a clinical tool.

## 7. Interaction checks that need Tableau

These have **not** been tested. The filter settings were only read from the workbook file. Tick each one after trying it in Tableau Desktop or Tableau Public.

- [ ] The workbook opens without a missing-data message.
- [ ] Clicking Japan on the map changes the positivity card to 14.9%.
- [ ] Clicking USA on the bar chart changes Total Isolates to 24,966.
- [ ] Top 10 AMR Genes re-ranks for the selected country.
- [ ] Clicking the same mark again restores 63,329 isolates.
- [ ] Hovering over the trend line shows R² of about 0.317.
- [ ] All five KPI numbers are fully visible and not cut off.

## 8. Known presentation issues

These are visible in `images/dashboard.png`. They affect appearance only; the numbers are correct. The workbook has been left unchanged.

| Issue | Fix in Tableau |
|---|---|
| Median card shows 14.00 | On the median sheet, right-click the measure on the Marks card → **Format** → **Pane** → Numbers → **Number (Custom)** → 0 decimal places |
| Three KPI numbers are cut off at the bottom in the preview | Make the KPI row slightly taller, or reduce the number font size |
| Scatter plot axis title is cut off | Double-click the vertical axis and change the title to *Resistant antibiotics (%)* |
| Donut labels are crowded and *Multiple families* has no label | Show one decimal place. Group the very small families as *Other* using a **new** group field, so the original field stays unchanged |
| Species names wrap or are cut off in the box plot | Right-click each name → **Edit Alias**, for example *A. baumannii* |

After any change, save the workbook, export a new preview, update the workbook line in `data/checksums.sha256` and run the validator again.
