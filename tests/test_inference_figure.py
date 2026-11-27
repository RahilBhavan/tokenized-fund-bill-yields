"""Check joint inference and chart input geometry against known references."""
from statistics import NormalDist
import unittest

import numpy as np
import pandas as pd

from scripts.figure import ordered, fund_arrays
from scripts.projections import ar_profile_equal, ar_quadratic, ar_values, signed, simultaneous


class JointInference(unittest.TestCase):
    def test_sup_t_single_and_perfectly_correlated_match_normal(self):
        basis = np.eye(2)
        outputs = []
        for directions in ([basis[0]], [basis[0], -basis[0]]):
            path = [{"coefficients": {"flow": {"se": 1., "estimate": 0.}}} for _ in directions]
            simultaneous(path, [col[:, None] for col in directions], draws=50000)
            outputs.append(path[0]["coefficients"]["flow"]["sup_t_critical"])
        self.assertEqual(*outputs)
        self.assertAlmostEqual(outputs[0], NormalDist().inv_cdf(.975), delta=.025)

    def test_sup_t_independent_matches_sidak(self):
        path = [{"coefficients": {"flow": {"se": 1., "estimate": 0.}}} for _ in range(4)]
        simultaneous(path, [col[:, None] for col in np.eye(4)], draws=50000)
        expected = NormalDist().inv_cdf((1 + .95**.25) / 2)
        for row in path:
            point = row["coefficients"]["flow"]
            self.assertAlmostEqual(point["sup_t_critical"], expected, delta=.025)
            np.testing.assert_allclose(point["simultaneous95"], [-point["sup_t_critical"], point["sup_t_critical"]])

    def test_ar_equality_profile_matches_brute_force_and_tail(self):
        rng = np.random.default_rng(2026)
        days = pd.bdate_range("2026-01-01", periods=160)
        z = signed(rng.normal(size=len(days)))
        x = signed(z.sum(axis=1) + rng.normal(scale=.4, size=len(days)))
        y = x @ [2, 5] + rng.normal(size=len(days))
        moment, gram = ar_quadratic(y, x, z, days, np.arange(len(days)), 4, 3)
        slopes = np.linspace(-20, 20, 40001)
        grid = np.column_stack([np.ones(len(slopes)), slopes, slopes])
        tail = ar_values(np.array([[0, 1, 1]]), moment, gram)[0]
        brute = min(ar_values(grid, moment, gram).min(), tail)
        self.assertAlmostEqual(ar_profile_equal(moment, gram), brute, delta=1e-4)
        # AR(b) = 2 / (1 + 2 b²) with the minimum reached only at infinity.
        tail_moment = np.array([[1., 0, 0], [1., 0, 0]])
        tail_gram = np.einsum("ij,ab->ijab", np.eye(2), np.eye(3))
        self.assertEqual(ar_profile_equal(tail_moment, tail_gram), 0)


class FigureArrays(unittest.TestCase):
    def test_ordering_checks_inner_outer_and_nan_without_rendering(self):
        ordered(np.array([1., 2.]), np.array([[0, 1], [2, 3]]), np.array([[-1, 0], [3, 4]]))
        for narrow, wide in (([[2, 1], [3, 4]], None),
                             ([[0, 1], [2, 3]], [[1, 0], [3, 4]]),
                             ([[0, 1], [np.nan, 3]], None)):
            with self.assertRaisesRegex(ValueError, "Unordered intervals"):
                ordered(np.array([1., 2.]), np.array(narrow), None if wide is None else np.array(wide))

    def test_fund_outflow_reverses_signed_estimate_and_interval(self):
        point = {"estimate": -23, "pointwise95": [-34, -12]}
        source = {"samples": {"2026": {"scenarios": {"primary": {"10": {
            "coefficients": {"negative": point},
        }}}}}}
        estimate, bounds = fund_arrays(source, "2026", "primary", "negative")
        self.assertEqual(estimate, 2.3)
        np.testing.assert_array_equal(bounds, [1.2, 3.4])
