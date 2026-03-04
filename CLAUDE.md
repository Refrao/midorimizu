# CLAUDE.md — midorimizu

This file provides guidance for AI assistants working with this repository.

## Project Overview

**midorimizu** is a data analysis project for KPI 52 (Bloqueios — financial locks/blocks). It analyses blocking records exported from SAP/Synergia, separating them by type and counting blocking reasons. The project contains two functionally equivalent implementations: one in R and one in Python.

The analysis is written in Brazilian Portuguese (variable names, comments, and domain terminology follow PT-BR conventions).

## Repository Structure

```
midorimizu/
├── kpi_52.R      # Original R implementation using tidyverse
├── kpi_52.py     # Python port using pandas
└── CLAUDE.md     # This file
```

No build system, test suite, CI/CD pipeline, or package manager manifests exist. Both scripts are standalone analytical tools meant to be run interactively or from the command line.

## Running the Scripts

### R

```bash
# Install dependencies (once)
Rscript -e "install.packages(c('readr', 'tidyverse'))"

# Run analysis
Rscript kpi_52.R
```

Or open `kpi_52.R` in RStudio and run interactively.

### Python

```bash
# Install dependency (once)
pip install pandas

# Run analysis
python kpi_52.py
```

## Data Prerequisites

Both scripts expect the following before running:

1. **Six CSV files** in `~/Downloads/kpi/` (Python) or `C:/Users/<username>/Downloads/kpi/` (R — path is hardcoded to the original author's Windows machine):
   - `KPI_52_BLOQUEIOS_1.csv` through `KPI_52_BLOQUEIOS_6.csv`
   - Format: semicolon-delimited (`;`), UTF-8
   - Required columns: `COD_PROCESSO`, `VKONT`, `BUKRS`, `XBLNR`, `LOCKR`

2. **`crclientes` DataFrame** — a client reference table that must already be loaded in the session before the script runs. It must contain a `numero_cliente` column that maps to `VKONT`.

> **Note:** The R script has a Windows-specific hardcoded path (`C:/Users/BR0083166156/Downloads/kpi/`). The Python script uses `~/Downloads/kpi/` (cross-platform). When adapting for a new environment, update the path in `kpi_52.R` accordingly.

## Data Model

| Column        | Type    | Description                                      |
|---------------|---------|--------------------------------------------------|
| `COD_PROCESSO`| Integer | Process code                                     |
| `VKONT`       | Integer | Client contract account number                   |
| `BUKRS`       | String  | Company code — filtered to `"2005"`              |
| `XBLNR`       | String  | Invoice reference number; `NA`/null means no invoice |
| `LOCKR`       | String  | Lock/blocking reason code                        |

## Analysis Logic

Both scripts perform the same steps:

1. **Load** all six CSV files and concatenate them into a single DataFrame (`kpi`).
2. **Filter** rows where `BUKRS == "2005"`, then cast `BUKRS` to integer.
3. **Split** into two subsets:
   - `kpi_cc` — rows where `XBLNR` is `NA`/null (contract accounts without invoices)
   - `kpi_fat` — rows where `XBLNR` is not null (invoice-linked records)
4. **Anti-join** `kpi_cc` against `crclientes` on `VKONT` / `numero_cliente` to find accounts missing from the client master (`result_cc`).
5. **Aggregate** blocking reasons (`LOCKR`) with counts (`qtd`) for both subsets:
   - `tipo_cc` — breakdown by blocking reason for missing contract accounts
   - `tipo_fat` — breakdown by blocking reason for invoice records

## Code Conventions

- **Language for comments and variables:** Brazilian Portuguese (e.g., `arquivos`, `caminho`, `clientes`, `qtd`).
- **R style:** tidyverse pipe (`%>%`), `read_delim` with explicit column types, `anti_join` for set differences.
- **Python style:** pandas method chaining, `groupby().size().reset_index()`, boolean masks for filtering, `.copy()` to avoid `SettingWithCopyWarning`.
- **Symmetry:** When modifying one script, apply the equivalent change to the other to keep them in sync.
- **No tests:** There are no automated tests. Validate outputs manually against known data.

## Known Issues / Quirks

- The R script has a stray `ungroup() %>% droplevels(.)` on line 48 that is not assigned to any variable (missing the `tipo_cc <-` assignment on the previous lines). It is effectively a no-op. The Python port does not replicate this bug.
- The Python script renames `crclientes["numero_cliente"]` to `"BUKRS"` (line 38) but then filters on `crclientes["numero_cliente"]` (line 42) — this is a bug inherited from the R original where the rename target and join key differ. Take care when modifying the join logic.
- The R path is Windows-only; the Python path is cross-platform.

## Development Workflow

1. Edit scripts directly — no compilation or build step required.
2. Test by running the script end-to-end with real or sample data in `~/Downloads/kpi/`.
3. Commit changes with descriptive messages in English.
4. Keep R and Python implementations functionally equivalent.
5. Push to the appropriate feature branch (`claude/...` naming convention is used for AI-generated branches).

## Branch Conventions

- `master` / `main` — stable baseline
- `claude/<description>-<id>` — AI-generated feature/change branches
