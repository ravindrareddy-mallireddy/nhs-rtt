# Comparison with NHS England's published October 2026 figures

Source: NHS England, RTT Statistical Press Notice for October 2026 (published 10 December 2026):
https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/Oct26-RTT-SPN-Publication-PDF-397K-OxlPCI.pdf

| Measure (October 2026) | NHS England published | This model (England, NHS providers) | Difference |
|---|---|---|---|
| Waiting list (incomplete pathways) | 7.4 million | 6,586,628 | about -11% |
| Waiting over 52 weeks | 119,966 | 111,375 | -7.2% |
| Share over 52 weeks | 1.6% (119,966 / 7.4m) | 1.69% | +0.1 pt |
| Waiting up to 18 weeks | 65.8% | 64.9% | -0.9 pt |

## Why the numbers differ (not a reconciliation)
1. The published figures include NHS England's estimates for trusts that did not submit data.
   Seven trusts did not submit for October 2026 (RHQ, RA9, RK9, RNS, RX1, RW5, RCF). This model uses submitted data only.
2. This model keeps NHS trusts only (codes starting `R`). Independent-sector providers are dropped on purpose
   (see `data_notes.md`). The published headline is not documented as excluding them.

I have not isolated how much of the gap comes from each reason. That needs NHS England's detailed provider tables,
or the published "reported only" totals, which I did not use.

## Consequence for the England benchmark
- Shares (over 52 weeks, within 18 weeks) are close to published: within 1 percentage point.
- Absolute England counts and England year-on-year change are NOT comparable. Seven large trusts are missing in
  October 2026 but present in October 2025 (this model: 6.90m in Oct 2025 vs 6.59m in Oct 2026, -4.5%;
  NHS England reports +0.02% including estimates). Use shares for the England benchmark, not raw counts.
- Sherwood Forest (RK5) submitted in both months, so its own figures are unaffected.
