"""HAC local projections and weak-instrument inference for the public extension."""
from math import erfc, exp, sqrt

import numpy as np
from numpy.polynomial import Polynomial
import pandas as pd

from scripts.replicate import residualize

HORIZONS = range(41)
PRIMARY = (0, 10, 13)
Z95 = 1.959963984540054
POWER_FACTOR = Z95 + 0.8416212335729143
AR_CRITICAL = -2 * np.log(0.05)
AR_GRID = np.arange(-40.0, 40.01, 0.25)
MDE = {"power": 0.8, "alpha": 0.05, "planning_noise_bp": 9.5}


def signed(values):
    return np.column_stack((np.maximum(values, 0), np.minimum(values, 0)))


def controls(data, excluded):
    return np.column_stack((np.ones(len(data)), data.drop(columns=excluded).to_numpy(float)))


def calendar_scores(score, positions, n_days, lags, k):
    """Filter zero-filled weekday scores so their Gram has the Bartlett HAC weights."""
    if len(score) <= max(k, lags):
        raise ValueError("Insufficient HAC degrees of freedom")
    full = np.zeros((n_days, score.shape[1]))
    full[positions] = score
    weights = np.ones(lags + 1) / sqrt(lags + 1)
    return np.column_stack([np.convolve(col, weights) for col in full.T]) * sqrt(
        len(score) / (len(score) - k)
    )


def intervals(beta, scores):
    se = np.linalg.norm(scores, axis=0)
    if np.any(se <= 0):
        raise ValueError("Nonpositive uncertainty")
    return [{"estimate": float(b), "se": float(s), "pointwise95": [float(b-Z95*s), float(b+Z95*s)],
             "p": erfc(abs(b/s)/sqrt(2)), "mde80": float(POWER_FACTOR*s)}
            for b, s in zip(beta, se, strict=True)]


def fit_slopes(data, calendar, h, model, exposure, instrument=None):
    columns = ["outcome", exposure] + ([instrument] if instrument else [])
    c = controls(data, columns)
    positions = calendar.get_indexer(data.index)
    if len(data) <= c.shape[1] + 2 or (positions < 0).any():
        raise ValueError(f"Insufficient rows or invalid dates at horizon {h}")
    y = data["outcome"].to_numpy(float)
    x_raw = data[exposure].to_numpy(float)
    signs = signed(x_raw)
    if model == "split":
        raw = signs
        names = ["positive", "negative"]
    elif model == "interaction":
        raw = np.column_stack((x_raw, signs[:, 1]))
        names = ["flow", "interaction"]
    else:
        raw = x_raw[:, None]
        names = ["flow"]
    y_x = residualize(np.column_stack((y, raw)), c)
    x = y_x[:, 1:]
    y = y_x[:, 0]
    if np.linalg.matrix_rank(x) != x.shape[1]:
        raise ValueError(f"Collinear residualized treatments at horizon {h}")
    z = x if instrument is None else residualize(data[[instrument]].to_numpy(), c)
    inverse = np.linalg.inv(z.T @ x)
    beta = inverse @ z.T @ y
    outputs = {
        "n": len(data), "first_date": str(data.index[0].date()), "last_date": str(data.index[-1].date()),
        "positive_rows": int((x_raw > 0).sum()), "negative_rows": int((x_raw < 0).sum()),
        "zero_rows": int((x_raw == 0).sum()), "flow_sd": float(x_raw.std(ddof=1)),
        "hac_lags": h + 1,
    }
    scores = calendar_scores(z * (y - x @ beta)[:, None], positions, len(calendar), h + 1,
                             c.shape[1] + x.shape[1]) @ inverse.T
    if model == "split":
        names.append("difference")
        beta = np.append(beta, beta[0] - beta[1])
        scores = np.column_stack((scores, scores[:, 0] - scores[:, 1]))
    return outputs | {"coefficients": dict(zip(names, intervals(beta, scores), strict=True))}, scores


def simultaneous(path, scores, draws=5000):
    """Simultaneous over every horizon for each named coefficient, using common weekday shocks."""
    rng = np.random.default_rng(1270)
    max_length = max(len(block) for block in scores)
    shocks = rng.standard_normal((draws, max_length))
    for index, name in enumerate(path[0]["coefficients"]):
        standardized = np.zeros((max_length, len(path)))
        for h, block in enumerate(scores):
            column = block[:, index]
            standardized[:len(column), h] = column / np.linalg.norm(column)
        critical = float(np.quantile(np.max(np.abs(shocks @ standardized), axis=1), 0.95))
        for row in path:
            coef = row["coefficients"][name]
            radius = critical * coef["se"]
            coef.update({"simultaneous95": [coef["estimate"] - radius, coef["estimate"] + radius],
                         "sup_t_critical": critical})


def projection_path(rows, calendar, model, exposure, *, instrument=None):
    path, scores = zip(*(fit_slopes(data, calendar, h, model, exposure, instrument)
                         for h, data in enumerate(rows)), strict=True)
    simultaneous(path, scores)
    return dict(enumerate(path))


def ar_quadratic(y, x, z, calendar, positions, lags, k):
    # Each instrument's moment is affine in the coefficient vector.
    inputs = np.column_stack((y, -x))
    moment_rows = (z[:, :, None] * inputs[:, None, :])
    filtered = calendar_scores(moment_rows.reshape(len(y), -1), positions, len(calendar),
                               lags, k)
    filtered = filtered.reshape(len(filtered), 2, 3)
    return moment_rows.sum(axis=0), np.einsum("tia,tjb->ijab", filtered, filtered)


def ar_values(vectors, moment, gram):
    means = vectors @ moment.T
    cov = np.einsum("na,ijab,nb->nij", vectors, gram, vectors, optimize=True)
    return np.einsum("ni,ni->n", means, np.linalg.solve(cov, means[..., None])[..., 0])


def ar_profile_equal(moment, gram):
    """Minimize the joint AR statistic over the entire equal-slopes line."""
    common = np.array([[1, 0], [0, 1], [0, 1]])
    means = [Polynomial(row) for row in moment @ common]
    covariance = np.einsum("ac,ijab,bd->ijcd", common, gram, common)
    polynomials = [[Polynomial([g[0, 0], g[0, 1] + g[1, 0], g[1, 1]]) for g in row]
                   for row in covariance]
    (a, b), (_, d) = polynomials
    m0, m1 = means
    numerator = m0*m0*d - 2*m0*m1*b + m1*m1*a
    denominator = a*d - b*b
    derivative = numerator.deriv()*denominator - numerator*denominator.deriv()
    roots = [float(root.real) for root in derivative.trim(tol=1e-12).roots() if abs(root.imag) < 1e-6]
    candidates = [float(numerator(root)/denominator(root)) for root in roots if denominator(root) > 0]
    candidates.append(float(ar_values(np.array([[1., 0., 0.]]), moment, gram)[0]))
    if denominator.degree() == 4:
        candidates.append(float(numerator.coef[4] / denominator.coef[4]) if numerator.degree() == 4 else 0.0)
    return max(0.0, min(candidates))


def signed_iv(data, calendar, h):
    c = controls(data, ["outcome", "flow", "giv5"])
    yxz = residualize(np.column_stack((data["outcome"], signed(data["flow"]), signed(data["giv5"]))), c)
    y, x, z = yxz[:, 0], yxz[:, 1:3], yxz[:, 3:]
    k = c.shape[1] + 2
    positions = calendar.get_indexer(data.index)
    inverse = np.linalg.inv(z.T @ z)
    gamma = inverse @ z.T @ x
    first_stages = {}
    for index, name in enumerate(("positive", "negative")):
        residual = x[:, index] - z @ gamma[:, index]
        filtered = calendar_scores(z * residual[:, None], positions, len(calendar), h + 1, k) @ inverse.T
        covariance = filtered.T @ filtered
        first_stages[name] = {
            "own_given_other_f": float(gamma[index, index]**2 / covariance[index, index]),
            "joint_wald_over_2": float(gamma[:, index] @ np.linalg.solve(covariance, gamma[:, index]) / 2),
            "partial_r2": float(1 - (residual @ residual)/(x[:, index] @ x[:, index])),
            "coefficients": gamma[:, index].tolist(),
        }
    # The unrestricted structural coefficients are deliberately omitted under weak identification.
    moment, gram = ar_quadratic(y, x, z, calendar, positions, h + 1, k)
    plus, minus = np.meshgrid(AR_GRID, AR_GRID, indexing="ij")
    vectors = np.column_stack((np.ones(plus.size), plus.ravel(), minus.ravel()))
    accepted = ar_values(vectors, moment, gram) <= AR_CRITICAL
    grid = vectors[accepted, 1:]
    slices = {}
    for inflow, row in zip(AR_GRID, accepted.reshape(plus.shape), strict=True):
        coordinates = np.flatnonzero(row)
        if coordinates.size:
            runs = np.split(coordinates, np.flatnonzero(np.diff(coordinates) > 1) + 1)
            slices[str(inflow)] = [[float(AR_GRID[run[0]]), float(AR_GRID[run[-1]])] for run in runs]
    projections = {}
    for name, values in zip(("positive", "negative", "difference"),
                            (grid[:, 0], grid[:, 1], grid[:, 0] - grid[:, 1]), strict=True):
        projections[name] = [float(min(values)), float(max(values))] if values.size else None
    tail_stats = ar_values(np.array([[0., 1., 0.], [0., 0., 1.]]), moment, gram)
    profile = ar_profile_equal(moment, gram)
    return {
        "n": len(data), "first_stages": first_stages,
        "ar_95_joint_grid": {"bounds": [-40, 40], "step": 0.25, "accepted_points": int(accepted.sum()),
                             "reaches_grid_edge": bool((np.abs(grid) == 40).any()),
                             "projected_grid_ranges": projections,
                             "negative_runs_by_positive_grid_value": slices},
        "ar_unbounded_along_axis": dict(zip(("positive", "negative"), (tail_stats < AR_CRITICAL).tolist())),
        "ar_axis_tail_statistics": tail_stats.tolist(),
        "ar_equality_profile_stat": profile,
        "ar_equality_conservative_p": exp(-profile / 2),
    }
