# Project plan and how I built it

Portfolio project 1 of 3. Goal: a Power BI report on NHS waiting times for my local trust, Sherwood Forest Hospitals (RK5), compared with England.

## Plan

| Phase | What I did | Where |
|---|---|---|
| 1. Data | Downloaded 24 monthly RTT "Full CSV" zips (Nov 2024 to Oct 2026) from NHS England, keeping the newest revision of each month. | `scripts/01_download.py`, `data/raw/manifest.csv` |
| 2. Clean | Kept incomplete pathways (the waiting list) and NHS trusts only. Summed across commissioners. Grouped waits into 0-18, 18-52 and 52+ weeks. Checked that specialty rows add up to each trust's total. | `scripts/02_clean.py`, `docs/data_notes.md` |
| 3. Model | Star schema: one fact table and four dimensions (date, provider, specialty, band). Written as TMDL text files so every change is a reviewable diff. | `scripts/03_build_tmdl.py`, `powerbi/NHS_RTT.SemanticModel/` |
| 4. Measures | 19 DAX measures: totals, shares, year-on-year, England benchmark. | `docs/dax_measures.md` |
| 5. Test | Worked out the expected answers in Python, independent of the model, then compared them with the measures in Power BI. | `docs/expected_values.md`, `scripts/04_check_model.py` |
| 6. Report | Three pages (Backlog, Trend, Specialty) with a custom theme and trust and month dropdowns. | `powerbi/theme/`, `docs/screenshots/` |
| 7. Validate | Compared my England figures with NHS England's published October 2026 totals. | `docs/published_comparison.md` |
| 8. Write-up | One page summary of findings and limits. | `docs/one_page_writeup.md` |
| 9. Web page | Interactive version of the report for people without Power BI, built from the same clean data. | `scripts/06_build_site_data.py`, `site/` |

## Decisions and why

- **Python for cleaning, TMDL for the model.** Both are plain text, so the whole project is reviewable in Git.
- **NHS trusts only.** Independent providers are dropped so the England benchmark compares like with like.
- **England shown as shares, not counts.** Seven trusts did not submit in October 2026, so my England counts do not match the published totals. Shares do match within one point.
- **Power BI Web.** I built the report in Power BI Web on a free licence, loading one Excel workbook built by `scripts/05_make_excel.py`. A free licence cannot publish to the web, so screenshots are in `docs/screenshots/`. The Windows route with Power BI Desktop is in `docs/windows_setup.md`.
- **Tested before designing.** I fixed the expected numbers first so the report could be checked against them.

## Results check (re-run from `data/clean/`)

| Scope | Oct 2026 waiting | Over 52 weeks | Share |
|---|---:|---:|---:|
| Sherwood Forest (RK5) | 32,724 | 522 | 1.6% |
| England (NHS providers) | 6,586,628 | 111,375 | 1.7% |

The report shows the same figures on the Backlog page.

## Not done / next

- The `.pbix` or `.pbip` report file is not in the repo because the report lives in Power BI Web. Rebuild steps are in `docs/windows_setup.md`.
- Projects 2 (EPC home heating) and 3 (M1 freight) come later, in their own repos.
- A personal website linking the three projects comes after that.
