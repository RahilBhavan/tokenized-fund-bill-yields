"""Reconstruct the public-data specification and record the baseline gate."""
import argparse
import json
import os
from pathlib import Path

# These small regressions fit in one BLAS thread.
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np
import pandas as pd

from scripts.snapshot import CMC_IDS, CMC_START, COINS, END, FRED, RAW, START, TGA_EXTRACT, TGA_LABELS, digest, verify

WEEKDAYS = pd.bdate_range(START, END, name="date")
CALENDAR = pd.date_range(START, END, name="date")
OUT = Path("evidence/stablecoin-results.json")
PAPER_SHA = "f98543e21976dace3fc50c02e872cd0a41cd0ae5af8c6b52d42f5c7ff524506a"
SHOCK_USD_BN = 3.5
TARGET_BP = -0.71
PASS_BAND_BP = [2 * TARGET_BP, TARGET_BP / 2]
BASELINE_MISSING = [
    "Study-vintage CoinMarketCap aggregate market caps",
    "Study-vintage pair panel with the 12 Token Terminal substitutions",
    "LSEG 3-month OIS announcement surprises",
    "iMoneyNet daily MMF AUM and ETF.com short Treasury ETF flows",
    "Published gold, dollar NEER, CESI, TGA and MCI series or exact source mappings",
]
RATE_CONTROLS = ["DGS1MO", "DGS3MO", "DGS6MO", "DGS1", "DGS2", "DGS10", "EFFR"]
PUBLIC_CHANGES = RATE_CONTROLS + ["log_btc", "log_eth"]
PUBLIC_LEVELS = ["VIXCLS", "log_sp500", "log_brent", "log_broad_dollar", "RRPONTSYD", "tga"]


def dollar_series(tokens, label):
    days = pd.to_datetime([int(row["date"]) for row in tokens], unit="s", utc=True)
    days = days.normalize().tz_localize(None)
    values = [row.get("circulating", {}).get("peggedUSD", np.nan) for row in tokens]
    return pd.Series(values, index=days, name=label, dtype=float).reindex(CALENDAR)


def granular_iv(panel, clipping="pooled"):
    """Eq. (2) on daily pairs; return the daily series and construction diagnostics."""
    lag = panel.shift(1)
    active = (panel > 1e6) & (lag > 1e6)
    counts = active.sum(axis=1)
    growth = 100 * (panel.where(active) / lag.where(active) - 1)
    values = growth.to_numpy()[active.to_numpy()]
    if not values.size:
        raise ValueError("No active token-chain pairs")
    median = float(np.median(values))
    mad = float(np.median(np.abs(values - median)))
    if mad <= 0:
        raise ValueError("Nonpositive pooled growth MAD")
    width = 8 * 1.4826 * mad
    if clipping == "pair":
        center = growth.median()
        span = 8 * 1.4826 * growth.sub(center).abs().median()
        clipped = growth.clip(center - span, center + span, axis=1)
    elif clipping == "none":
        clipped = growth
    else:
        clipped = growth.clip(median - width, median + width)
    sizes = lag.where(active)
    shares = sizes.div(sizes.sum(axis=1), axis=0)
    residuals = clipped.sub((shares * clipped).sum(axis=1), axis=0)
    giv = ((shares.sub(1 / counts.replace(0, np.nan), axis=0)) * residuals).sum(
        axis=1, min_count=1
    ).where(counts >= 5)
    details = {
        "pairs_ever_active": int(active.any().sum()),
        "valid_calendar_days": int(giv.count()),
        "median_active_pairs_on_valid_day": float(counts[giv.notna()].median()),
        "pooled_median_growth_pp": median,
        "pooled_mad_pp": mad,
        "active_pair_days": int(values.size),
        "zero_growth_active_pair_days": int(np.count_nonzero(values == 0)),
        "winsorized_active_pair_days": int(((clipped != growth) & active).sum().sum()),
    }
    return giv, details


def market_cap_flow(raw, calendar=CALENDAR, weekdays=WEEKDAYS):
    caps, coverage = {}, {}
    for coin, asset_id in CMC_IDS.items():
        values = {}
        for path in sorted(raw.glob(f"cmc-{coin}-*.json")):
            payload = json.loads(path.read_text())["data"]
            if payload["id"] != asset_id or payload["symbol"] != coin:
                raise ValueError(f"Wrong CoinMarketCap asset for {coin}")
            for row in payload["quotes"]:
                day = pd.Timestamp(row["timeOpen"][:10])
                value = row["quote"].get("marketCap")
                if day in values:
                    raise ValueError(f"{coin}: duplicate market cap date {day}")
                values[day] = value
        cap = pd.Series(values, dtype=float).sort_index().reindex(calendar)
        first, last = cap.first_valid_index(), cap.last_valid_index()
        if first is None or (cap.dropna() < 0).any():
            raise ValueError(f"{coin}: aggregate market cap missing or negative")
        coverage[coin] = {"first_date": first.strftime("%Y-%m-%d"),
                          "last_date": last.strftime("%Y-%m-%d"),
                          "missing_days_after_first_observation": int(cap.loc[first:].isna().sum())}
        if coin in CMC_START:
            cap.loc[cap.index < first] = 0
        caps[coin] = cap
    total = pd.DataFrame(caps).reindex(weekdays).sum(axis=1, min_count=len(CMC_IDS))
    return total.diff(5) / 1e9, coverage


def stablecoin_inputs(raw):
    pairs = {}
    for coin, id_ in COINS.items():
        asset = json.loads((raw / f"{coin}.json").read_text())
        if asset["symbol"] != coin or int(asset["id"]) != id_ or asset["pegType"] != "peggedUSD":
            raise ValueError(f"Wrong DeFiLlama asset for {coin}")
        for chain, info in sorted(asset["chainBalances"].items()):
            if info["tokens"]:
                pairs[coin, chain] = dollar_series(info["tokens"], f"{coin}/{chain}")
    flow, coverage = market_cap_flow(raw, CALENDAR, WEEKDAYS)
    result = pd.DataFrame({"flow": flow}, index=WEEKDAYS)
    diagnostics = {}
    for clipping in ("pooled", "pair", "none"):
        giv, details = granular_iv(pd.DataFrame(pairs), clipping)
        name = "giv5" if clipping == "pooled" else f"giv5_{clipping}"
        result[name] = giv.reindex(WEEKDAYS).rolling(5).sum()
        diagnostics[clipping] = details | {"calendar_daily_summary": describe(giv),
                                           "weekday_daily_summary": describe(giv.reindex(WEEKDAYS))}
    return result, diagnostics, coverage


def treasury_cash(raw, weekdays=WEEKDAYS):
    extract = raw / TGA_EXTRACT.name
    if extract.exists() and not (raw / "treasury-closing-tga.json").exists():
        series = pd.read_csv(extract, index_col="date", parse_dates=True)["closing_usd_millions"]
        return (series / 1000).reindex(weekdays)
    balances = {}
    for key, label in TGA_LABELS.items():
        payload = json.loads((raw / f"treasury-{key}.json").read_text())
        if len(payload["data"]) != payload["meta"]["total-count"] or not payload["data"]:
            raise ValueError(f"Treasury cash response is incomplete for {label}")
        for record in payload["data"]:
            day = pd.Timestamp(record["record_date"])
            if record["account_type"] != label or day in balances:
                raise ValueError(f"Unexpected or duplicate Treasury cash account on {day}")
            # The field is called open_today_bal even on the newer Closing Balance line.
            field = "open_today_bal" if key == "closing-tga" else "close_today_bal"
            balances[day] = float(record[field]) / 1000  # $M to $B
    return pd.Series(balances).reindex(weekdays)


def public_controls(raw, weekdays=WEEKDAYS, *, direct=False, include_tga=True):
    inputs = {}
    for series in FRED:
        source = pd.read_csv(raw / f"{series}.csv", index_col="observation_date", parse_dates=True,
                             na_values=["."])
        inputs[series] = source[series].reindex(weekdays)
    frame = pd.DataFrame(inputs)
    for label, series in {"log_sp500": "SP500", "log_brent": "DCOILBRENTEU",
                          "log_broad_dollar": "DTWEXBGS"}.items():
        frame[label] = np.log(frame[series].where(frame[series] > 0))

    prices = json.loads((raw / "crypto-prices.json").read_text())
    if prices.get("next_page_token"):
        raise ValueError("Crypto price response is incomplete")
    prices = pd.DataFrame(prices["data"])
    prices["date"] = pd.to_datetime(prices["time"], utc=True).dt.tz_localize(None)
    prices["PriceUSD"] = pd.to_numeric(prices["PriceUSD"])
    for asset, series in prices.pivot(index="date", columns="asset", values="PriceUSD").items():
        frame[f"log_{asset}"] = np.log(series.where(series > 0)).reindex(weekdays)

    if direct:
        auctions = pd.read_json(raw / "auctions-direct.json", dtype=False)
        auctions = auctions.loc[auctions["securityTerm"].eq("13-Week"), [
            "competitiveAuctionCloseDate", "securityTerm", "grandTotalParAwarded", "cusip",
        ]].rename(columns={"competitiveAuctionCloseDate": "auction_date", "securityTerm": "security_term",
                           "grandTotalParAwarded": "total_accepted"})
        auctions["auction_date"] = pd.to_datetime(auctions["auction_date"])
        auctions = auctions.loc[auctions["auction_date"].between(weekdays[0], weekdays[-1])]
    else:
        payload = json.loads((raw / "auctions.json").read_text())
        if len(payload["data"]) != payload["meta"]["total-count"] or not payload["data"]:
            raise ValueError("Treasury auctions response is incomplete")
        auctions = pd.DataFrame(payload["data"])
    if auctions.empty:
        raise ValueError("Treasury auctions response is incomplete")
    if not auctions["security_term"].eq("13-Week").all() or auctions.duplicated(["auction_date", "cusip"]).any():
        raise ValueError("Unexpected bill term or duplicate Treasury auction")
    auctions["auction_date"] = pd.to_datetime(auctions["auction_date"])
    auctions["total_accepted"] = pd.to_numeric(auctions["total_accepted"], errors="raise")
    if not auctions["auction_date"].isin(weekdays).all() or not (auctions["total_accepted"] > 0).all():
        raise ValueError("Treasury auction fell outside sample or lacks valid accepted amount")
    quantity = auctions.groupby("auction_date")["total_accepted"].sum() / 1e9
    frame["auction"] = quantity.reindex(weekdays, fill_value=0)
    if include_tga:
        frame["tga"] = treasury_cash(raw, weekdays)
    return frame


def equation4(panel, h, *, omit_current_3m=False, omit_forward=False, treatments=("flow", "giv5")):
    """Build the public Eq. (4) controls on the weekday grid."""

    y = panel["DGS3MO"]
    data = pd.DataFrame({
        "outcome": 100 * (y.shift(-h) - y.shift(1)),
        **{name: panel[name] for name in treatments},
        "lag_yield_change": y.shift(1) - y.shift(5),
        "auction": panel["auction"],
        "auction_day": (panel["auction"] > 0).where(panel["auction"].notna()),
    })
    for rate in (() if omit_forward else ("EFFR", "DGS6MO", "DGS1")):
        data[f"forward_{rate}"] = panel[rate].shift(-h) - panel[rate].shift(1)
    levels = [label for label in PUBLIC_LEVELS if label in panel]
    for label in PUBLIC_CHANGES + levels:
        if not omit_current_3m or label != "DGS3MO":
            data[f"change_{label}"] = panel[label].diff(5)
    for label in levels:
        data[label] = panel[label]
    return data.replace([np.inf, -np.inf], np.nan).dropna()


def residualize(values, controls):
    coefficients, _, rank, _ = np.linalg.lstsq(controls, values, rcond=None)
    if rank != controls.shape[1]:
        raise ValueError("Collinear controls")
    return values - controls @ coefficients


def hac_variance(score, denominator, lags, parameters):
    n = len(score)
    if n <= max(lags, parameters) or np.isclose(denominator, 0):
        raise ValueError("Insufficient degrees of freedom or zero identifying moment")
    long_run_sum = score @ score
    for lag in range(1, lags + 1):
        long_run_sum += 2 * (1 - lag / (lags + 1)) * (score[lag:] @ score[:-lag])
    return float(long_run_sum / denominator**2 * n / (n - parameters))


def fit(data, lags):
    """Exactly identified 2SLS by partialling out exogenous regressors."""
    controls = data.drop(columns=["outcome", "flow", "giv5"]).to_numpy(dtype=float)
    controls = np.column_stack([np.ones(len(data)), controls])
    y, x, z = residualize(data[["outcome", "flow", "giv5"]].to_numpy(), controls).T
    k = controls.shape[1] + 1
    zx = z @ x
    zz = z @ z
    gamma = zx / zz
    se_gamma = hac_variance(z * (x - gamma * z), zz, lags, k) ** 0.5
    result = {
        "n": len(data),
        "first_date": data.index.min().strftime("%Y-%m-%d"),
        "last_date": data.index.max().strftime("%Y-%m-%d"),
        "hac_lags": lags,
        "first_stage_usd_bn_per_giv_pp": float(gamma),
        "first_stage_hac_f": float((gamma / se_gamma)**2),
    }
    # A dependent variable spanned by the controls has no residual variation.
    if np.linalg.norm(y) <= 1e-10 * np.linalg.norm(data["outcome"]):
        return result | {
            "response_bp_per_usd_bn": None,
            "response_bp_per_3_5bn": None,
            "se_bp_per_3_5bn": None,
            "reason": "OUTCOME_SPANNED_BY_CONTROLS",
        }
    beta = (z @ y) / zx
    se = hac_variance(z * (y - beta * x), zx, lags, k) ** 0.5
    return result | {
        "response_bp_per_usd_bn": float(beta),
        "response_bp_per_3_5bn": float(beta * SHOCK_USD_BN),
        "se_bp_per_3_5bn": float(se * SHOCK_USD_BN),
    }


def describe(series):
    return {
        "n": int(series.count()), "mean": float(series.mean()), "sd": float(series.std()),
        "min": float(series.min()), "max": float(series.max()),
    }


def baseline_gate(*, baseline_response_bp=None):
    if baseline_response_bp is None:
        return {"status": "CLOSED", "reason": "UNAVAILABLE", "observed_baseline_bp": None,
                "missing": BASELINE_MISSING}
    if not np.isfinite(baseline_response_bp):
        raise ValueError("Baseline response must be finite")
    within_band = PASS_BAND_BP[0] <= baseline_response_bp <= PASS_BAND_BP[1]
    return {"status": "OPEN" if within_band else "CLOSED",
            "reason": "MATCH" if within_band else "EMPIRICAL_MISMATCH",
            "observed_baseline_bp": baseline_response_bp}


def first_stage_summary(flow, instrument):
    first = pd.concat([flow.rename("flow"), instrument.rename("giv5")], axis=1).dropna()
    z = first["giv5"] - first["giv5"].mean()
    x = first["flow"] - first["flow"].mean()
    slope = (z @ x) / (z @ z)
    errors = x - slope * z
    return {
        "n": len(first), "hac_lags": 1, "usd_bn_per_giv_pp": float(slope),
        "hac_f": float(slope**2 / hac_variance((z * errors).to_numpy(), z @ z, 1, 2)),
        "r2": float(1 - (errors @ errors) / (x @ x)),
        "usd_bn_per_sd_giv": float(slope * first["giv5"].std()),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=RAW)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--live", action="store_true", help="Use a locally fetched public vintage")
    parser.add_argument("--receipt", type=Path, help="Receipt path for an alternate archived capture")
    args = parser.parse_args(argv)
    try:
        verify(args.directory, args.receipt, content=args.live)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Stablecoin inputs: {error}\n")
    if not args.live and digest(args.directory / "bis-june.pdf") != PAPER_SHA:
        parser.exit(1, "The archived paper differs from the pre-specified revision\n")
    stable, giv_details, cmc_coverage = stablecoin_inputs(args.directory)
    public = public_controls(args.directory, WEEKDAYS, direct=not (args.directory / "auctions.json").exists(),
                             include_tga=True)
    panel = stable.join(public)
    first_stage = first_stage_summary(panel["flow"], panel["giv5"])
    impact_rows = equation4(panel, 0)
    identity_error_bp = impact_rows["outcome"] - 100 * (
        impact_rows["change_DGS3MO"] - impact_rows["lag_yield_change"]
    )
    result = {
        "sample": {"start": START, "end": END, "weekday_rows": len(panel)},
        "target": {"paper_sha256": PAPER_SHA, "horizon": 0, "shock_usd_bn": SHOCK_USD_BN,
                   "response_bp": TARGET_BP, "pass_band_bp": PASS_BAND_BP},
        "baseline_gate": baseline_gate(),
        "public_proxy": {
            "giv_details": giv_details,
            "market_cap_coverage": cmc_coverage,
            "summary": {name: describe(panel[name]) for name in ["flow", "giv5", "auction", *PUBLIC_CHANGES, *PUBLIC_LEVELS]
                        if name in panel},
            "unconditional_first_stage": first_stage,
            "clipping_sensitivity_first_stages": {
                label: first_stage_summary(panel["flow"], panel[f"giv5_{label}"])
                for label in ("pair", "none")
            },
            "impact_identity_max_abs_error_bp": float(identity_error_bp.abs().max()),
            "impact_sensitivity_without_contemporaneous_3m_change": fit(
                impact_rows.drop(columns="change_DGS3MO"), 1
            ),
            "local_projections": {h: fit(equation4(panel, h), max(1, h + 1))
                                  for h in range(41)},
        },
    }
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(f"Baseline gate CLOSED (UNAVAILABLE). Public proxy evidence written to {args.output}")


if __name__ == "__main__":
    main()
