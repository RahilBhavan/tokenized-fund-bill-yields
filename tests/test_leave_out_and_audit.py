"""Leave-out summaries, reported audit fields and the p-value formula, pinned against hand calculations."""
import json
from math import erfc, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts import extend, fund_snapshot as funds, leave_out
from scripts.fund_diagnostics import Counterparties, day10_checks, month_dependence, per_100m_outflow
from scripts.projections import fit_slopes, intervals, signed
from scripts.snapshot import digest

GROVE = funds.WALLETS["grove"].lower()
INVESTOR = "0x" + "1" * 40
OTHER = "0x" + "2" * 40
ROOT = Path(__file__).resolve().parents[1]


def row(day, sender, receiver, value, index=0):
    return {"day": day, "block": int(day.replace("-", "")), "index": index,
            "from": sender, "to": receiver, "value": value}


def coefficient(estimate, low, high):
    return {"estimate": estimate, "pointwise95": [low, high]}


class PValueAndFitLabels(unittest.TestCase):
    def test_p_value_is_the_two_sided_normal_tail_of_the_t_statistic(self):
        rows = intervals([1.0, -1.0, 0.0, 2.5], np.diag([1.0, 1.0, 1.0, 1.0]))
        self.assertAlmostEqual(rows[0]["p"], 0.3173105078629141, places=12)
        self.assertAlmostEqual(rows[1]["p"], rows[0]["p"], places=12)
        self.assertEqual(rows[2]["p"], 1.0)
        self.assertAlmostEqual(rows[3]["p"], erfc(2.5 / sqrt(2)), places=15)
        self.assertAlmostEqual(rows[3]["p"], 0.012419330651552318, places=12)
        scaled = intervals([3.0], np.array([[2.0]]))[0]
        self.assertAlmostEqual(scaled["p"], erfc(1.5 / sqrt(2)), places=15)
        self.assertAlmostEqual(scaled["mde80"], 2.8015 * 2.0, places=3)

    def test_flow_sd_uses_the_sample_denominator_and_hac_lags_are_horizon_plus_one(self):
        dates = pd.bdate_range("2026-01-05", periods=60)
        rng = np.random.default_rng(3)
        data = pd.DataFrame({"outcome": rng.normal(size=60), "flow": rng.normal(size=60),
                             "control": rng.normal(size=60)}, index=dates)
        for h in (0, 4, 10):
            result, _ = fit_slopes(data, dates, h, "split", "flow")
            self.assertEqual(result["hac_lags"], h + 1)
            self.assertAlmostEqual(result["flow_sd"], float(np.std(data["flow"], ddof=1)), places=12)
            self.assertNotAlmostEqual(result["flow_sd"], float(np.std(data["flow"], ddof=0)), places=6)
            self.assertEqual((result["positive_rows"], result["negative_rows"], result["zero_rows"]),
                             (int((data["flow"] > 0).sum()), int((data["flow"] < 0).sum()), 0))

    def test_signed_splits_exactly_at_zero(self):
        np.testing.assert_array_equal(signed(np.array([2.0, -3.0, 0.0, 1e-9, -1e-9])),
                                      np.array([[2.0, 0.0], [0.0, -3.0], [0.0, 0.0], [1e-9, 0.0], [0.0, -1e-9]]))


class FixedBWidth(unittest.TestCase):
    def test_fixed_b_uses_the_hac_lag_count_plus_one_over_rows(self):
        dates = pd.bdate_range("2026-01-05", periods=90)
        rng = np.random.default_rng(11)
        flow = pd.Series(rng.normal(size=90), index=dates)
        rows = pd.DataFrame({"outcome": rng.normal(size=90), "flow": flow, "control": rng.normal(size=90)}, index=dates)
        checks = day10_checks(rows, flow, dates)
        for model in ("split", "linear"):
            entry = checks["fixed_b_bartlett"][model]
            self.assertAlmostEqual(entry["b"], 12 / 90, places=12)
            self.assertAlmostEqual(entry["critical"], 1.96 + 2.9694 * entry["b"] + 0.4160 * entry["b"] ** 2
                                   - 0.5324 * entry["b"] ** 3, places=3)
        self.assertEqual(sorted(checks["leave_one_month_out"]["month_dependence"]), [])


class LeaveOutSummary(unittest.TestCase):
    def test_outflow_conversion_flips_sign_and_interval_and_scales_to_100m(self):
        converted = per_100m_outflow(coefficient(-15.0, -30.0, -1.0))
        self.assertEqual(converted, {"estimate": 1.5, "pointwise95": [0.1, 3.0]})

    def test_month_dependence_pairs_all_months_with_the_left_out_month(self):
        base = {"split": {"coefficients": {"positive": coefficient(5, 1, 9), "negative": coefficient(1, -2, 4)}}}
        left = {"2025-10": {"split": {"coefficients": {"positive": coefficient(8, 3, 13),
                                                         "negative": coefficient(-15, -30, -1)}}}}
        summary = month_dependence(base, left)
        self.assertEqual(list(summary), ["2025-10"])
        self.assertEqual(summary["2025-10"]["negative"], {"all_months": coefficient(1, -2, 4),
                                                           "left_out": coefficient(-15, -30, -1)})
        self.assertEqual(summary["2025-10"]["positive"]["left_out"], coefficient(8, 3, 13))
        self.assertEqual(summary["2025-10"]["outflow_per_100m"]["all_months"], {"estimate": -0.1, "pointwise95": [-0.4, 0.2]})
        self.assertEqual(summary["2025-10"]["outflow_per_100m"]["left_out"], {"estimate": 1.5, "pointwise95": [0.1, 3.0]})

    def test_committed_evidence_prints_the_numbers_the_prose_cites(self):
        results = json.loads((ROOT / "evidence/fund-results.json").read_text())
        import csv
        with (ROOT / "evidence/buidl-ethereum-daily.csv").open() as handle:
            printed = "\n".join(leave_out.lines(results, list(csv.DictReader(handle))))
        for text in ("-0.07 [-0.34, +0.20]", "+1.56 [+0.10, +3.01]", "+0.66 [+0.34, +0.97]", "+0.99 [+0.21, +1.77]",
                     "+5.97 [+3.87, +8.07]", "+4.88 [+1.85, +7.90]", "+6.35 [-6.12, +18.81]",
                     "2025-10-17, -1,799.0 $M", "gross supply change +0.0 $M", "Anchorage balance change +1,799.1 $M"):
            self.assertIn(text, printed)

    def test_integration_result_stores_both_dependence_months(self):
        results = json.loads((ROOT / "evidence/fund-results.json").read_text())
        full = results["samples"]["full"]["exploratory_day10"]["net_mapped_reserve"]["leave_one_month_out"]
        self.assertEqual(sorted(full["month_dependence"]), ["2025-10", "2026-08"])
        self.assertAlmostEqual(full["month_dependence"]["2025-10"]["negative"]["left_out"]["estimate"],
                               full["by_month"]["2025-10"]["split"]["coefficients"]["negative"]["estimate"])


class CounterpartyWindowStart(unittest.TestCase):
    def test_window_counts_changes_after_the_start_close_through_the_end(self):
        calendar = pd.bdate_range("2024-03-01", "2024-03-29")
        days = pd.date_range("2024-03-01", "2024-03-29")
        rows = [row("2024-03-04", funds.ZERO, INVESTOR, 10**9),
                row("2024-03-07", funds.ZERO, OTHER, 3 * 10**8),   # on the start close: excluded
                row("2024-03-08", funds.ZERO, OTHER, 2 * 10**8, 1),  # first included day
                row("2024-03-14", INVESTOR, funds.ZERO, 9 * 10**8)]
        counterparties = Counterparties({"buidl": rows}, calendar, days)
        flow = counterparties.stocks[False].reindex(calendar).diff(5).sum(axis=1) / 1e15
        frame = pd.DataFrame({"flow": flow, "outcome": 1.0}, index=calendar).dropna()
        window = next(item for item in counterparties.windows(frame, adjusted=False, outflows=True)
                      if item["end"] == "2024-03-14")
        self.assertEqual((window["start_exclusive"], window["end"]), ("2024-03-07", "2024-03-14"))
        amounts = {c["address"]: c["flow_usd"] for c in window["counterparties"]}
        self.assertEqual(amounts, {OTHER: 2 * 10**8 / 1e6, INVESTOR: -9 * 10**8 / 1e6})
        self.assertAlmostEqual(window["flow_usd"], -7 * 10**8 / 1e6)


class ReportedAuditFields(unittest.TestCase):
    def test_hand_built_archive_reports_exact_audit_counts_and_transfer_date_series(self):
        events = {
            "buidl": [row("2024-03-04", funds.ZERO, GROVE, 5 * 10**12), row("2024-03-04", funds.ZERO, INVESTOR, 4 * 10**12, 1),
                      row("2024-03-05", GROVE, funds.REDEMPTION, 2 * 10**12), row("2024-03-08", funds.REDEMPTION, funds.ZERO, 2 * 10**12),
                      row("2024-03-12", INVESTOR, funds.REDEMPTION, 10**12), row("2024-03-14", funds.REDEMPTION, funds.ZERO, 10**12),
                      row("2024-03-18", GROVE, funds.ZERO, 3 * 10**12), row("2024-03-18", INVESTOR, funds.ZERO, 2 * 10**12, 1)],
            "buidl_i": [row("2024-03-06", funds.ZERO, INVESTOR, 3 * 10**12), row("2024-03-07", INVESTOR, funds.ZERO, 3 * 10**12)],
        }
        with TemporaryDirectory() as root:
            raw = Path(root)
            (raw / "transfers.json").write_text(json.dumps(events))
            pin = raw / "pin.json"
            pin.write_text(json.dumps({"history_sha256": digest(raw / "transfers.json"), "tokens": funds.TOKENS}))
            with patch.object(extend, "FUND_RECEIPT", pin):
                flows, coverage, _, csv_text = extend.read_funds(raw)
            daily = pd.read_csv(pd.io.common.StringIO(csv_text), index_col="date", parse_dates=True)
        # Supply is exactly $1M from 2024-03-18, so only 2024-03-04 to 2024-03-15 count as active.
        self.assertEqual(coverage["active_weekdays"], 10)
        # Mapped inventory sits in redemption custody at the closes of March 5, 6 and 7 only.
        self.assertEqual(coverage["redemption_lot_audit"]["mapped_positive_closing_days"], 3)
        self.assertEqual(coverage["redemption_lot_audit"]["peak_mapped_closing_usd"], 2e6)
        # The transfer-date treatment removes all redemption custody, mapped or not.
        expected = (daily["gross_supply_usd"] - daily["mapped_wallets_usd"] - daily["redemption_wallet_usd"]
                    ).reindex(extend.FUND_GRID).diff(5) / 1e9
        np.testing.assert_allclose(flows["redemption_transfer_date"].dropna(), expected.dropna(), atol=1e-9)
        self.assertGreater(abs(flows.at[pd.Timestamp("2024-03-13"), "redemption_transfer_date"]
                               - flows.at[pd.Timestamp("2024-03-13"), "net_mapped_reserve"]), 5e-4)
        own = (daily["gross_supply_usd"] - daily["mapped_wallets_usd"] - daily["mapped_redemption_fifo_usd"]
               ).reindex(extend.FUND_GRID).diff(5) / 1e9
        np.testing.assert_allclose(flows["net_mapped_reserve"].dropna(), own.dropna(), atol=1e-9)


if __name__ == "__main__":
    unittest.main()
