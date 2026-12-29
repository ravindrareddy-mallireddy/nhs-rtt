# Comparison with NHS England's published October 2026 figures

Source: NHS England, RTT Statistical Press Notice for October 2026 (published 10 December 2026):
https://www.england.nhs.uk/statistics/wp-content/uploads/sites/2/2026/12/Oct26-RTT-SPN-Publication-PDF-397K-OxlPCI.pdf

| Measure (October 2026) | NHS England published | This model (England, NHS providers) | Difference |
|---|---|---|---|
| Waiting list (incomplete pathways) | 7.4 million | 6,586,628 | about -11% |
| Waiting over 52 weeks | 119,966 | 111,375 | -7.2% |
| Share over 52 weeks | 1.6% (119,966 / 7.4m) | 1.69% | +0.1 pt |
| Waiting up to 18 weeks | 65.8% | 64.9% | -0.9 pt |

## Why the waiting list differs
Worked out from the October 2026 full extract in `data/raw/` (provider total rows) and the press notice.

| Step | Pathways |
|---|---:|
| This model: NHS trusts, all commissioners | 6,586,628 |
| Less waits commissioned outside England, which the national figures leave out | -30,298 |
| Add independent providers (English commissioners) | +524,087 |
| Submitted data, England (matches Table 1 of the press notice) | 7,080,417 |
| Add estimates for seven trusts (their latest submitted totals, listed in the press notice) | +316,311 |
| Total with estimates (published as 7.4 million) | 7,396,728 |

So of the gap of about 0.81 million, independent providers are about 0.52 million and estimates about 0.32 million.
The seven trusts are RHQ, RA9, RK9, RNS, RX1, RW5 and RCF. This model uses submitted data only, keeps NHS trusts only
(codes starting `R`, see `data_notes.md`) and does not filter by commissioner.

I have not split the over-52-week gap in the same way.

## Consequence for the England benchmark
- Shares (over 52 weeks, within 18 weeks) are close to published: within 1 percentage point.
- England counts and the England year-on-year change are NOT comparable. Six of the seven trusts are in this model's
  October 2025 total but not its October 2026 total (Sheffield, RHQ, last submitted in June 2025). The model shows 6.90m
  in October 2025 and 6.59m in October 2026 (-4.5%). NHS England reports +0.02% including estimates.
- Sherwood Forest (RK5) submitted in both months, so its own figures are unaffected.
