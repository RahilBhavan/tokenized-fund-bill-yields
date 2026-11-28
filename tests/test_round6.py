"""Round-6 repair: single-month deletion counts, mint/burn-only series, audit fields, trim row and the pinned rebuild."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts import extend, fund_snapshot as funds, leave_out
from scripts.fund_diagnostics import slope_range
from scripts.snapshot import digest
from tests.test_fund import INVESTOR, dump, event

ROOT = Path(__file__).resolve().parents[1]
GROVE = funds.WALLETS["grove"].lower()
ANCHORAGE = funds.WALLETS["anchorage"].lower()
OTHER = "0x" + "2" * 40


def coefficient(estimate, low, high):
    return {"estimate": estimate, "pointwise95": [low, high]}


def synthetic_results(negative_by_month):
    by_month = {month: {"split": {"coefficients": {"negative": value}}} for month, value in negative_by_month.items()}
    day10 = {key: {"leave_one_month_out": {"by_month": by_month}} for _, key in leave_out.TREATMENTS}
    return {"samples": {"full": {"exploratory_day10": day10}, "2026": {"exploratory_day10": day10}}}


class SingleMonthDeletionCounts(unittest.TestCase):
    def test_counts_deletions_whose_interval_excludes_zero_on_either_side(self):
        results = synthetic_results({
            "2024-03": coefficient(-5, -9, -1),   # excludes zero below
            "2024-04": coefficient(1, -2, 4),     # includes zero
            "2024-05": coefficient(5, 0.1, 9),    # excludes zero above
            "2024-06": coefficient(0, -1, 0),     # touches zero: included
            "2024-07": coefficient(0, 0, 1),      # touches zero: included
        })
        total, kept, months = leave_out.deletion_counts(results)["full", "net_mapped_reserve"]
        self.assertEqual((total, kept, months), (5, 2, ["2024-03", "2024-05"]))

    def test_committed_evidence_has_one_of_33_deletions_that_leaves_zero_behind(self):
        results = json.loads((ROOT / "evidence/fund-results.json").read_text())
        counts = leave_out.deletion_counts(results)
        self.assertEqual(counts["full", "net_mapped_reserve"], (33, 1, ["2025-10"]))
        self.assertEqual(counts["full", "primary"][:2], (33, 33))
        self.assertEqual(counts["2026", "net_mapped_reserve"][:2], (11, 10))
        self.assertEqual(counts["2026", "primary"][:2], (11, 11))
        # The full-sample adjusted interval includes zero before any deletion; only this deletion excludes it.
        full = results["samples"]["full"]["exploratory_day10"]["net_mapped_reserve"]["leave_one_month_out"]
        low, high = full["month_dependence"]["2025-10"]["outflow_per_100m"]["all_months"]["pointwise95"]
        self.assertTrue(low < 0 < high)
        with (ROOT / "evidence/buidl-ethereum-daily.csv").open() as handle:
            printed = "\n".join(leave_out.lines(results, list(csv.DictReader(handle))))
        self.assertIn("full sample, adjusted for mapped reserves 1 of 33 deletions: 2025-10", printed)
        self.assertIn("full sample, adjusted, mint/burn only", printed)

    def test_mint_burn_only_sensitivity_is_stored_and_printed(self):
        results = json.loads((ROOT / "evidence/fund-results.json").read_text())
        for sample, expected in (("full", ("+1.53 [+0.09, +2.98]", "+1.50 [+0.05, +2.94]")),
                                 ("2026", ("+4.88 [+1.85, +7.90]", "+6.35 [-6.12, +18.81]"))):
            month = "2025-10" if sample == "full" else "2026-08"
            row = results["samples"][sample]["exploratory_day10"]["mint_burn_mapped_only"][
                "leave_one_month_out"]["month_dependence"][month]["outflow_per_100m"]
            self.assertEqual((leave_out.interval(row["all_months"]), leave_out.interval(row["left_out"])), expected)
        counts = leave_out.deletion_counts(results)
        self.assertEqual(counts["full", "mint_burn_mapped_only"][:2], (33, 26))


class TrimRule(unittest.TestCase):
    def test_cutoff_keeps_rows_equal_to_it_and_drops_larger_magnitudes_of_either_sign(self):
        frame = pd.DataFrame({"flow": [0.5, -0.5, 0.2, -0.51, 0.51, 0.0], "outcome": range(6)})
        kept = extend.within_cutoff(frame, 0.5)
        self.assertEqual(kept["flow"].tolist(), [0.5, -0.5, 0.2, 0.0])
        self.assertEqual(len(extend.within_cutoff(frame, np.inf)), 6)


class SlopeRangeLabels(unittest.TestCase):
    def test_extreme_bounds_name_their_own_months_and_estimates_span_the_range(self):
        by_month = {"2024-03": coefficient(2.0, -9.0, 5.0), "2024-04": coefficient(-4.0, -3.0, 8.0),
                    "2024-05": coefficient(7.0, -1.0, 12.0), "2024-06": coefficient(0.5, -6.0, 1.0)}
        summary = slope_range(by_month)
        self.assertEqual(summary["estimates"], [-4.0, 7.0])
        self.assertEqual((summary["minimum_lower95"], summary["month_of_minimum_lower95"]), (-9.0, "2024-03"))
        self.assertEqual((summary["maximum_upper95"], summary["month_of_maximum_upper95"]), (12.0, "2024-05"))


def hand_archive():
    unit = 10**12  # $1M in raw six-decimal units
    return {
        "buidl": [
            event("2024-03-04", funds.ZERO, GROVE, 6 * unit), event("2024-03-04", funds.ZERO, INVESTOR, 9 * unit, index=1),
            event("2024-03-05", GROVE, funds.REDEMPTION, 6 * unit, index=4),
            event("2024-03-05", INVESTOR, funds.REDEMPTION, 9 * unit, index=8),
            event("2024-03-05", funds.REDEMPTION, funds.ZERO, 10 * unit, index=11),
            event("2024-03-06", funds.REDEMPTION, funds.ZERO, 5 * unit),
            # An unmapped holder mints, then moves everything into a mapped wallet: no mint or burn follows.
            event("2024-03-11", funds.ZERO, OTHER, 4 * unit),
            event("2024-03-12", OTHER, ANCHORAGE, 4 * unit),
            event("2026-05-04", funds.ZERO, GROVE, 2 * unit),
            event("2026-05-05", funds.ZERO, INVESTOR, 3 * unit),
        ],
        "buidl_i": [event("2024-03-06", funds.ZERO, INVESTOR, 3 * unit), event("2024-03-07", INVESTOR, funds.ZERO, 3 * unit)],
    }


def read_hand_archive():
    with TemporaryDirectory() as root:
        raw = Path(root)
        dump(raw / "transfers.json", hand_archive())
        pin = raw / "pin.json"
        dump(pin, {"history_sha256": digest(raw / "transfers.json"), "tokens": funds.TOKENS})
        with patch.object(extend, "FUND_RECEIPT", pin):
            return extend.read_funds(raw)


class HandBuiltAuditFields(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.flows, cls.coverage, _, cls.daily_csv = read_hand_archive()

    def test_nber_coverage_share_uses_the_may_4_close_and_the_15_6_billion_universe(self):
        self.assertEqual(self.coverage["nber_may_4_sector_reference_usd"], 15.6e9)
        self.assertAlmostEqual(self.coverage["nber_may_4_share"], 6e6 / 15.6e9, places=15)  # not May 5's 9M
        self.assertEqual(self.coverage["ecb_dec_31_buidl_reference_eur"], 1.481e9)
        day = self.coverage["selected_day_assets_usd"]["2026-05-04"]
        self.assertEqual(day["mapped_wallets"], 6e6)
        self.assertEqual(day["mapped_wallets_share"], 1.0)

    def test_ambiguous_mapped_closing_days_count_only_days_with_a_positive_allocation_range(self):
        audit = self.coverage["redemption_lot_audit"]
        # March 5 closes with 5M in custody: the mapped part is anywhere from 0 to 5M. March 6 is exact.
        self.assertEqual(audit["ambiguous_mapped_closing_days"], 1)
        self.assertEqual(audit["peak_mapped_closing_allocation_range_usd"], 5e6)

    def test_mint_burn_only_series_ignores_transfers_into_mapped_wallets(self):
        day = pd.Timestamp("2024-03-12")
        # Five weekdays earlier (March 5) 5M is outstanding; on March 12 4M is, all held by Anchorage.
        self.assertAlmostEqual(self.flows.at[day, "gross"], -1e-3, places=12)
        self.assertAlmostEqual(self.flows.at[day, "mint_burn_mapped_only"], -1e-3, places=12)
        self.assertAlmostEqual(self.flows.at[day, "net_mapped_reserve"], -5e-3, places=12)

    def test_mint_burn_only_removes_mints_to_mapped_wallets(self):
        # Grove mints 2M on May 4 2026; that mint is a mapped reserve flow, so the series excludes it.
        day = pd.Timestamp("2026-05-04")
        self.assertAlmostEqual(self.flows.at[day, "gross"], 2e-3, places=12)
        self.assertAlmostEqual(self.flows.at[day, "mint_burn_mapped_only"], 0.0, places=12)


class PinnedRebuild(unittest.TestCase):
    def assert_same(self, rebuilt, committed, path="$"):
        """Exact for structure, strings and integers; relative 1e-9 for floats (BLAS thread order moves the last digits)."""
        if isinstance(committed, dict):
            self.assertEqual(sorted(rebuilt), sorted(committed), path)
            for key in committed:
                self.assert_same(rebuilt[key], committed[key], f"{path}.{key}")
        elif isinstance(committed, list):
            self.assertEqual(len(rebuilt), len(committed), path)
            for index, (left, right) in enumerate(zip(rebuilt, committed)):
                self.assert_same(left, right, f"{path}[{index}]")
        elif isinstance(committed, float):
            self.assertIsInstance(rebuilt, float, path)
            self.assertAlmostEqual(rebuilt, committed, delta=1e-9 * max(1.0, abs(committed)), msg=path)
        else:
            self.assertEqual(rebuilt, committed, path)

    @unittest.skipUnless((ROOT / "data/funds/transfers.json").is_file() and (ROOT / "data/funds/macro/receipt.json").is_file(),
                         "pinned provider data/ is not present (git-ignored); fetch it with scripts.fund_snapshot to run the golden rebuild")
    def test_offline_rebuild_from_pinned_data_matches_committed_evidence(self):
        with TemporaryDirectory() as root:
            daily = Path(root) / "daily.csv"
            rebuilt = json.loads(json.dumps(extend.fund_analysis(ROOT / "data/funds", daily), allow_nan=False))
            self.assertEqual(daily.read_bytes(), (ROOT / "evidence/buidl-ethereum-daily.csv").read_bytes())
            self.assert_same(rebuilt, json.loads((ROOT / "evidence/fund-results.json").read_text()))


if __name__ == "__main__":
    unittest.main()
