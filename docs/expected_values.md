# Expected values for testing the DAX

Computed directly from `data/clean/fact_rtt.csv` with Python, independent of the model.
After opening the model, put each measure in a table visual with the same filters and compare.

| Scope | Month | Total Waiting | Over 52w | Share Over 52w | Share Within 18w |
|---|---|---:|---:|---:|---:|
| Sherwood Forest (RK5) | 2024-11 | 34,538 | 709 | 2.1% | 63.2% |
| Sherwood Forest (RK5) | 2025-10 | 36,257 | 315 | 0.9% | 60.4% |
| Sherwood Forest (RK5) | 2026-10 | 32,724 | 522 | 1.6% | 64.7% |
| England (NHS providers) | 2024-11 | 7,117,077 | 219,591 | 3.1% | 58.2% |
| England (NHS providers) | 2025-10 | 6,898,238 | 169,507 | 2.5% | 60.7% |
| England (NHS providers) | 2026-10 | 6,586,628 | 111,375 | 1.7% | 64.9% |

Year-on-year check: for Oct 2026, `Total Waiting LY` must equal the Oct 2025 totals above (RK5 36,257; England 6,898,238).
Month-by-month rows with no prior year (Nov 2024 to Oct 2025) must show blank for the LY and YoY measures.
