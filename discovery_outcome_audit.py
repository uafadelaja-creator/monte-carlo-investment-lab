"""Resolve frozen discovery candidates without revising their original forecast.

This module consumes the append-only qualification ledger and an independently
downloaded adjusted-price file. It records the next completed-session reference
and only those 5/20/60-session checkpoints that have actually matured. Prices are
research audit bars, not claimed fills, and no row creates a trading instruction.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

import exchange_calendars as xcals
import numpy as np
import pandas as pd

import discovery_candidate_audit as candidate_audit


OUTCOME_PROTOCOL = {
    "name": "daily-discovery-forward-outcome-calculation-v1",
    "qualification_protocol_sha256": candidate_audit.PROTOCOL_SHA256,
    "reference": "first completed adjusted-close session strictly after signal date",
    "checkpoints": [5, 20, 60],
    "checkpoint_counting": "N completed sessions strictly after the reference session",
    "gross_return": "frozen weight A times A return plus frozen weight B times B return",
    "turnover_cost": "10 bps on one gross dollar at entry and again at checkpoint exit",
    "borrow_cost": "3% APR times frozen short weight times calendar days divided by 365",
    "comparisons": "net candidate return versus flat cash and matched sector ETF return",
    "selection": "resolve every frozen qualification; never retain only winners",
}
OUTCOME_PROTOCOL_SHA256 = hashlib.sha256(
    json.dumps(OUTCOME_PROTOCOL, sort_keys=True, separators=(",", ":")).encode()
).hexdigest()

FLOAT_COLUMNS = {
    "weight_a", "weight_b", "reference_price_a", "reference_price_b",
    "reference_price_benchmark", "checkpoint_price_a", "checkpoint_price_b",
    "checkpoint_price_benchmark", "gross_return", "turnover_cost",
    "borrow_cost", "net_return", "benchmark_return",
}
INT_COLUMNS = {"sequence", "checkpoint_sessions", "beat_cash", "beat_benchmark"}
LEDGER_COLUMNS = [
    "sequence", "record_key", "record_type", "observed_on", "signal_date",
    "reference_date", "checkpoint_sessions", "checkpoint_date", "pair",
    "ticker_a", "ticker_b", "benchmark", "direction", "weight_a", "weight_b",
    "qualification_protocol_sha256", "outcome_protocol_sha256", "source_sha256",
    "source_path", "reference_price_a", "reference_price_b",
    "reference_price_benchmark", "checkpoint_price_a", "checkpoint_price_b",
    "checkpoint_price_benchmark", "gross_return", "turnover_cost", "borrow_cost",
    "net_return", "benchmark_return", "beat_cash", "beat_benchmark", "status",
    "previous_row_sha256", "row_sha256",
]


def _canonical(column: str, value: object) -> object:
    if value is None or value == "" or pd.isna(value):
        return ""
    if column in INT_COLUMNS:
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
        frame = pd.DataFrame(additions, columns=LEDGER_COLUMNS)
        ledger = frame if ledger.empty else pd.concat([ledger, frame], ignore_index=True)
    return ledger[LEDGER_COLUMNS]


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _source_details(manifest_path: Path, prices_path: Path) -> tuple[str, str]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    digest = manifest.get("file_sha256", {}).get("adjusted_close.csv", "")
    if not digest:
        raise ValueError("Price manifest lacks adjusted_close.csv SHA-256")
    actual = _sha256_file(prices_path)
    if actual != digest:
        raise ValueError("Adjusted-price SHA-256 does not match the manifest")
    return str(digest), str(prices_path)


def _aligned_prices(prices: pd.DataFrame, tickers: list[str]) -> pd.DataFrame:
    missing = sorted(set(tickers) - set(prices.columns))
    if missing:
        raise ValueError(f"Outcome prices missing required tickers: {missing}")
    aligned = prices[tickers].apply(pd.to_numeric, errors="coerce")
    if aligned.empty:
        raise ValueError("No complete candidate/benchmark price sessions")
    if not aligned.index.is_monotonic_increasing or aligned.index.has_duplicates:
        raise ValueError("Price dates must be unique and increasing")
    return aligned


def _scheduled_prices(aligned: pd.DataFrame, signal_date: pd.Timestamp) -> pd.DataFrame:
    """Index by exchange sessions, not by the rows that happened to download."""
    last_date = aligned.index[-1]
    if last_date <= signal_date:
        return aligned.iloc[:0]
    start = signal_date + pd.Timedelta(days=1)
    calendar = xcals.get_calendar("XNYS", start=signal_date, end=last_date + pd.Timedelta(days=7))
    dates = calendar.sessions_in_range(start, last_date)
    return aligned.reindex(dates)


def _require_prices(prices: pd.Series) -> None:
    if not np.isfinite(prices).all() or not (prices > 0).all():
        raise ValueError(f"Missing or invalid outcome prices on exchange session {prices.name.date()}")


def build_resolution_rows(
    qualifications: pd.DataFrame,
    prices: pd.DataFrame,
    observed_on: str,
    source_sha256: str,
    source_path: str,
) -> list[dict]:
    rows: list[dict] = []
    qualifications = qualifications[qualifications["record_type"] == "qualification"]
    for _, qualification in qualifications.iterrows():
        a = str(qualification["ticker_a"])
        b = str(qualification["ticker_b"])
        benchmark = str(qualification["benchmark"])
        aligned = _aligned_prices(prices, [a, b, benchmark])
        signal_date = pd.Timestamp(qualification["signal_date"])
        scheduled = _scheduled_prices(aligned, signal_date)
        if scheduled.empty:
            continue
        reference_date = scheduled.index[0]
        reference = scheduled.iloc[0]
        _require_prices(reference)
        common = {
            "observed_on": observed_on,
            "signal_date": signal_date.date().isoformat(),
            "reference_date": reference_date.date().isoformat(),
            "pair": qualification["pair"],
            "ticker_a": a,
            "ticker_b": b,
            "benchmark": benchmark,
            "direction": qualification["direction"],
            "weight_a": float(qualification["target_weight_a"]),
            "weight_b": float(qualification["target_weight_b"]),
            "qualification_protocol_sha256": qualification["protocol_sha256"],
            "outcome_protocol_sha256": OUTCOME_PROTOCOL_SHA256,
            "source_sha256": source_sha256,
            "source_path": source_path,
            "reference_price_a": float(reference[a]),
            "reference_price_b": float(reference[b]),
            "reference_price_benchmark": float(reference[benchmark]),
        }
        rows.append(
            {
                **common,
                "record_key": (
                    f"reference|{qualification['pair']}|{signal_date.date()}|"
                    f"{reference_date.date()}|{OUTCOME_PROTOCOL_SHA256}"
                ),
                "record_type": "reference",
                "status": "reference_resolved_daily_bar_not_fill",
            }
        )
        for sessions in OUTCOME_PROTOCOL["checkpoints"]:
            if sessions >= len(scheduled):
                continue
            checkpoint_date = scheduled.index[sessions]
            checkpoint = scheduled.iloc[sessions]
            _require_prices(checkpoint)
            weight_a = float(qualification["target_weight_a"])
            weight_b = float(qualification["target_weight_b"])
            gross = (
                weight_a * (float(checkpoint[a]) / float(reference[a]) - 1.0)
                + weight_b * (float(checkpoint[b]) / float(reference[b]) - 1.0)
            )
            turnover_cost = 2.0 * 10.0 / 10_000.0 * (abs(weight_a) + abs(weight_b))
            short_weight = abs(min(weight_a, 0.0)) + abs(min(weight_b, 0.0))
            calendar_days = (checkpoint_date - reference_date).days
            borrow_cost = short_weight * 0.03 * calendar_days / 365.0
            net = gross - turnover_cost - borrow_cost
            benchmark_return = (
                float(checkpoint[benchmark]) / float(reference[benchmark]) - 1.0
            )
            rows.append(
                {
                    **common,
                    "record_key": (
                        f"checkpoint|{qualification['pair']}|{signal_date.date()}|"
                        f"{sessions}|{checkpoint_date.date()}|{OUTCOME_PROTOCOL_SHA256}"
                    ),
                    "record_type": "checkpoint",
                    "checkpoint_sessions": sessions,
                    "checkpoint_date": checkpoint_date.date().isoformat(),
                    "checkpoint_price_a": float(checkpoint[a]),
                    "checkpoint_price_b": float(checkpoint[b]),
                    "checkpoint_price_benchmark": float(checkpoint[benchmark]),
                    "gross_return": gross,
                    "turnover_cost": turnover_cost,
                    "borrow_cost": borrow_cost,
                    "net_return": net,
                    "benchmark_return": benchmark_return,
                    "beat_cash": int(net > 0),
                    "beat_benchmark": int(net > benchmark_return),
                    "status": "checkpoint_resolved_daily_bars_not_fills",
                }
            )
    return rows


def render_report(ledger: pd.DataFrame) -> str:
    lines = [
        "# Discovery-candidate outcome audit",
        "",
        f"Outcome protocol: `{OUTCOME_PROTOCOL['name']}`",
        f"Outcome protocol SHA-256: `{OUTCOME_PROTOCOL_SHA256}`",
        "",
        "This ledger resolves every frozen discovery candidate mechanically. Daily",
        "adjusted closes are audit references, not asserted executable fills or alerts.",
        "",
        "| Pair | Signal | Reference | 5 sessions | 20 sessions | 60 sessions |",
        "|---|---|---|---|---|---|",
    ]
    group_keys = ["pair", "signal_date", "qualification_protocol_sha256"]
    for (pair, _, _), subset in ledger.groupby(group_keys, sort=False):
        reference = subset[subset["record_type"] == "reference"].iloc[-1]
        checkpoints = {
            int(float(row["checkpoint_sessions"])): row
            for _, row in subset[subset["record_type"] == "checkpoint"].iterrows()
        }
        cells = []
        for sessions in (5, 20, 60):
            row = checkpoints.get(sessions)
            cells.append(
                "pending" if row is None
                else (
                    f"{row['checkpoint_date']}: {float(row['net_return']):+.2%} net "
                    f"vs. {float(row['benchmark_return']):+.2%} {row['benchmark']}"
                )
            )
        lines.append(
            f"| {pair} | {reference['signal_date']} | {reference['reference_date']} | "
            f"{' | '.join(cells)} |"
        )
    lines += [
        "",
        "## Calculation policy",
        "",
        "- The reference is the first completed adjusted-close session after the signal.",
        "- Checkpoint N is exactly N completed sessions after that reference.",
        "- Exchange session dates come from XNYS; a missing endpoint cannot move a checkpoint.",
        "- Each checkpoint uses both adjusted endpoints from the same download. Earlier",
        "  reference rows retain their original values, even if the vendor revises history.",
        "- Net return deducts 10 bps at entry and exit plus 3% APR on short notional.",
        "- Comparisons use flat cash and the matched sector ETF over identical dates.",
        "- Every qualifier remains in the ledger whether it wins or loses.",
        "",
        "## Limitations",
        "",
        "- Adjusted closes approximate total return and are not trade-executable quotes.",
        "- Spreads, slippage, locates, recalls, margin and actual borrow are unobserved.",
        "- A pending or single completed event cannot establish calibration or alpha.",
        f"- Hash chain status: **{'valid' if verify_chain(ledger) else 'INVALID'}**.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qualifications", type=Path, required=True)
    parser.add_argument("--prices", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--observed-on", default=date.today().isoformat())
    args = parser.parse_args()

    qualifications = pd.read_csv(
        args.qualifications, keep_default_na=False, float_precision="round_trip"
    )
    if not candidate_audit.verify_chain(qualifications):
        raise ValueError("Qualification ledger hash chain is invalid")
    prices = pd.read_csv(args.prices, index_col=0, parse_dates=True)
    prices.index = pd.to_datetime(prices.index).tz_localize(None).normalize()
    source_sha256, source_path = _source_details(args.manifest, args.prices)
    existing = (
        pd.read_csv(args.ledger, keep_default_na=False, float_precision="round_trip")
        if args.ledger.exists() else pd.DataFrame()
    )
    if not existing.empty and not verify_chain(existing):
        raise ValueError("Existing outcome ledger hash chain is invalid")
    rows = build_resolution_rows(
        qualifications, prices, args.observed_on, source_sha256, source_path
    )
    ledger = append_rows(existing, rows)
    if not verify_chain(ledger):
        raise ValueError("Outcome ledger hash chain failed after append")
    args.ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.to_csv(args.ledger, index=False, float_format="%.17g")
    args.report.write_text(render_report(ledger), encoding="utf-8")
    print(args.report.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
