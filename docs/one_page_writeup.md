# NHS waiting times: Sherwood Forest Hospitals vs England

**Question:** How long are waits at Sherwood Forest Hospitals NHS Foundation Trust (code RK5), and how does that compare with England?

**Data:** NHS England Referral to Treatment (RTT) monthly files, incomplete pathways, November 2024 to October 2026. Cleaned with Python, loaded into a star schema (one fact table, dimensions for date, trust, specialty and wait band) and reported in Power BI with DAX measures.

**Answer (October 2026):** the list is down 9.7% on a year, but waits over 52 weeks are up from 315 to 522. Figures count pathways (waits for treatment), so a person waiting for two treatments is counted twice.

## What the report shows (October 2026)

| Measure | Sherwood Forest | England |
|---|---|---|
| Waiting list (pathways) | 32,724 | not compared (see caveat) |
| Change on October 2025 | -9.7% (from 36,257) | not compared (see caveat) |
| Share waiting over 52 weeks | 1.6% (522 pathways) | 1.7% |
| Gap | -0.1 points (slightly better) | |

- The trust's share of long waiters fell from about 2.1% in November 2024 to a low of 0.8% in November 2025, then rose back to 1.6%.
- England followed a similar shape, falling from about 3.1% to 1.4% in March 2026, then edging up to 1.7%.
- Gynaecology (93), general surgery (92) and oral surgery (75) have the most waits over 52 weeks, followed by ear, nose and throat (60) and trauma and orthopaedics (50).

## How the report works

Three pages: **Backlog** (five headline cards and waits by time band), **Trend** (trust vs England over 24 months) and **Specialty** (long waits by specialty). Trust and month dropdowns change every number and chart. Waits over 52 weeks are shown in red.

## Caveat: compare shares, not counts

My England total for October 2026 is 6.59 million pathways. NHS England publishes about 7.4 million. Most of the 0.81 million gap is that my model leaves out independent providers (about 0.52 million). NHS England also adds estimates for seven trusts that did not submit data (about 0.32 million). My England year-on-year change (-4.5%) is not comparable with the published one for the same reasons.

The England **shares** are close: 1.69% over 52 weeks in my model against about 1.6% published, and 64.9% within 18 weeks against 65.8%. So the report compares each trust with England as a share of its list, never as a count. Sherwood Forest's own figures are unaffected.

Full comparison: [published_comparison.md](published_comparison.md). How I built it: [plan.md](plan.md).

![Backlog](screenshots/01_backlog.jpg)
![Trend](screenshots/02_trend.jpg)
![Specialty](screenshots/03_specialty.jpg)

## Tools used

Python (standard library only, no pandas) for cleaning, star-schema modelling, DAX (year-on-year, shares, England benchmark), Power BI report design with a custom theme, and checking my numbers against the published statistics.

## Limits

- One trust and 24 months. Independent-sector providers are excluded.
- Waiting list size is a count of pathways, not unique patients.
- The Power BI report lives in Power BI Web on a free licence, so it can't be published publicly. Screenshots are in `docs/screenshots/`, and an interactive web version built from the same data is at https://nhs-waiting-times-sherwood.vercel.app.

## Licence

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
