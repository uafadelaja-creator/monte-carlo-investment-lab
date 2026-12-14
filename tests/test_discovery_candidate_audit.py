import tempfile
import unittest
from pathlib import Path

import pandas as pd

import discovery_candidate_audit as audit


class DiscoveryCandidateAuditTests(unittest.TestCase):
    def _scan(self, status="research_candidate"):
        return {
            "as_of": "2026-12-11",
            "input_provenance": {
                "path": "snapshot.csv.gz",
                "sha256_uncompressed_csv": "source-hash",
            },
            "pairs": [
                {
                    "pair": "SO/XEL", "industry": "Utilities", "status": status,
                    "correlation": 0.7529458890055774,
                    "z": 4.052853466139417,
                    "p": 0.00010144640862485245,
                    "q": 0.011514167378920753,
                    "beta": 1.0253068700224328,
                    "beta_drift_pct": 4.549668610179137,
                    "gates": {
                        "cointegration": True, "correlation": True,
                        "deviation": True, "fdr": True, "beta_stable": True,
                    },
                }
            ],
        }

    def test_freezes_full_precision_direction_and_protocol(self):
        rows = audit.build_rows(self._scan(), "2026-12-13")
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["direction"], "SHORT_A_LONG_B")
        self.assertEqual(row["benchmark"], "XLU")
        self.assertAlmostEqual(abs(row["target_weight_a"]) + abs(row["target_weight_b"]), 1)
        self.assertEqual(row["zscore"], 4.052853466139417)
        self.assertEqual(row["protocol_sha256"], audit.PROTOCOL_SHA256)

    def test_noncandidate_is_not_frozen(self):
        self.assertEqual(audit.build_rows(self._scan("preliminary_watch"), "2026-12-13"), [])

    def test_declared_discovery_industries_have_explicit_benchmarks(self):
        industries = {
            "Airlines", "Banks", "Consumer staples", "Defense", "Energy",
            "Fintech", "Payments", "Retail", "Semiconductors", "Software",
            "Utilities",
        }
        self.assertTrue(industries.issubset(audit.SECTOR_BENCHMARKS))

    def test_append_is_idempotent_and_chain_detects_mutation(self):
        rows = audit.build_rows(self._scan(), "2026-12-13")
        ledger = audit.append_rows(pd.DataFrame(), rows)
        ledger = audit.append_rows(ledger, rows)
        self.assertEqual(len(ledger), 1)
        self.assertTrue(audit.verify_chain(ledger))
        changed = ledger.copy()
        changed.loc[0, "zscore"] = 1.0
        self.assertFalse(audit.verify_chain(changed))

    def test_csv_roundtrip_and_report(self):
        ledger = audit.append_rows(
            pd.DataFrame(), audit.build_rows(self._scan(), "2026-12-13")
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.csv"
            ledger.to_csv(path, index=False, float_format="%.17g")
            loaded = pd.read_csv(
                path, keep_default_na=False, float_precision="round_trip"
            )
        self.assertTrue(audit.verify_chain(loaded))
        report = audit.render_report(loaded)
        self.assertIn("SO/XEL", report)
        self.assertIn("20 sessions", report)
        self.assertIn("does not create an order or trade alert", report)


if __name__ == "__main__":
    unittest.main()
