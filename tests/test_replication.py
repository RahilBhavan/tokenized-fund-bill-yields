import unittest

import numpy as np
import pandas as pd

from scripts.replicate import (
    ADDITIONAL_CHANGES, ADDITIONAL_LEVELS, PUBLIC_CHANGES, PUBLIC_LEVELS,
    baseline_gate, equation4, fit, granular_iv, hac_variance,
)


class StablecoinReplicationTest(unittest.TestCase):
    def test_gate_bounds_and_unavailable(self):
        self.assertEqual(baseline_gate()["reason"], "UNAVAILABLE")
        for estimate in (-1.42, -0.71, -0.355):
            self.assertEqual(baseline_gate(baseline_response_bp=estimate)["status"], "OPEN")
        for estimate in (-1.421, -0.354, 0.71):
            self.assertEqual(baseline_gate(baseline_response_bp=estimate)["reason"],
                             "EMPIRICAL_MISMATCH")

    def test_giv_uses_lagged_sizes_and_excludes_new_pairs(self):
        caps = np.array([10, 8, 6, 4, 2]) * 1e6
        growth_pp = np.array([4, 2, 1, -1, -4])
        data = pd.DataFrame([list(caps) + [0], list(caps * (1 + growth_pp / 100)) + [10e6]])
        giv, details = granular_iv(data)
        self.assertTrue(np.isnan(giv.iloc[0]))
        self.assertAlmostEqual(giv.iloc[1], (caps / caps.sum() - 0.2) @ growth_pp)
        self.assertEqual(details["pairs_ever_active"], 5)

    def test_giv_requires_five_pairs_and_winsorizes_outliers(self):
        caps = np.array([10, 8, 6, 4, 2]) * 1e6
        pp = np.array([50, 2, 1, -1, -4])
        data = pd.DataFrame([caps, caps * (1 + pp / 100), [1e6, 9e6, 7e6, 5e6, 3e6]])
        giv, _ = granular_iv(data.iloc[:2])
        median = np.median(pp)
        width = 8 * 1.4826 * np.median(np.abs(pp - median))
        self.assertAlmostEqual(giv.iloc[1], (caps / caps.sum() - 0.2) @ np.clip(pp, median-width, median+width))
        giv, _ = granular_iv(data)
        self.assertTrue(np.isnan(giv.iloc[2]))  # exactly $1M is inactive

    def test_leads_lags_units_and_full_controls(self):
        time = pd.bdate_range("2024-01-01", periods=12)
        series = np.arange(len(time)) * 0.1
        cols = set(PUBLIC_CHANGES + PUBLIC_LEVELS + ADDITIONAL_CHANGES + ADDITIONAL_LEVELS)
        frame = pd.DataFrame({col: series for col in cols}, index=time)
        frame = frame.assign(flow=series, giv5=series, auction=series, monetary_surprise=series)
        base = equation4(frame, 2, full=True)
        row = base.loc[time[5]]
        self.assertEqual(list(base.index), list(time[5:10]))
        self.assertAlmostEqual(row["outcome"], 30)
        self.assertAlmostEqual(row["lag_yield_change"], 0.4)
        self.assertAlmostEqual(row["forward_DGS6MO"], 0.3)
        self.assertAlmostEqual(row["change_mmf_aum"], 0.5)
        self.assertAlmostEqual(row["monetary_surprise"], 0.5)
        frame.loc[time[4], "DGS3MO"] = np.nan
        self.assertNotIn(time[5], equation4(frame, 2, full=True).index)

    def test_exact_identification_matches_direct_iv_matrix(self):
        rng = np.random.default_rng(172)
        c, z, error = rng.normal(size=(3, 100))
        flow = z + c + error
        y = -0.4 * flow + 2 * c + error
        dates = pd.bdate_range("2021-01-04", periods=len(y))
        data = pd.DataFrame({"outcome": y, "flow": flow, "giv5": z, "control": c}, index=dates)
        x = np.column_stack([np.ones(len(y)), c, flow])
        instruments = np.column_stack([np.ones(len(y)), c, z])
        expected = np.linalg.solve(instruments.T @ x, instruments.T @ y)[-1]
        result = fit(data, lags=2)
        self.assertAlmostEqual(result["response_bp_per_usd_bn"], expected)
        self.assertAlmostEqual(result["response_bp_per_3_5bn"], expected * 3.5)
        self.assertGreater(result["se_bp_per_3_5bn"], 0)

    def test_outcome_spanned_by_controls_is_reported_as_degenerate(self):
        rng = np.random.default_rng(43)
        lag, five_day, instrument, error = rng.normal(size=(4, 100))
        data = pd.DataFrame({
            "flow": instrument + error, "giv5": instrument,
            "outcome": 100 * (five_day - lag), "lag_yield_change": lag, "change_DGS3MO": five_day,
        }, index=pd.bdate_range("2021-01-04", periods=len(lag)))
        result = fit(data, lags=1)
        self.assertEqual(result["reason"], "OUTCOME_SPANNED_BY_CONTROLS")
        self.assertIsNone(result["response_bp_per_3_5bn"])
        self.assertIsNone(result["se_bp_per_3_5bn"])

    def test_bartlett_hac_lag_one(self):
        score = np.array([1.0, 2.0, -1.0, 3.0])
        self.assertAlmostEqual(hac_variance(score, 2, 1, 2), (15 - 3) / 4 * 2)


if __name__ == "__main__":
    unittest.main()
