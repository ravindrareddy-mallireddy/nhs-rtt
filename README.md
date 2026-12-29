# NHS waiting times (RTT): Sherwood Forest Hospitals vs England

A Power BI report on the hospital waiting list at my local trust, Sherwood Forest Hospitals NHS Foundation Trust (RK5), compared with England.

**Live interactive version:** https://nhs-waiting-times-sherwood.vercel.app (pick any of 141 trusts and compare it with England).

**Tableau Public version:** https://public.tableau.com/views/NHSwaitingtimesSherwoodForestagainstEngland/NHSwaitingtimes

## Tableau dashboard
One page built from `data/clean/`: October 2026 headlines, the 24-month share over 52 weeks against England, long waits by specialty and the list by time waited. It opens on Sherwood Forest, has a phone layout, and offers the 141 trusts with October 2026 data.

## Power BI report

![Backlog page of the Power BI report](docs/screenshots/01_backlog.jpg)

## Question
How big is the waiting list at Sherwood Forest, how long are the waits, and how does that compare with England?

**Answer (October 2026):** the list is down 9.7% on a year, but waits over 52 weeks are up from 315 to 522.

## Data
NHS England Referral to Treatment (RTT) waiting times, monthly "Full CSV data file" extracts, November 2024 to October 2026 (24 months). I use incomplete pathways, which is the waiting list. A pathway is one wait for treatment, so a person waiting for two treatments is counted twice. Source: [NHS England RTT statistics](https://www.england.nhs.uk/statistics/statistical-work-areas/rtt-waiting-times/).

## Method
1. **Clean (Python):** keep NHS trusts only, sum across commissioners, group the weekly columns into 0-18, 18-52 and 52+ week bands, and check that specialty rows add up to each trust's total (0 mismatches in 3,567 trust-months).
2. **Model:** star schema with one fact table and four dimensions (date, trust, specialty, wait band), stored as TMDL text files.
3. **Measures:** 19 DAX measures for totals, shares, year-on-year change and an England benchmark.
4. **Test:** I worked out the expected answers in Python first, then checked the Power BI measures against them and against NHS England's published October 2026 figures.
5. **Report:** three pages (Backlog, Trend, Specialty) with trust and month dropdowns.

## Findings (October 2026)

| | Sherwood Forest | England (NHS trusts) |
|---|---:|---:|
| Waiting list (pathways) | 32,724 | 6,586,628 |
| Change on October 2025 | -9.7% | not comparable (see limits) |
| Waiting over 52 weeks | 522 (1.6%) | 111,375 (1.7%) |
| Waiting within 18 weeks | 64.7% | 64.9% |

- Sherwood Forest's share waiting over a year fell from 2.1% in November 2024 to 0.8% in November 2025, then rose back to 1.6%. England followed a similar path, from 3.1% down to 1.4% in March 2026 and back up to 1.7%.
- Both are still far from the 92% within-18-weeks standard.
- At Sherwood Forest, gynaecology (93), general surgery (92) and oral surgery (75) have the most waits over 52 weeks.

## Limits
- **Compare shares, not counts, for England.** My England total is 6.59 million against about 7.4 million published. Most of the gap is that my model leaves out independent providers (about 0.52 million). NHS England also adds estimates for seven trusts that did not submit (about 0.32 million). The England shares are within one percentage point. Details: [published comparison](docs/published_comparison.md).
- The waiting list counts pathways, not unique patients.
- The report was built in Power BI Web on a free licence, which cannot publish publicly, so the report is shown as [screenshots](docs/screenshots/) and the interactive web page above.

## Files
- [One-page write-up](docs/one_page_writeup.md): findings, caveat and limits
- [Plan and decisions](docs/plan.md)
- [Data notes](docs/data_notes.md), [DAX measures](docs/dax_measures.md), [expected test values](docs/expected_values.md)
- `scripts/`: run in number order. `01` downloads, `02` cleans, `03` writes the TMDL model, `04` checks it, `05` builds the Excel workbook for Power BI Web, `06` builds the web page data
- `data/clean/`: cleaned fact and dimension CSVs (the raw zips in `data/raw/` are about 82 MB)
- `powerbi/`: semantic model (TMDL) and report theme
- `site/`: the web page. Plain HTML, CSS and JavaScript with SVG charts, no build step. Run `python3 -m http.server` inside `site/` to view it locally
- [Windows setup](docs/windows_setup.md): rebuilding the report in Power BI Desktop

## Licence
Data: NHS England RTT waiting times statistics. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
