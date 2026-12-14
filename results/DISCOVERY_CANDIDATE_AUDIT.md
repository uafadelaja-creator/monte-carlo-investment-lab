# Daily-discovery candidate audit

Protocol: `daily-discovery-forward-outcome-v1`
Protocol SHA-256: `9daa67b71532adc7beaad319c35db135c48d54f8e10f679f70387830f30f63f9`

This ledger freezes newly qualified discovery hypotheses before later-session
returns exist. It is research-only and does not create an order or trade alert.

| Pair | Signal date | Direction | Weights A / B | Benchmark | Primary checkpoint | Status |
|---|---|---|---:|---|---:|---|
| SO/XEL | 2026-12-11 | SHORT_A_LONG_B | -0.4938 / 0.5062 | XLU | 20 sessions | pending_next_completed_session |

## Frozen evaluation rules

- Qualification: p<0.05; correlation>0.75; |z|>=2; universe BH-FDR q<0.05; positive beta; half-window beta drift<=30%.
- Timing: metrics use completed close T and training data strictly before T.
- Paper reference: adjusted close of the next completed session T+1.
- Checkpoints: 5, 20 (primary), and 60 completed sessions after the reference.
- Cost scenario: 10 bps per notional dollar traded; hypothetical 3% annual short borrow.
- Comparisons: flat cash and the declared sector ETF on matched dates.
- Every qualifier is frozen; no winning pair may be chosen after outcomes.

## Limitations

- Yahoo adjusted closes approximate total return and are not executable quotes.
- Bid/ask spreads, slippage, locates, recalls, margin and actual borrow are unobserved.
- Current-universe screening has survivorship and point-in-time membership bias.
- One qualifying event cannot establish calibration, significance, or alpha.
- Hash chain status: **valid**.
