import tempfile
import unittest
import json
from pathlib import Path

import pandas as pd

import discovery_candidate_audit as candidate_audit
import discovery_outcome_audit as outcome


class DiscoveryOutcomeAuditTests(unittest.TestCase):
    def _qualification(self):
        row = {
            "record_key": "qualification|SO/XEL|2026-12-11|test",
            "record_type": "qualification",
            "observed_on": "2026-12-13",
            "signal_date": "2026-12-11",
            "pair": "SO/XEL",
            "ticker_a": "SO",
            "ticker_b": "XEL",
            "industry": "Utilities",
            "benchmark": "XLU",
            "protocol_sha256": candidate_audit.PROTOCOL_SHA256,
            "direction": "SHORT_A_LONG_B",
            "target_weight_a": -0.4,
            "target_weight_b": 0.6,
        }
        return candidate_audit.append_rows(pd.DataFrame(), [row])

    def _prices(self, sessions=8):
        dates = pd.bdate_range("2026-12-11", periods=sessions)
        return pd.DataFrame(
            {
                "SO": [100 + i for i in range(sessions)],
                "XEL": [100 + 2 * i for i in range(sessions)],
                "XLU": [100 + 0.5 * i for i in range(sessions)],
            },
            index=dates,
        )

    def test_reference_resolves_before_checkpoint(self):
        rows = outcome.build_resolution_rows(
            self._qualification(), self._prices(6), "2026-12-20", "hash", "prices.csv"
        )
        self.assertEqual([row["record_type"] for row in rows], ["reference"])
        self.assertEqual(rows[0]["reference_date"], "2026-12-14")

    def test_checkpoint_uses_exact_session_offset_and_costs(self):
        rows = outcome.build_resolution_rows(
            self._qualification(), self._prices(7), "2026-12-21", "hash", "prices.csv"
        )
        self.assertEqual([row["record_type"] for row in rows], ["reference", "checkpoint"])
        checkpoint = rows[1]
        self.assertEqual(checkpoint["checkpoint_sessions"], 5)
        self.assertEqual(checkpoint["checkpoint_date"], "2026-12-21")
        expected_gross = -0.4 * (106 / 101 - 1) + 0.6 * (112 / 102 - 1)
        expected_borrow = 0.4 * 0.03 * 7 / 365
        self.assertAlmostEqual(checkpoint["gross_return"], expected_gross)
        self.assertAlmostEqual(checkpoint["turnover_cost"], 0.002)
        self.assertAlmostEqual(checkpoint["borrow_cost"], expected_borrow)
        self.assertAlmostEqual(
            checkpoint["net_return"], expected_gross - 0.002 - expected_borrow
        )

    def test_append_roundtrip_idempotency_and_mutation_detection(self):
        rows = outcome.build_resolution_rows(
            self._qualification(), self._prices(7), "2026-12-21", "hash", "prices.csv"
        )
        ledger = outcome.append_rows(pd.DataFrame(), rows)
        ledger = outcome.append_rows(ledger, rows)
        self.assertEqual(len(ledger), 2)
        self.assertTrue(outcome.verify_chain(ledger))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.csv"
            ledger.to_csv(path, index=False, float_format="%.17g")
            loaded = pd.read_csv(
                path, keep_default_na=False, float_precision="round_trip"
            )
        self.assertTrue(outcome.verify_chain(loaded))
        loaded.loc[1, "net_return"] = 99
        self.assertFalse(outcome.verify_chain(loaded))

    def test_missing_benchmark_stops_resolution(self):
        with self.assertRaisesRegex(ValueError, "XLU"):
            outcome.build_resolution_rows(
                self._qualification(), self._prices().drop(columns="XLU"),
                "2026-12-20", "hash", "prices.csv"
            )

    def test_missing_reference_session_is_not_moved(self):
        prices = self._prices().drop(pd.Timestamp("2026-12-14"))
        with self.assertRaisesRegex(ValueError, "2026-12-14"):
            outcome.build_resolution_rows(
                self._qualification(), prices, "2026-12-22", "hash", "prices.csv"
            )

    def test_missing_checkpoint_price_is_not_moved(self):
        prices = self._prices()
        prices.loc["2026-12-21", "XLU"] = float("nan")
        with self.assertRaisesRegex(ValueError, "2026-12-21"):
            outcome.build_resolution_rows(
                self._qualification(), prices, "2026-12-22", "hash", "prices.csv"
            )

    def test_holiday_and_missing_intermediate_row_do_not_shift_checkpoint(self):
        qualification = self._qualification()
        qualification.loc[0, "signal_date"] = "2026-12-18"
        dates = pd.to_datetime([
            "2026-12-18", "2026-12-21", "2026-12-22", "2026-12-24",
            "2026-12-28", "2026-12-29",
        ])
        prices = pd.DataFrame(100.0, index=dates, columns=["SO", "XEL", "XLU"])
        rows = outcome.build_resolution_rows(
            qualification, prices, "2026-12-30", "hash", "prices.csv"
        )
        self.assertEqual(rows[0]["reference_date"], "2026-12-21")
        self.assertEqual(rows[1]["checkpoint_date"], "2026-12-29")

    def test_revised_benchmark_uses_matched_vintage_without_editing_reference(self):
        earlier = outcome.build_resolution_rows(
            self._qualification(), self._prices(6), "2026-12-20", "old", "old.csv"
        )
        revised = self._prices(7)
        revised["XLU"] *= 0.9
        later = outcome.build_resolution_rows(
            self._qualification(), revised, "2026-12-21", "new", "new.csv"
        )
        old_ledger = outcome.append_rows(pd.DataFrame(), earlier)
        ledger = outcome.append_rows(old_ledger, later)
        self.assertEqual(ledger.iloc[0]["row_sha256"], old_ledger.iloc[0]["row_sha256"])
        self.assertNotEqual(ledger.iloc[1]["reference_price_benchmark"], ledger.iloc[0]["reference_price_benchmark"])
        self.assertAlmostEqual(ledger.iloc[1]["benchmark_return"], 103 / 100.5 - 1)
        self.assertTrue(outcome.verify_chain(ledger))

    def test_manifest_hash_mismatch_stops_resolution(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            prices = root / "adjusted_close.csv"
            prices.write_text("Date,SO,XEL,XLU\n2026-12-14,1,1,1\n", encoding="utf-8")
            manifest = root / "download_manifest.json"
            manifest.write_text(
                json.dumps({"file_sha256": {"adjusted_close.csv": "not-the-hash"}}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "does not match"):
                outcome._source_details(manifest, prices)


if __name__ == "__main__":
    unittest.main()
