# Predeclared statistical-arbitrage research

Data through: **2026-12-04**
Source: **Yahoo Finance through yfinance (unofficial; exploratory research only)**
Test period starts: **2023-01-03**
Paths per pair and horizon: **50,000**
Seed: **20261018** (horizon-specific deterministic offsets)

These are fixed hypothesis tests, not ranked trade recommendations.
Adjusted closes are total-return approximations rather than executable prices.

| Pair | Net cumulative | CAGR | Volatility | Max drawdown | Entries | 12m P(loss), MC 95% CI | 36m P(loss), MC 95% CI |
|---|---:|---:|---:|---:|---:|---:|---:|
| V/MA | -0.00% | -0.00% | 0.45% | -0.56% | 2 | 25.09% [24.72%, 25.48%] | 44.94% [44.50%, 45.38%] |
| KO/PEP | 0.00% | 0.00% | 0.00% | 0.00% | 0 | 0.00% [0.00%, 0.01%] | 0.00% [0.00%, 0.01%] |
| XOM/CVX | -2.83% | -0.73% | 1.21% | -3.27% | 3 | 46.66% [46.22%, 47.10%] | 84.74% [84.42%, 85.05%] |

No pair is selected as a winner after observing the holdout. Statistical
significance, if any, would not by itself establish implementable alpha.
The reported Monte Carlo intervals isolate finite-path sampling error;
they do not include model, parameter, historical-sample, or regime uncertainty.
