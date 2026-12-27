# Data

## Raw source (not stored in this repository)

| Item | Detail |
|---|---|
| Provider | NCBI Pathogen Detection, National Center for Biotechnology Information, U.S. National Library of Medicine |
| Organism group | *Acinetobacter* |
| Dataset | `PDG000000010`, release `PDG000000010.1956` |
| File | `PDG000000010.1956.metadata.tsv` |
| Size | 61,254,656 bytes |
| Shape | 63,340 rows × 67 columns (tab-separated) |
| SHA-256 | `81dd42a0ed9cc91b978767198c00c03fd425e453718d9a28ba74d43fcbb9deb0` |
| Date accessed | Original download date not recorded |

### How to obtain it

1. Go to the NCBI Pathogen Detection FTP area for *Acinetobacter*: `https://ftp.ncbi.nlm.nih.gov/pathogen/Results/Acinetobacter/`
2. Open the folder for release `PDG000000010.1956`, then `Metadata/`, and download `PDG000000010.1956.metadata.tsv`.
3. Check the file: `python scripts/validate_project.py --raw path/to/PDG000000010.1956.metadata.tsv`. The SHA-256 must match the value above.

NCBI keeps only a limited history of Pathogen Detection releases, so release 1956 may have been replaced by a newer one. A newer release will **not** reproduce the numbers in this project. If 1956 is no longer available, contact `pd-help@ncbi.nlm.nih.gov` or use the newest release and treat it as a new analysis.

## Cleaned tables (stored in `clean/`)

| File | Rows | Description |
|---|---:|---|
| `acinetobacter_isolates_clean.csv` | 63,329 | One row per isolate (BioSample), 32 columns |
| `acinetobacter_amr_genes_long.zip` | 808,313 | One row per isolate × AMR determinant. Zipped because the CSV (52.8 MB) is above GitHub's 25 MiB browser-upload limit. Unzip before use in Tableau; the Python scripts read the zip directly. |
| `acinetobacter_ast_long.csv` | 18,704 | One row per isolate × antibiotic (1,230 isolates, 50 antibiotics) |

Column definitions are in [`../docs/data_dictionary.md`](../docs/data_dictionary.md). File checksums are in [`checksums.sha256`](checksums.sha256).

All three tables share the key `target_acc` (NCBI Pathogen Detection isolate accession, e.g. `PDT000123456.1`).

## Terms of use and attribution

- NCBI states that it places no restrictions of its own on the use or distribution of the molecular data in its databases. It also notes that submitters, or the country of origin, may claim patent, copyright or other rights, and that NCBI cannot grant unrestricted permission on their behalf. Source: [NCBI Website and Data Usage Policies](https://www.ncbi.nlm.nih.gov/home/about/policies/).
- NCBI's guidance on citing Pathogen Detection asks users to record the access date, keep the archive and Pathogen Detection identifiers (BioSample, assembly, PDG/PDT), acknowledge the original submitters and cite the relevant method papers (e.g. AMRFinderPlus).
- The cleaned tables keep `target_acc`, `biosample_acc`, `asm_acc` and `bioproject_acc` so that every row can be traced back to its submitter.
- The cleaned tables are derived from NCBI data and are shared here for reproducibility. They are **not** relicensed under the repository's code licence.
- The tables hold only isolate-level fields that submitters made public through NCBI, such as country, collection date, host and isolation source. A keyword search of the free-text fields (27 December 2026) found no names, dates of birth or email addresses. It was not a full manual review. If you spot anything identifying, please open an issue so it can be removed.
