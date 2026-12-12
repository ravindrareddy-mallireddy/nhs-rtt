# Data notes

**Source:** NHS England RTT waiting times, monthly "Full CSV data file" zips, Nov 2024 to Oct 2026 (24 months).
Downloaded 2026-12-12 (see `data/raw/manifest.csv`). Where NHS England published a revised file for a month, the newest link was used.

## Cleaning rules (`scripts/02_clean.py`)
- Kept `RTT Part Type = Part_2` (Incomplete Pathways), which is the waiting list.
- Kept NHS providers only: 3-character org codes starting with `R`. Independent-sector providers (e.g. NT30A) are dropped so the England comparison is like-for-like.
- Summed across commissioners; fact grain is month x provider x specialty x band.
- The `C_999 Total` specialty row is excluded from the fact and used only to verify totals.
- Bands: 0-18, 18-52, 52+ weeks. The weekly columns sum exactly to `Total All` on every row, and the unknown-clock-start column is empty in this extract.

## Checks passed
- Specialty rows sum to each provider's C_999 total in all 3,567 provider-months (0 mismatches).

## Not yet done
- Comparison against NHS England's published headline totals (do this before the write-up).
- NUH (RX1) is absent from Sep-Oct 2026, so the benchmark is England (NHS providers), not NUH.

## Output (`data/clean/`, not committed)
`fact_rtt.csv` (168,120 rows), `dim_provider.csv` (154), `dim_specialty.csv` (23), `dim_band.csv` (3).
