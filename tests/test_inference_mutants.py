"""Pin the inference arithmetic that earlier tests left to reproduction scripts.

Each case fixes one calculation against a hand-built or independently coded reference.
"""
from collections import Counter
import unittest

import numpy as np
import pandas as pd

from scripts import fund_diagnostics as diagnostics
from scripts.check_estimates import compare
from scripts.fund_diagnostics import (
    Counterparties, decision_days_in_window, lag_placebo, lead_placebo, redemption_lots, slope_range,
)
from scripts.fund_snapshot import REDEMPTION, WALLETS, ZERO
from scripts.projections import Z95, fit_slopes, intervals

OTHER = "0x" + "2" * 40
MAPPED = WALLETS["grove"].lower()


def signed_panel(n=80, seed=7):
    dates = pd.bdate_range("2026-01-05", periods=n)
    rng = np.random.default_rng(seed)
    flow = rng.normal(0, 1, n)
    control = rng.normal(0, 1, n)
    outcome = 2 * np.maximum(flow, 0) - 3 * np.minimum(flow, 0) + 0.5 * control + rng.normal(0, 1, n)
    return dates, pd.DataFrame({"outcome": outcome, "flow": flow, "control": control}, index=dates)


class PointwiseIntervals(unittest.TestCase):
    def test_interval_is_symmetric_around_the_estimate_with_exact_z(self):
        # Scores whose column norms are exactly 3 and 4.
        (low, high) = intervals([10.0, -2.0], np.array([[3.0, 0.0], [0.0, 4.0]]))
        for row, (beta, se) in ((low, (10.0, 3.0)), (high, (-2.0, 4.0))):
            self.assertEqual(row["se"], se)
            self.assertAlmostEqual(row["pointwise95"][0], beta - Z95 * se, places=12)
            self.assertAlmostEqual(row["pointwise95"][1], beta + Z95 * se, places=12)
            self.assertAlmostEqual(row["estimate"] - row["pointwise95"][0], row["pointwise95"][1] - row["estimate"],
                                   places=12)
        with self.assertRaisesRegex(ValueError, "Nonpositive uncertainty"):
            intervals([1.0], np.zeros((2, 1)))


class DifferenceContrast(unittest.TestCase):
    def test_difference_estimate_and_se_use_the_one_minus_one_contrast(self):
        dates, data = signed_panel()
        for h in (0, 3):
            with self.subTest(h=h):
                result, scores = fit_slopes(data, dates, h, "split", "flow")
                coefficients = result["coefficients"]
                # Score columns: positive, negative, then positive minus negative.
                np.testing.assert_allclose(scores[:, 2], scores[:, 0] - scores[:, 1])
                self.assertAlmostEqual(coefficients["difference"]["estimate"],
                                       coefficients["positive"]["estimate"] - coefficients["negative"]["estimate"])
                # An independent direct-lag Bartlett sandwich with weights [1, -1] gives the same SE.
                compare(data, dates, h, "flow", result)
                se = [coefficients[name]["se"] for name in ("positive", "negative", "difference")]
                covariance = (scores[:, 0] @ scores[:, 1])
                self.assertAlmostEqual(se[2] ** 2, se[0] ** 2 + se[1] ** 2 - 2 * covariance, places=10)
                self.assertNotAlmostEqual(se[2] ** 2, se[0] ** 2 + se[1] ** 2 + 2 * covariance, places=3)


class CalendarChecks(unittest.TestCase):
    calendar = pd.bdate_range("2024-03-01", "2024-04-30")

    def test_treatment_window_covers_the_decision_day_and_five_following_weekdays(self):
        decision = pd.to_datetime(["2024-03-20"])
        flagged = decision_days_in_window(self.calendar, decision)
        expected = ["2024-03-20", "2024-03-21", "2024-03-22", "2024-03-25", "2024-03-26", "2024-03-27"]
        self.assertEqual(flagged[flagged].index.strftime("%Y-%m-%d").tolist(), expected)
        self.assertFalse(flagged["2024-03-19"] or flagged["2024-03-28"])

    def test_placebos_align_flow_at_t_plus_16_and_t_minus_10(self):
        flow = pd.Series(np.arange(len(self.calendar), dtype=float), index=self.calendar)
        rows = pd.DataFrame({"outcome": 0.0, "flow": -1.0}, index=self.calendar[20:40])
        lead = lead_placebo(rows, flow)
        np.testing.assert_array_equal(lead["flow"], np.arange(36, 56)[:len(lead)])
        self.assertEqual(lead.index[0], self.calendar[20])
        lag = lag_placebo(rows, flow)
        np.testing.assert_array_equal(lag["flow"], np.arange(10, 30))
        self.assertEqual(diagnostics.LEAD_PLACEBO_SHIFT, 16)
        self.assertEqual(diagnostics.LAG_PLACEBO_SHIFT, 10)

    def test_split_slope_range_reports_extreme_months(self):
        point = lambda est, low, high: {"estimate": est, "pointwise95": [low, high]}
        summary = slope_range({"2026-07": point(-50, -80, -20), "2026-08": point(-63, -188, 61),
                               "2026-09": point(-48, -72, -24)})
        self.assertEqual(summary, {
            "estimates": [-63, -48], "minimum_lower95": -188, "month_of_minimum_lower95": "2026-08",
            "maximum_upper95": 61, "month_of_maximum_upper95": "2026-08"})


class RedemptionLots(unittest.TestCase):
    @staticmethod
    def event(day, sender, receiver, value, index=0):
        return {"day": day, "block": int(day.replace("-", "")), "index": index,
                "from": sender, "to": receiver, "value": value}

    def test_partly_consumed_lot_is_debited_before_later_lots(self):
        rows = [
            self.event("2024-03-04", ZERO, MAPPED, 100), self.event("2024-03-04", ZERO, OTHER, 100, 1),
            self.event("2024-03-05", MAPPED, REDEMPTION, 100), self.event("2024-03-05", OTHER, REDEMPTION, 100, 1),
            self.event("2024-03-06", REDEMPTION, ZERO, 60), self.event("2024-03-07", REDEMPTION, ZERO, 100),
        ]
        debits = [[(origin["from"], amount) for origin, amount in lots]
                  for _, lots in redemption_lots(rows) if lots]
        self.assertEqual(debits, [[(MAPPED, 60)], [(MAPPED, 40), (OTHER, 60)]])

    def test_audit_records_the_longest_mapped_wait_and_overnight_burns(self):
        rows = [
            self.event("2024-03-04", ZERO, MAPPED, 100),
            self.event("2024-03-05", MAPPED, REDEMPTION, 100),
            self.event("2024-03-09", REDEMPTION, ZERO, 40),
            self.event("2024-03-12", REDEMPTION, ZERO, 60),
        ]
        grid = pd.bdate_range("2024-03-01", "2024-03-29")
        audit = Counterparties({"buidl": rows}, grid, pd.date_range("2024-03-01", "2024-03-29")).redemption["buidl"]
        self.assertEqual(audit["max_mapped_lag_calendar_days"], 7)
        self.assertEqual((audit["mapped_burned_raw"], audit["overnight_mapped_burned_raw"]), (100, 100))
        self.assertEqual(Counter({"burns": 2, "incoming_lots": 1}), Counter({k: audit[k] for k in ("burns", "incoming_lots")}))

    def test_largest_outflow_windows_rank_by_negative_flow_not_magnitude(self):
        calendar = pd.bdate_range("2024-03-01", "2024-03-29")
        rows = [self.event("2024-03-04", ZERO, OTHER, 10**9), self.event("2024-03-14", OTHER, ZERO, 4 * 10**8)]
        counterparties = Counterparties({"buidl": rows}, calendar, pd.date_range("2024-03-01", "2024-03-29"))
        frame = pd.DataFrame({"flow": counterparties.stocks[False].reindex(calendar).diff(5).sum(axis=1) / 1e15,
                              "outcome": 1.0}, index=calendar).dropna()
        outflow = counterparties.windows(frame, adjusted=False, outflows=True)
        self.assertLess(outflow[0]["flow_usd"], 0)
        self.assertEqual(outflow[0]["end"], "2024-03-14")
        self.assertEqual(counterparties.windows(frame, adjusted=False)[0]["end"], "2024-03-08")


if __name__ == "__main__":
    unittest.main()
