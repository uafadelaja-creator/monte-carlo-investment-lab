# Historical data + statistical-arbitrage research (v0.14)

This empirical module is separate from the original assumption-driven `simulate.py`.
It tests predeclared pairs and does not generate live trade alerts or assert alpha.

## Fixed research protocol

| Item | Frozen setting |
|---|---|
| Candidate hypotheses | V/MA, KO/PEP, XOM/CVX |
| Broad benchmark | SPY |
| Sector benchmarks | XLF, XLP, XLE |
| Exploration window | 2015-01-01 through 2022-12-30 |
| Holdout start | 2023-01-03 |
| Formation / normalization | 252 / 60 sessions |
| Refit frequency | 21 sessions |
| Entry / exit / stop | ±2.0 / ±0.5 / ±3.5 Z |
| Cointegration gate | trailing Engle-Granger p ≤ 0.05 |
| Modeled execution | signal after close T; fill at close T+1; P&L begins T+1→T+2 |
| Turnover cost | 10 bps per notional dollar traded |
| Borrow drag | hypothetical 3% annual rate on short notional |
| Monte Carlo | 50,000 moving-block paths, 20-session blocks, seed 20261018 |

The three pairs are hypotheses, not presumed cointegrated opportunities. The protocol
does not choose a winner after seeing the holdout.

## Reproduce locally

1. Use Python 3.11+.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   python -m pip install -r requirements-ci.txt
   ```

4. Download exploratory data through the final completed trading session. By
   default the current date is exclusive, preventing use of an in-progress day:

   ```bash
   python download_prices.py --start 2015-01-01
   ```

5. Inspect `data/download_manifest.json`, missing observations, and hashes.
   `adjusted_close.csv` is the model input. It approximates total return after
   vendor corporate-action adjustment and is **not an executable historical price**.
   `raw_close.csv` is audit context only. Both are excluded from Git.

   Download the official daily Fama-French research factors for descriptive
   HAC-robust attribution:

   ```bash
   python download_french_factors.py --retries 3
   ```

6. Run the complete fixed protocol:

   ```bash
   python run_stat_arb_research.py \
     --test-start 2023-01-03 \
     --paths 50000 --block 20 --seed 20261018
   ```

7. Run tests:

   ```bash
   python -m unittest discover -s tests -v
   ```

8. Append an aggregate monitoring snapshot without revising the protocol:

   ```bash
   python monitor_stat_arb.py \
     --results results/stat_arb \
     --manifest data/download_manifest.json \
     --prices data/adjusted_close.csv \
     --ledger results/stat_arb/monitoring_ledger.csv \
     --report results/stat_arb/MONITORING_LATEST.md
   ```

9. Append a prospective state snapshot. Do not seed this ledger with historical
   signals that were not actually observed before their next session:

   ```bash
   python forward_signal_audit.py \
     --results results/stat_arb \
     --data data \
     --ledger results/stat_arb/forward_signal_ledger.csv \
     --report results/stat_arb/FORWARD_SIGNAL_AUDIT.md
   ```

10. When the separate daily scanner produces a `research_candidate`, freeze it
    before any later completed-session return exists:

    ```bash
    python discovery_candidate_audit.py \
      --scan stat-arb-dashboard/data/daily_discovery.json \
      --ledger results/discovery_candidate_ledger.csv \
      --report results/DISCOVERY_CANDIDATE_AUDIT.md
    ```

    This creates a separate chained research ledger. It cannot add a candidate to
    the fixed three-pair holdout and does not create an order or trade alert.

11. Resolve references and only matured checkpoints using a separately downloaded
    candidate/benchmark file:

    ```bash
    python download_prices.py \
      --tickers SO XEL XLU --start 2026-12-11 \
      --outdir data/discovery_outcomes
    python discovery_outcome_audit.py \
      --qualifications results/discovery_candidate_ledger.csv \
      --prices data/discovery_outcomes/adjusted_close.csv \
      --manifest data/discovery_outcomes/download_manifest.json \
      --ledger results/discovery_outcome_ledger.csv \
      --report results/DISCOVERY_OUTCOME_AUDIT.md
    ```

    The script verifies the price-file SHA-256 against the manifest. Checkpoint N
    is exactly N completed XNYS exchange sessions after the next-session reference,
    using `exchange-calendars==4.11.3`. A missing or invalid endpoint fails the
    audit instead of shifting the holding period. Unmatured checkpoints stay absent.

## Outputs

The baseline report for each pair contains net return, CAGR, volatility, Sharpe and
Sortino ratios at a disclosed 0% risk-free assumption, maximum drawdown, exposure,
turnover, modeled costs, SPY and sector-benchmark metrics, and moving-block
distributions for 1/3/6/12/24/36 months. The aggregate runner also records 5/10/20
bps cost sensitivity and 126/252/504-session formation sensitivity.
Each pair report also includes a descriptive Fama-French three-factor regression
when the official factor file is present; its alpha p-value is not treated as proof.
Every bootstrap frequency now includes a Wilson 95% interval for finite Monte Carlo
sampling error. That interval does not cover model, parameter, vendor, historical-
sample, or regime uncertainty and must not be presented as a predictive interval.

No capital contributions are modeled in this self-financing long/short module.
That differs from the contribution-aware ETF portfolio Monte Carlo.

The monitoring ledger is idempotent by observation date, data-through date, pair,
and protocol fingerprint. A protocol change raises an error so a revised model
cannot be silently mixed with the frozen series. The prefix-hash check also flags
when an upstream vendor changes previously downloaded history.

The forward ledger starts prospectively and hash-chains every observation. A newly
observed entry remains pending until a later run has the next completed session.
The resolution stores adjusted model prices and raw open/close audit references,
plus daily range and trailing dollar-volume context. These are not proof of an
executable fill. Bid/ask quotes and borrow inventory remain unavailable.

The discovery-candidate ledger is distinct from both the fixed holdout and its
forward state ledger. Every qualifying scanner observation is frozen, preventing
the later selection of only a winning candidate. Protocol
`daily-discovery-forward-outcome-v1` records the next completed adjusted close as
a paper reference, beta-hedged gross-normalized weights, XLU or the declared sector
ETF, 5/20/60-session checkpoints (20 primary), 10 bps turnover cost, and 3% annual
hypothetical short borrow. No reference or outcome is populated before it exists.

The separate outcome ledger preserves the qualification row unchanged. At a
matured checkpoint it calculates frozen-weight gross return, deducts 10 bps on
one gross dollar at both entry and exit, deducts 3% APR on the frozen short weight
using elapsed calendar days/365, and compares net return with flat cash and the
matched sector ETF. The calculation protocol has SHA-256
`d0790b4716693918c96f57740dbdfb47a31712f3d9abe52a38683e51f19b7e14`.
Use both adjusted endpoints from the same input vintage for each new comparison.
An earlier reference row remains immutable even when a later download rebases
its adjusted price. The ledger keeps the exact prices and hash used for each result.

## Data and research sources

- Yahoo Finance through [yfinance](https://ranaroussi.github.io/yfinance/) is an
  unofficial exploratory source; availability, corrections, and permitted uses
  can change.
- [Kenneth French's official data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
  supplies the daily factors used for descriptive HAC-robust attribution.
- [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
  will support future point-in-time classifications using filing availability dates.
- Delisting-inclusive CRSP data would materially improve the universe study if
  authorized institutional access becomes available. This project does not imply
  direct undergraduate WRDS access.
- Cointegration uses the documented
  [statsmodels Engle-Granger implementation](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.coint.html).

## What the prototype does not establish

- Present-day liquid pairs introduce survivorship and point-in-time membership bias.
- A trailing cointegration p-value is a filter, not proof of durable mean reversion.
- Repeated rolling tests are dependent; ordinary p-values do not fix data snooping.
- Adjusted closes do not model next-session executable quotes, spreads, market
  impact, locates, recalls, margin requirements, intraday gaps, taxes, or outages.
- The 10 bps cost and 3% borrow assumptions are scenarios, not observed costs.
- Moving-block resampling is conditional on the observed holdout and cannot create
  a truly unseen crisis or structural break.
- Risk-adjusted returns and statistical significance do not by themselves prove
  implementable alpha.

## First fixed holdout, 18 October 2026

The protocol used adjusted daily observations through 2026-10-16. V/MA made two
entries and returned −0.005% net; KO/PEP made no entries; XOM/CVX made one entry
and returned −2.29% net. The rules were exposed only 0%–2.1% of sessions. At 36
months, moving-block loss probabilities were 45.7% for V/MA and 80.1% for XOM/CVX;
KO/PEP stayed at zero because it never traded. Formation-window and transaction-
cost sensitivity was material. This is evidence of inactivity/instability, not a
validated alpha source.

## Sequential update, 25 October 2026

Five additional completed sessions extended the sample through 2026-10-23. No
pair generated a new entry, and cumulative net results remained effectively
unchanged. V/MA's 36-month bootstrap loss probability moved from 45.7% to 45.4%;
XOM/CVX remained approximately 80.1%; KO/PEP stayed inactive. The prior sample
prefix did not reproduce the earlier adjusted-price hash, so the monitor records
an upstream revision warning. No parameters were changed in response.

## Forward-audit initialization, 1 November 2026

Five additional completed sessions extended the sample through 2026-10-30 with
no new entry. All three pairs were flat at the prospective audit start. V/MA had
a 1.08 Z-score but a 0.814 trailing cointegration p-value; XOM/CVX had a −0.60
Z-score and 0.071 p-value; KO/PEP had no valid current estimate. Because no entry
was observed, no next-session execution audit is pending.

The unchanged historical results remain −0.005% net for V/MA, 0% inactive for
KO/PEP, and −2.29% for XOM/CVX. The 36-month moving-block loss probabilities are
45.2%, 0.0% inactive, and 79.9%. This remains an underpowered negative result.

## Sequential update, 8 November 2026

Five additional completed sessions extended the sample through 2026-11-06.
No pair generated a new entry, and all three prospective states remained flat.
V/MA's current Z-score was 1.18 with a 0.814 trailing cointegration p-value;
XOM/CVX's was −0.99 with a 0.071 p-value; KO/PEP again had no valid estimate.
No next-session execution audit is pending.

The historical holdout remains sparse: V/MA has two entries and −0.005% net,
KO/PEP has no entries, and XOM/CVX has one entry and −2.29% net. At 50,000
paths, 36-month loss frequencies were 45.27% (Monte Carlo 95% interval
44.83%–45.71%) and 79.81% (79.45%–80.16%) for V/MA and XOM/CVX. KO/PEP's
0% frequency still denotes inactivity. The new intervals quantify simulation
noise only; broader research uncertainty is much larger.

## Sequential update, 15 November 2026

Five additional completed sessions extended the frozen holdout through
2026-11-13. No pair generated a new entry, and the forward states remained flat.
V/MA ended at Z = −1.14 with a 0.652 trailing cointegration p-value; XOM/CVX
ended at Z = −1.13 with p = 0.011, but did not cross the frozen ±2.0 entry gate;
KO/PEP again had no valid current estimate. No next-session execution audit is
pending.

The holdout still contains only three entries: V/MA has two and −0.005% net,
KO/PEP has none, and XOM/CVX has one and −2.29% net. The 36-month moving-block
loss frequencies are 45.19% (Monte Carlo 95% interval 44.76%–45.63%) for V/MA
and 79.52% (79.17%–79.88%) for XOM/CVX. KO/PEP's 0% remains inactivity.

The official factor downloader now uses the current case-sensitive archive URL
and a pinned HTTP client; 26,338 factor rows were retrieved through 2026-09-30.
An end-to-end synthetic test now verifies that a prospective entry resolves on
the next completed session exactly once and remains idempotent on later runs.
The separate provisional 18-pair PAIR//LAB screen passes its audits, but it is
not part of the frozen confirmatory protocol and did not select these results.

## Sequential update, 22 November 2026

Five additional completed sessions extended the frozen holdout through
2026-11-20. No pair generated a new entry, and all forward states remained flat.
V/MA ended at Z = −1.18 with a 0.652 trailing cointegration p-value. XOM/CVX
ended at Z = −1.95 with p = 0.011—close to, but still inside, the unchanged ±2.0
entry gate. KO/PEP again had no valid current estimate. No next-session execution
audit is pending.

The holdout remains underpowered: V/MA has two entries and −0.005% net, KO/PEP
has none, and XOM/CVX has one and −2.29% net. The 36-month moving-block loss
frequencies are 45.01% (Monte Carlo 95% interval 44.58%–45.45%) for V/MA and
79.43% (79.08%–79.78%) for XOM/CVX. KO/PEP's 0% remains inactivity.

The wider PAIR//LAB discovery layer is separate. Its 20 November snapshot covered
75 stocks (74 current), enumerated 227 same-industry pairs, ran 164 cointegration
tests, and found zero candidates passing the combined gates or FDR control. The
independent audit recomputed 221 available pair rows from the saved input and
passed; this checks arithmetic and provenance hashes, not vendor accuracy or
future profitability.

Forward-audit tests now cover event policy directly: EXIT observations never
create next-session resolutions, while REVERSAL observations resolve exactly once
and remain idempotent. The full suite contains 43 passing tests.

## Sequential update, 6 December 2026

The unchanged protocol now uses 2,999 completed-session rows through 4 December.
V/MA still has two entries and −0.005% net; KO/PEP remains inactive; XOM/CVX now
has three entries and −2.83% net, with a −3.27% maximum drawdown. The 36-month
moving-block loss frequencies are 44.94% (Monte Carlo 95% interval
44.50%–45.38%) for V/MA and 84.74% (84.42%–85.05%) for XOM/CVX.

The forward-only XOM/CVX ENTRY frozen from 27 November has one later-session
reference dated 30 November: adjusted and raw closes of 161.5000 for XOM and
211.9900 for CVX. This is daily-bar audit context, not an executable fill. On
4 December the paper state remained HOLD at Z = −2.27 and p = 0.011. The chained
ledger has 19 records, one resolution, and validates successfully.

The broader discovery snapshot through 4 December enumerated 227 pairs, tested
163 for cointegration, archived 30 unique deep reviews, and produced zero nominal
combined-gate or FDR-qualified candidates. Its independent saved-input audit
passes. A continuous synthetic fixture now covers entry → resolution → exit or
reversal in one chain, and the full suite contains 44 passing tests.

## Sequential update, 13 December 2026

Five additional sessions extended the unchanged frozen holdout through
11 December. No new historical entry occurred. V/MA remains at two entries and
−0.005% net; KO/PEP remains inactive; XOM/CVX remains at three entries and
−2.72% net. Its 36-month moving-block loss frequency is 87.39% (Monte Carlo
95% interval 87.09%–87.68%); V/MA's is 44.74% (44.30%–45.17%). The adjusted-price
prefix hash changed again, so differences combine new sessions and vendor revision.

The prospective XOM/CVX paper state recorded an EXIT on 11 December at
Z = −1.22 and trailing p = 0.057. The prior 30 November reference remains the
only resolved prospective entry. No new fill is asserted.

The separate daily discovery layer produced its first research candidate:
SO/XEL on 11 December. Full-precision values were correlation 0.7529458890,
Z = 4.0528534661, Engle–Granger p = 0.0001014464, BH-FDR q = 0.0115141674,
hedge beta 1.0253068700, and half-window beta drift 4.5497%. The precommitted
research direction is short SO / long XEL at gross-normalized weights
−0.4937523369 / +0.5062476631, benchmarked to XLU. Its 5-, 20-, and 60-session
outcomes are all pending because no later completed session existed at freezing.

The saved-input daily audit passes through 11 December: 227 pairs enumerated,
170 cointegration tests, two nominal/FDR survivors, one final candidate, and
44 archived deep reviews. Four new ledger tests cover full-precision freezing,
CSV round trips, idempotency, and mutation detection. The full suite contains
50 passing tests. One candidate is insufficient evidence of calibration or alpha.

## Sequential update, 20 December 2026

Five additional sessions extended the unchanged frozen holdout through
18 December. No new historical entry occurred. V/MA remains at two entries and
−0.005% net; KO/PEP remains inactive; XOM/CVX remains at three entries and
−2.72% net with a −3.27% maximum drawdown. The 36-month moving-block loss
frequencies are 44.74% (Monte Carlo 95% interval 44.30%–45.17%) for V/MA and
89.67% (89.40%–89.94%) for XOM/CVX. KO/PEP's 0% remains inactivity.

All fixed-pair forward states were flat on 18 December: V/MA Z = 0.52 with
trailing p = 0.546, XOM/CVX Z = −1.13 with p = 0.057, and KO/PEP had no valid
estimate. The prior 30 November XOM/CVX reference remains the only resolved
fixed-pair prospective entry.

SO/XEL's next-session reference is now mechanically resolved at the 14 December
adjusted closes: SO 92.4000, XEL 76.9800, and XLU 42.1500. The qualification
ledger remains unchanged; the new outcome ledger stores the reference under a
separate hash chain. No 5-session checkpoint had matured by 18 December, because
the fifth completed session after the reference is 21 December.

The live discovery state no longer qualifies SO/XEL. By 18 December its
correlation was 0.745958, Z was 0.392015, p was 0.011004, and BH-FDR q was
0.832650; the correlation, deviation, and FDR gates failed. Across the current
screen there were zero FDR survivors and zero research candidates. This state
change is descriptive and is not substituted for the precommitted outcome.

The saved-input scanner audit passes through 18 December: 227 pairs enumerated,
169 cointegration tests, zero current FDR survivors, and 54 archived deep reviews.
Five new tests cover session counting, round-trip costs, borrow drag, chain
idempotency/mutation detection, missing benchmarks, and source-hash verification.
The full suite contains 55 passing tests.

## Sequential update, 27 December 2026

The unchanged fixed pairs had no new entries through 24 December. Their net
holdout returns were −0.005% V/MA, flat/inactive KO/PEP, and −2.72% XOM/CVX.
The SO/XEL extended study appended its 21 December five-session checkpoint:
+0.73% modeled net, compared with +2.47% XLU and 0% flat cash. The primary
20-session outcome remains pending. Data hashes, assumptions, and test evidence
are in [the weekly report](RUN_2026-12-27.md).

## Roadmap

1. Continue both frozen ledgers without treating weekly runs as independent tests.
2. Add a documented bid/ask or trade-and-quote source and contemporaneous borrow
   inventory if accessible; do not infer either from daily bars.
3. Add a delisting-inclusive, point-in-time universe if authorized data become
   available.
4. Accumulate enough prospective events before evaluating execution slippage or
   considering any real-money use.
5. Resolve SO/XEL's remaining 20-/60-session outcomes mechanically as they mature; never
   revise its direction, benchmark, costs, or primary horizon.
6. Continue freezing every future discovery qualifier, including failures, and
   evaluate the cohort only after enough independent primary outcomes accumulate.

