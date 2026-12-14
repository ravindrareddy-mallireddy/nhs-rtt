# NHS waiting times (RTT): Sherwood Forest Hospitals vs England

**Live interactive version:** https://nhs-waiting-times-sherwood.vercel.app (explore the NHS waiting times data in the browser). The code for it is in `site/`: plain HTML, CSS and JavaScript with SVG charts, no build step. Open `site/index.html` through any static server, for example `python3 -m http.server` inside that folder.

Power BI portfolio project 1.

**Question:** How big is the waiting list at my local trust, how long are people waiting, and where is it getting worse?

**Data:** NHS England Referral to Treatment (RTT) waiting times, monthly, Nov 2024 to Oct 2026. Source: https://www.england.nhs.uk/statistics/

**Headline (October 2026):** 32,724 patients waiting at Sherwood Forest (-9.7% on last year). 1.6% have waited over 52 weeks, against 1.7% for England.

![Backlog page](docs/screenshots/01_backlog.jpg)

## Start here
- `docs/one_page_writeup.md`: findings, caveat and limits on one page
- `docs/plan.md`: the plan I followed and why
- `docs/screenshots/`: the three report pages (Backlog, Trend, Specialty)

## Layout
- `data/raw/`: downloaded monthly RTT zips, 24 months (public NHS England data, about 82 MB)
- `data/clean/`: cleaned fact and dimension CSVs
- `scripts/`: download, clean, model build, model check, Excel export (run in numeric order)
- `powerbi/`: semantic model as TMDL, and the report theme
- `docs/`: data notes, DAX measures, expected test values, published-figures comparison, Windows setup, write-up

## Status
- [x] Phase 1: download data
- [x] Phase 2: clean and reshape
- [x] Phase 3: model
- [x] Phase 4: measures
- [x] Phase 5: report pages (built in Power BI Web)
- [x] Phase 6: test against expected values and NHS England published figures
- [x] Phase 7: write-up
