"""Reconcile stored OLS estimates using a full design and direct-lag Bartlett HAC."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts import extend, replicate
from scripts.fund_diagnostics import FOMC_DAYS


def compare(data, dates, h, exposure, stored):
    y, x = data[["outcome", exposure]].to_numpy().T
    linear = list(stored["coefficients"]) == ["flow"]
    treatments = [x] if linear else [x * (x > 0), x * (x < 0)]
    controls = data.drop(columns=["outcome", exposure]).to_numpy(float)
    design = np.column_stack([*treatments, np.ones(len(y)), controls])
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    scores = np.zeros((len(dates), design.shape[1]))
    scores[dates.get_indexer(data.index)] = design * (y - design @ beta)[:, None]
    meat = scores.T @ scores
    for lag in range(1, h + 2):
        cross = scores[lag:].T @ scores[:-lag]
        meat += (1 - lag / (h + 2)) * (cross + cross.T)
    inverse = np.linalg.inv(design.T @ design)
    cov = inverse @ meat @ inverse * len(y) / (len(y) - design.shape[1])
    weights = np.array([[1]] if linear else [[1, 0], [0, 1], [1, -1]])
    k = len(treatments)
    estimates = weights @ beta[:k]
    errors = np.sqrt(np.diag(weights @ cov[:k, :k] @ weights.T))
    expected = [[coef["estimate"], coef["se"]] for coef in stored["coefficients"].values()]
    actual = np.column_stack((estimates, errors))
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-7, err_msg=f"{exposure}, h={h}")
    if len(data) != stored["n"]:
        raise ValueError(f"Row count differs for {exposure}, h={h}")
    return np.max(np.abs(actual - expected), axis=0)


def diagnostic_rows(rows, flow, calendar):
    positions = calendar.get_indexer(rows.index)
    inside = [bool(calendar[i-5:i+1].intersection(FOMC_DAYS).size) for i in positions]
    day_flow = dict(enumerate(flow))
    return {
        "fomc_treatment_exclusion": rows.loc[~np.array(inside)],
        "fomc_day_dummy": rows.assign(fomc_day=rows.index.isin(FOMC_DAYS).astype(int)),
        "placebo_post_outcome_t11_to_t16": rows.assign(
            flow=[day_flow.get(i + 16, np.nan) for i in positions]).dropna(),
        "placebo_pre_treatment_tminus15_to_tminus10": rows.assign(
            flow=[day_flow.get(i - 10, np.nan) for i in positions]).dropna(),
    }


def fund_comparisons(raw, source):
    flows, _, _, _ = extend.read_funds(raw)
    macro, _, _ = extend.macro_panel(raw / "macro")
    calendar = extend.FUND_GRID
    for sample, start in (("full", extend.START), ("2026", extend.START_2026)):
        result = source["samples"][sample]
        for label, path in result["scenarios"].items():
            flow = flows[extend.FUND_TREATMENTS.get(label, "gross")]
            treatments = ("flow",) if label == "omit_stablecoin_control" else ("flow", "stablecoin_flow")
            panel = macro.assign(flow=flow)
            cutoff = flow.loc[start:].abs().quantile(.99) if label == "trim_largest_one_percent" else np.inf
            for h in range(41):
                rows = replicate.equation4(panel, h, omit_current_3m=True,
                                           omit_forward=label == "omit_forward_yields", treatments=treatments)
                rows = rows.loc[start:].loc[lambda frame: frame["flow"].abs() <= cutoff]
                yield compare(rows, calendar, h, "flow", path[str(h)])
                yield compare(rows, calendar, h, "flow", result["exploratory_linear_paths"][label][str(h)])
                if h != 10 or label not in result["exploratory_day10"]:
                    continue
                stored = result["exploratory_day10"][label]
                checks = [(rows_check, stored[key]) for key, rows_check in diagnostic_rows(rows, flow, calendar).items()]
                for month, points in stored["leave_one_month_out"]["by_month"].items():
                    checks.append((rows[rows.index.to_period("M") != pd.Period(month)], points))
                for frame, points in checks:
                    for model in ("split", "linear"):
                        yield compare(frame, calendar, h, "flow", points[model])


def stablecoin_comparisons(raw, source):
    stablecoin, _, _ = replicate.stablecoin_inputs(raw)
    panel = stablecoin.join(replicate.public_controls(raw, direct=not (raw / "auctions.json").is_file()))
    for h in range(41):
        rows = replicate.equation4(panel, h, omit_current_3m=True).drop(columns="flow")
        yield compare(rows, replicate.WEEKDAYS, h, "giv5", source["reduced_form_signed_giv"][str(h)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fund-directory", type=Path, default=Path("data/funds"))
    parser.add_argument("--stablecoin-directory", type=Path, default=Path("data/stablecoin/refetch"))
    args = parser.parse_args()
    for directory, command in ((args.fund_directory, "python -m scripts.fund_snapshot chain && python -m scripts.fund_snapshot macro"),
                               (args.stablecoin_directory,
                                f"python -m scripts.snapshot refetch --directory {args.stablecoin_directory}")):
        if not directory.is_dir():
            parser.exit(1, f"Missing input directory {directory}. Create it first with: {command}\n")
    datasets = [
        ("Fund", "fund-results.json", fund_comparisons, args.fund_directory),
        ("Stablecoin reduced form", "stablecoin-extension.json", stablecoin_comparisons, args.stablecoin_directory),
    ]
    for label, file, check, raw in datasets:
        result = json.loads((Path("evidence") / file).read_text())
        errors = list(check(raw, result))
        coefficient, se = np.max(errors, axis=0)
        print(f"{label}: {len(errors)} fits; max coefficient error {coefficient:.6g}; max SE error {se:.6g}")


if __name__ == "__main__":
    main()
