# Data notes

**Source:** NHS England RTT waiting times, monthly "Full CSV data file" zips, Nov 2024 to Oct 2026 (24 months).
Downloaded 2026-12-12 (see `data/raw/manifest.csv`). Where NHS England published a revised file for a month, the newest link was used.

## Cleaning rules (`scripts/02_clean.py`)
- Kept `RTT Part Type = Part_2` (Incomplete Pathways), which is the waiting list.
- Kept NHS providers only: 3-character org codes starting with `R`. Independent-sector providers (e.g. NT30A) are dropped so the England comparison is like-for-like.
- Summed across commissioners; fact grain is month x provider x specialty x band.
- The `C_999 Total` specialty row is excluded from the fact and used only to verify totals.
- Trust names are title-cased from the upper-case source, keeping "NHS" and small words such as "and" and "of" lower case.
- Bands: 0-18, 18-52, 52+ weeks. The weekly columns sum exactly to `Total All` on every row, and the unknown-clock-start column is empty in this extract.

## Checks passed
- Specialty rows sum to each provider's C_999 total in all 3,567 provider-months (0 mismatches).

## Published-totals comparison and benchmark
- Comparison against NHS England's published headline totals: done, see `published_comparison.md`. Shares match within 1 point; raw England counts do not (mostly because this model excludes independent providers, and also because published figures include estimates for 7 non-reporting trusts).
- Nottingham University Hospitals (RX1) has no data for September and October 2026.
- Some trust codes stop part-way through the 24 months, for example North Bristol (RVJ) after June 2026 and Sheffield Teaching Hospitals (RHQ) after June 2025. Some did not submit; others may have merged, which I have not checked trust by trust. This is another reason the England comparison uses shares, not counts.

## Output (`data/clean/`, committed)
`fact_rtt.csv` (168,120 rows), `dim_provider.csv` (154), `dim_specialty.csv` (23), `dim_band.csv` (3).

## Semantic model (`powerbi/NHS_RTT.SemanticModel`)
TMDL text files, built by `scripts/03_build_tmdl.py` and statically checked by `scripts/04_check_model.py`.
- Star schema: `fact_rtt` joined to `dim_date`, `dim_provider`, `dim_specialty`, `dim_band` (one-to-many, single direction).
- Data comes from CSV via the `DataFolder` parameter in `expressions.tmdl`. Set it to your local `data/clean/` path (with trailing slash) before opening, or repoint to a Lakehouse later.
- 19 DAX measures in the hidden `_Measures` table, grouped by display folder.
- `scripts/04_check_model.py` statically checks names and references. The real test was loading the model in Power BI Web and comparing the measures with `expected_values.md`: Sherwood Forest and England match for Nov 2024, Oct 2025 and Oct 2026.
- The report itself was built in Power BI Web (no `.pbix` in the repo). The semantic model is in `powerbi/`, the look is in `powerbi/theme/`, and `screenshots/` shows the finished pages.
