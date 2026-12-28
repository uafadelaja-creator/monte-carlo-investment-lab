# Predeclared statistical-arbitrage research

Data through: **2026-12-24**
Source: **Yahoo Finance through yfinance (unofficial; exploratory research only)**
Test period starts: **2023-01-03**
Paths per pair and horizon: **50,000**
Seed: **20261018** (horizon-specific deterministic offsets)

These are fixed hypothesis tests, not ranked trade recommendations.
Adjusted closes are total-return approximations rather than executable prices.

| Pair | Net cumulative | CAGR | Volatility | Max drawdown | Entries | 12m P(loss), MC 95% CI | 36m P(loss), MC 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|
| V/MA | -0.00% | -0.00% | 0.45% | -0.56% | 2 | 24.53% [24.15%, 24.91%] | 44.86% [44.42%, 45.29%] |
| KO/PEP | 0.00% | 0.00% | 0.00% | 0.00% | 0 | 0.00% [0.00%, 0.01%] | 0.00% [0.00%, 0.01%] |
| XOM/CVX | -2.72% | -0.69% | 1.21% | -3.27% | 3 | 55.11% [54.67%, 55.55%] | 90.76% [90.50%, 91.01%] |

No pair is selected as a winner after observing the holdout. Statistical
significance, if any, would not by itself establish implementable alpha.
The reported Monte Carlo intervals isolate finite-path sampling error;
they do not include model, parameter, historical-sample, or regime uncertainty.
