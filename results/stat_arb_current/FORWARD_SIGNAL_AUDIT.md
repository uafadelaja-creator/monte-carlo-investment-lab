# Forward paper-signal audit

Protocol SHA-256: `694c2d7be62c6f2d0093e91025f2408386ab910924d3434bbdc2087977529a60`
Frozen pairs: KO/PEP, V/MA, XOM/CVX

This append-only audit begins at its initialization date; it does not backfill
historical signals as if they had been observed in real time.

| Pair | Signal date | Event | State | Z-score | Coint. p | Execution audit |
|---|---|---|---|---:|---:|---|
| KO/PEP | 2026-12-04 | FLAT | flat | n/a | n/a | not_applicable |
| V/MA | 2026-12-04 | FLAT | flat | -0.98 | 0.652 | not_applicable |
| XOM/CVX | 2026-12-04 | HOLD | long_first_short_second | -2.27 | 0.011 | not_applicable |

Resolved prospective entries: **1**.

## Next-session reference audit

These are recorded daily-bar references, not asserted executable fills.

| Pair | Signal date | Reference date | Adjusted A / B | Raw close A / B | Status |
|---|---|---|---:|---:|---|
| XOM/CVX | 2026-11-27 | 2026-11-30 | 161.5000 / 211.9900 | 161.5000 / 211.9900 | resolved_next_session_close_audit |

## Interpretation limits

- Adjusted closes remain model inputs, not trade-executable quotes.
- Raw next-session closes are audit references; they do not prove fill quality.
- The daily range proxy is not a bid/ask spread estimate.
- Borrow inventory and actual borrow rates remain unobserved; the model uses a 3% APR scenario.
- Weekly observations can miss intraweek signal changes and are not trade alerts.
- Hash chain status: **valid**.
