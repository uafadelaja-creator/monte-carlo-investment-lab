## 2026-11-07 · Unified historical dashboard

- Replaced the main dashboard's embedded illustrative data with the uploaded
  historical dataset. Default view shows observed normalized performance.
- Added historical bootstrap percentile curves and all contribution controls
  using joint sampled returns, with a clearly labeled hypothetical shock option.
- Unified both pages with shared CSS, navigation, typography, and ETF definitions.
- Added historical chart inspection, accessible tabs, comparison CSV downloads,
  and a research page covering provenance, correlation, and block sensitivity.
- Added regression coverage for contribution variants and unitized risk accounting.

## 2026-11-07 · Historical ETF refresh (engine v0.4.1)

- Ingested the user-provided daily adjusted-price CSV locally, with input hash,
  date range, row count, and dependency versions recorded in aggregate metadata.
- Recomputed 50,000-path monthly bootstrap results through October 2026; excluded
  partial November. Preserved the separate illustrative and pairs-research models.
- Added strict CSV validation and missing-month checks, and corrected the historical
  drawdown chart to include initial capital in its running peak.
- Generated the historical page from aggregate JSON, added ETF explanations, and
  linked it prominently from the main dashboard. Vendor prices remain gitignored.

# Changelog

## v0.14 · 27 December 2026

- Refreshed the unchanged fixed-pair holdout through 24 December. Four new
  sessions, no new entries, and all three prospective states flat.
- Appended SO/XEL's 21 December five-session checkpoint: +0.73% paper net versus
  +2.47% XLU. The 20- and 60-session checkpoints remain pending.
- Hardened checkpoint dating against missing bars with a pinned XNYS calendar.
  Preserve old rows and use a consistent adjusted-price vintage within each return.
- Replayed the daily scanner audit (227 pairs, 173 tests, no current qualifiers)
  and reproduced six outputs byte-for-byte in a second 50,000-path run.
- Left both original portfolio simulation layers unchanged.

## v0.13 · 20 December 2026

- Extended the unchanged frozen-pair holdout through 18 December. No new
  historical entries occurred: V/MA remains −0.005% net, KO/PEP remains inactive,
  and XOM/CVX remains −2.72% net with a −3.27% maximum drawdown.
- Continued the fixed-pair forward chain with all three pairs flat on 18 December;
  no execution reference or trade was manufactured.
- Added `discovery_outcome_audit.py`, a second immutable ledger that resolves every
  frozen discovery qualification using a verified adjusted-price input hash.
- Resolved SO/XEL's 14 December daily-bar reference without backfilling a result.
  The 5/20/60-session outcomes remain pending under the original frozen direction.
- Declared exact checkpoint counting, round-trip turnover cost, calendar-day borrow
  calculation, sector-benchmark comparison, and all-candidate retention policy.
- Re-audited the PAIR//LAB snapshot through 18 December: 227 pairs enumerated,
  169 Engle–Granger tests, zero current FDR survivors, and 54 archived deep reviews.
- Reproduced six aggregate/bootstrap outputs byte-for-byte in a second 50,000-path
  run; 55 Python tests and all dashboard/site/audit checks pass.
- Preserved the illustrative simulator and contribution-aware ETF bootstrap
  unchanged and separate from both statistical-arbitrage research layers.

## v0.12 · 13 December 2026

- Extended the unchanged frozen-pair holdout through 11 December; no new
  historical entries occurred. V/MA remains −0.005% net, KO/PEP remains inactive,
  and XOM/CVX improved to −2.72% net while remaining an underpowered negative result.
- Continued the immutable forward ledger: XOM/CVX recorded a paper EXIT, while
  the earlier 30 November reference remains the only resolved prospective entry.
- Froze SO/XEL, the first broader-discovery research candidate, before any later
  completed session existed. Added a distinct chained outcome protocol with
  5/20/60-session checkpoints, XLU comparison, and declared cost/borrow scenarios.
- Preserved the discovery layer as hypothesis generation only; it does not revise
  the three fixed pairs, create an order, or constitute a recommendation.
- Validated the public scanner's full-precision threshold handling and independent
  saved-input audit through 11 December: 227 pairs, 170 Engle–Granger tests, two
  FDR survivors, one final research candidate, and 44 archived deep reviews.
- Reproduced six aggregate/bootstrap outputs byte-for-byte in a second 50,000-path
  run; 50 Python tests and all dashboard/site/audit checks pass.
- Preserved the assumption-driven simulator and contribution-aware historical ETF
  dashboard unchanged and separate from both empirical research layers.

## v0.11 · 6 December 2026

- Extended the unchanged frozen-pair holdout through 4 December; XOM/CVX added
  two historical entries since v0.10 and deteriorated from −2.29% to −2.83% net.
- Preserved the 27 November forward observation and resolved its 30 November
  daily-bar reference exactly once without asserting an executable fill.
- Added a human-readable resolution table with adjusted and raw close references,
  while retaining explicit spread, borrow, and fill limitations.
- Added continuous chained-fixture coverage for entry → resolution → exit or
  reversal, including idempotent reruns and event-specific resolution counts.
- Re-audited the PAIR//LAB snapshot through 4 December: 227 pairs enumerated,
  163 cointegration tests, 30 archived deep reviews, and zero qualified candidates.
- Reproduced six aggregate/bootstrap outputs byte-for-byte in a second 50,000-path
  run; 44 Python tests and all dashboard/site smoke audits pass.
- Preserved the assumption-driven simulator and contribution-aware historical ETF
  dashboard unchanged and separate from both empirical research layers.

## v0.10 · 22 November 2026

- Extended the unchanged frozen-pair holdout through 20 November; five new
  sessions produced no entry and all three prospective states remained flat.
- Continued the aggregate and hash-chained forward ledgers without revising the
  fixed pair list, thresholds, execution assumptions, costs, or borrow scenario.
- Added event-policy lifecycle coverage: EXIT records never create a modeled
  execution resolution, while REVERSAL records resolve once and remain idempotent.
- Independently re-audited the newer PAIR//LAB daily discovery snapshot: 227 pairs
  enumerated, 164 cointegration tests, 12 archived deep reviews, and zero qualified
  candidates through 20 November.
- Confirmed recent daily discovery workflows and Pages deployments are succeeding;
  no fabricated scanner result or active trade alert was found.
- Reproduced six aggregate/bootstrap outputs byte-for-byte in a second 50,000-path
  run; 43 Python tests and all dashboard/site smoke audits pass.
- Preserved the assumption-driven simulator and contribution-aware historical ETF
  dashboard unchanged and separate from both empirical research layers.

## v0.9 · 15 November 2026

- Extended the unchanged frozen-pair holdout through 13 November; five new
  sessions produced no entries and all three prospective states remained flat.
- Corrected the case-sensitive Kenneth French archive endpoint and switched its
  fetch to a declared, pinned HTTP dependency; the official factor file again
  downloads reproducibly through 30 September 2026.
- Added an end-to-end synthetic forward-audit lifecycle test proving that an entry
  resolves on the next completed session exactly once and remains idempotent.
- Continued both append-only ledgers, preserved the protocol fingerprint, and
  disclosed another upstream adjusted-price prefix revision.
- Reproduced six aggregate/bootstrap outputs byte-for-byte in a second 50,000-path
  run; 22 Python tests and all PAIR//LAB site/smoke audits pass.
- Preserved the assumption-driven simulator and historical ETF dashboard unchanged;
  the provisional 18-pair screen did not alter the fixed empirical hypotheses.

## v0.8 · 8 November 2026

- Extended the frozen pairs holdout through 6 November without changing
  hypotheses or trading parameters; five new sessions produced no entries.
- Added Monte Carlo standard errors and Wilson 95% intervals for profit/loss
  frequencies at every 1/3/6/12/24/36-month horizon.
- Continued the append-only aggregate and forward ledgers; all three pairs
  remained flat, with no pending execution audit.
- Reproduced aggregate outputs byte-for-byte in a second 50,000-path run,
  confirmed ledger idempotency, and expanded the suite to 17 tests.
- Preserved the assumption-driven simulator and historical ETF dashboard unchanged.

## v0.7 · 1 November 2026

- Extended the frozen pair holdout through 30 October; five new sessions produced
  no entries and did not change the no-edge conclusion.
- Added `forward_signal_audit.py`, a prospective append-only ledger with chained
  SHA-256 integrity, idempotent observations, and next-session resolution logic.
- Added raw open/high/low/volume audit downloads while keeping all vendor tables
  excluded from Git.
- Explicitly labels daily range as a non-spread proxy and borrow availability as
  unobserved rather than inventing execution realism.
- Extended official Kenneth French factors through September 2026 and expanded
  the validation suite from eleven to sixteen tests.

## v0.6 · 25 October 2026

- Extended the frozen pair holdout through 23 October without changing hypotheses
  or trading parameters; five new sessions produced no entries.
- Added an idempotent sequential evidence ledger and protocol SHA-256 fingerprint.
- Added a prior-prefix adjusted-price hash check to disclose upstream data revisions.
- Expanded aggregate reports with 12- and 36-month profit/loss probabilities.
- Added bounded Kenneth French download retries and dynamic exclusion of the
  current in-progress market session.
- Pinned CI's direct dependencies and expanded the test suite from seven to eleven tests.

## v0.5 · 18 October 2026

- Integrated the statistical-arbitrage prototype as a separate empirical layer.
- Predeclared V/MA, KO/PEP, and XOM/CVX with SPY and sector benchmarks.
- Added one-session delayed fills, explicit turnover and borrow assumptions,
  six-horizon 50,000-path moving-block resampling, and cost/window sensitivity.
- Added synthetic leakage, execution-delay, cost, and reproducibility tests.
- Added a GitHub Actions validation workflow that does not commit raw vendor data.
- Preserved the original illustrative engine and v0.4 ETF bootstrap unchanged.

## v0.4 · 11 October 2026

- Completed the empirical ARKK/QUAL/SPY historical extension.
- Added 140 common monthly returns and a cached, hashed adjusted-price input.
- Added 50,000-path joint moving-block bootstrap across six horizons.
- Added empirical Sharpe, volatility, drawdown, skewness, kurtosis, VaR, CVaR, and correlations.
- Added block-length sensitivity, shock analysis, two GitHub-rendered charts, dashboard JSON, tests, and a standalone historical-results page.
- Preserved the v0.3 parametric model as a separate model-risk comparison.

## v0.3 · 4 October 2026

- Added paired return-reversion, volatility/correlation stress, and contribution scenarios.
- Corrected CAGR and drawdown to use unitized return paths.
- Added deterministic rerun validation.

## v0.2 · 27 September 2026

- Added correlated fat-tailed Student-t returns, six horizons, benchmark comparison, and complete risk metrics.

## v0.1 · 26 September 2026

- Created the initial assumption-based Monte Carlo demonstration.

