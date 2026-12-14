"""Freeze daily-discovery candidates before any later-session outcome exists.

This module is deliberately separate from the predeclared three-pair study. It
does not create orders or claim an edge. It records the first still-observable
qualified candidate, its source/protocol hashes, direction, and future evaluation
rules in an append-only SHA-256 chain.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

import pandas as pd


PROTOCOL = {
    "name": "daily-discovery-forward-outcome-v1",
    "qualification": (
        "p<0.05; correlation>0.75; |z|>=2; universe BH-FDR q<0.05; "
        "positive beta; half-window beta drift<=30%"
    ),
    "signal_timing": "metrics use completed close T and training data strictly before T",
    "paper_reference": "adjusted close of the next completed session T+1",
    "position": "beta-hedged weights normalized to one dollar gross notional",
    "checkpoints_sessions_after_reference": [5, 20, 60],
    "primary_checkpoint_sessions": 20,
    "turnover_cost_bps_per_notional_dollar": 10.0,
    "hypothetical_short_borrow_apr": 0.03,
    "primary_comparisons": ["flat cash", "declared sector ETF"],
    "selection_policy": "freeze every qualified pair; never select a winner ex post",
}
PROTOCOL_SHA256 = hashlib.sha256(
    json.dumps(PROTOCOL, sort_keys=True, separators=(",", ":")).encode()
).hexdigest()

FLOAT_COLUMNS = {
    "correlation", "zscore", "cointegration_p", "fdr_q", "hedge_beta",
    "beta_drift_pct", "target_weight_a", "target_weight_b",
    "turnover_cost_bps", "borrow_apr",
}
LEDGER_COLUMNS = [
    "sequence", "record_key", "record_type", "observed_on", "signal_date",
    "pair", "ticker_a", "ticker_b", "industry", "benchmark",
    "protocol_sha256", "source_sha256", "source_path", "correlation", "zscore",
    "cointegration_p", "fdr_q", "hedge_beta", "beta_drift_pct", "direction",
    "target_weight_a", "target_weight_b", "paper_reference_status",
    "primary_checkpoint_sessions", "secondary_checkpoint_sessions",
    "turnover_cost_bps", "borrow_apr", "previous_row_sha256", "row_sha256",
]

SECTOR_BENCHMARKS = {
    "Airlines": "JETS",
    "Banks": "KBE",
    "Consumer staples": "XLP",
    "Defense": "XAR",
    "Fintech": "FINX",
    "Payments": "XLF",
    "Retail": "XRT",
    "Utilities": "XLU",
    "Financials": "XLF",
    "Consumer Staples": "XLP",
    "Energy": "XLE",
    "Semiconductors": "XSD",
    "Software": "XSW",
}


def _canonical(column: str, value: object) -> object:
    if value is None or value == "" or pd.isna(value):
        return ""
    if column == "sequence" or column == "primary_checkpoint_sessions":
        return int(float(value))
    if column in FLOAT_COLUMNS:
        return format(float(value), ".17g")
    return str(value)


def _row_hash(row: dict) -> str:
    payload = {
        column: _canonical(column, row.get(column))
        for column in LEDGER_COLUMNS
        if column != "row_sha256"
    }
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def verify_chain(ledger: pd.DataFrame) -> bool:
    previous = ""
    for _, series in ledger.iterrows():
        row = series.to_dict()
        if str(row.get("previous_row_sha256", "")) != previous:
            return False
        if str(row.get("row_sha256", "")) != _row_hash(row):
            return False
        previous = str(row["row_sha256"])
    return True


def append_rows(existing: pd.DataFrame, rows: list[dict]) -> pd.DataFrame:
    ledger = existing.copy()
    if ledger.empty:
        ledger = pd.DataFrame(columns=LEDGER_COLUMNS)
    known = set(ledger.get("record_key", pd.Series(dtype=str)).astype(str))
    previous = "" if ledger.empty else str(ledger.iloc[-1]["row_sha256"])
    additions = []
    for row in rows:
        if row["record_key"] in known:
            continue
        complete = {column: row.get(column, "") for column in LEDGER_COLUMNS}
        complete["sequence"] = len(ledger) + len(additions) + 1
        complete["previous_row_sha256"] = previous
        complete["row_sha256"] = _row_hash(complete)
        previous = complete["row_sha256"]
        known.add(complete["record_key"])
        additions.append(complete)
    if additions:
        addition_frame = pd.DataFrame(additions, columns=LEDGER_COLUMNS)
        ledger = addition_frame if ledger.empty else pd.concat(
            [ledger, addition_frame], ignore_index=True
        )
    return ledger[LEDGER_COLUMNS]


def build_rows(scan: dict, observed_on: str) -> list[dict]:
    provenance = scan.get("input_provenance", {})
    rows = []
    for candidate in scan.get("pairs", []):
        if candidate.get("status") != "research_candidate":
            continue
        if not all(candidate.get("gates", {}).values()):
            raise ValueError(f"Candidate has a failed gate: {candidate.get('pair')}")
        beta = float(candidate["beta"])
        zscore = float(candidate["z"])
        if beta <= 0:
            raise ValueError("Qualified candidate must have positive hedge beta")
        side = -1 if zscore > 0 else 1
        weight_a = side / (1 + beta)
        weight_b = -side * beta / (1 + beta)
        pair = str(candidate["pair"])
        a, b = pair.split("/")
        industry = str(candidate["industry"])
        rows.append(
            {
                "record_key": f"qualification|{pair}|{scan['as_of']}|{PROTOCOL_SHA256}",
                "record_type": "qualification",
                "observed_on": observed_on,
                "signal_date": scan["as_of"],
                "pair": pair,
                "ticker_a": a,
                "ticker_b": b,
                "industry": industry,
                "benchmark": SECTOR_BENCHMARKS.get(industry, "SPY"),
                "protocol_sha256": PROTOCOL_SHA256,
                "source_sha256": provenance.get("sha256_uncompressed_csv", ""),
                "source_path": provenance.get("path", ""),
                "correlation": candidate["correlation"],
                "zscore": zscore,
                "cointegration_p": candidate["p"],
                "fdr_q": candidate["q"],
                "hedge_beta": beta,
                "beta_drift_pct": candidate["beta_drift_pct"],
                "direction": "SHORT_A_LONG_B" if side < 0 else "LONG_A_SHORT_B",
                "target_weight_a": weight_a,
                "target_weight_b": weight_b,
                "paper_reference_status": "pending_next_completed_session",
                "primary_checkpoint_sessions": PROTOCOL["primary_checkpoint_sessions"],
                "secondary_checkpoint_sessions": "5,60",
                "turnover_cost_bps": PROTOCOL["turnover_cost_bps_per_notional_dollar"],
                "borrow_apr": PROTOCOL["hypothetical_short_borrow_apr"],
            }
        )
    return rows


def render_report(ledger: pd.DataFrame) -> str:
    lines = [
        "# Daily-discovery candidate audit",
        "",
        f"Protocol: `{PROTOCOL['name']}`",
        f"Protocol SHA-256: `{PROTOCOL_SHA256}`",
        "",
        "This ledger freezes newly qualified discovery hypotheses before later-session",
        "returns exist. It is research-only and does not create an order or trade alert.",
        "",
        "| Pair | Signal date | Direction | Weights A / B | Benchmark | Primary checkpoint | Status |",
        "|---|---|---|---:|---|---:|---|",
    ]
    for _, row in ledger.iterrows():
        lines.append(
            f"| {row['pair']} | {row['signal_date']} | {row['direction']} | "
            f"{float(row['target_weight_a']):.4f} / {float(row['target_weight_b']):.4f} | "
            f"{row['benchmark']} | {int(float(row['primary_checkpoint_sessions']))} sessions | "
            f"{row['paper_reference_status']} |"
        )
    lines += [
        "",
        "## Frozen evaluation rules",
        "",
        f"- Qualification: {PROTOCOL['qualification']}.",
        f"- Timing: {PROTOCOL['signal_timing']}.",
        f"- Paper reference: {PROTOCOL['paper_reference']}.",
        "- Checkpoints: 5, 20 (primary), and 60 completed sessions after the reference.",
        "- Cost scenario: 10 bps per notional dollar traded; hypothetical 3% annual short borrow.",
        "- Comparisons: flat cash and the declared sector ETF on matched dates.",
        "- Every qualifier is frozen; no winning pair may be chosen after outcomes.",
        "",
        "## Limitations",
        "",
        "- Yahoo adjusted closes approximate total return and are not executable quotes.",
        "- Bid/ask spreads, slippage, locates, recalls, margin and actual borrow are unobserved.",
        "- Current-universe screening has survivorship and point-in-time membership bias.",
        "- One qualifying event cannot establish calibration, significance, or alpha.",
        f"- Hash chain status: **{'valid' if verify_chain(ledger) else 'INVALID'}**.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scan", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--observed-on", default=date.today().isoformat())
    args = parser.parse_args()

    scan = json.loads(args.scan.read_text(encoding="utf-8"))
    existing = (
        pd.read_csv(args.ledger, keep_default_na=False, float_precision="round_trip")
        if args.ledger.exists() else pd.DataFrame()
    )
    if not existing.empty and not verify_chain(existing):
        raise ValueError("Existing candidate ledger hash chain is invalid")
    ledger = append_rows(existing, build_rows(scan, args.observed_on))
    if not verify_chain(ledger):
        raise ValueError("Candidate ledger hash chain failed after append")
    args.ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.to_csv(args.ledger, index=False, float_format="%.17g")
    args.report.write_text(render_report(ledger), encoding="utf-8")
    print(args.report.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
