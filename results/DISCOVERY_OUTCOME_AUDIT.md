# Discovery-candidate outcome audit

Outcome protocol: `daily-discovery-forward-outcome-calculation-v1`
Outcome protocol SHA-256: `d0790b4716693918c96f57740dbdfb47a31712f3d9abe52a38683e51f19b7e14`

This ledger resolves every frozen discovery candidate mechanically. Daily
adjusted closes are audit references, not asserted executable fills or alerts.

| Pair | Signal | Reference | 5 sessions | 20 sessions | 60 sessions |
|---|---|---|---|---|---|
| SO/XEL | 2026-12-11 | 2026-12-14 | 2026-12-21: +0.73% net vs. +2.47% XLU | pending | pending |

## Calculation policy

- The reference is the first completed adjusted-close session after the signal.
- Checkpoint N is exactly N completed sessions after that reference.
- Exchange session dates come from XNYS; a missing endpoint cannot move a checkpoint.
- Each checkpoint uses both adjusted endpoints from the same download. Earlier
  reference rows retain their original values, even if the vendor revises history.
- Net return deducts 10 bps at entry and exit plus 3% APR on short notional.
- Comparisons use flat cash and the matched sector ETF over identical dates.
- Every qualifier remains in the ledger whether it wins or loses.

## Limitations

- Adjusted closes approximate total return and are not trade-executable quotes.
- Spreads, slippage, locates, recalls, margin and actual borrow are unobserved.
- A pending or single completed event cannot establish calibration or alpha.
- Hash chain status: **valid**.
