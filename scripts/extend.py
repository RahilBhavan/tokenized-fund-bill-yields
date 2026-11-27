"""Estimate approximate stablecoin and observed-Ethereum-fund local projections."""
import argparse
import hashlib
import json
from pathlib import Path

from scripts.replicate import (WEEKDAYS, describe, equation4, market_cap_flow, public_controls,
                               stablecoin_inputs)
from scripts.fund_snapshot import END, RAW as FUND_RAW, RECEIPT as FUND_RECEIPT, START, WALLETS, event_moves, macro_urls
from scripts.fund_diagnostics import Counterparties, day10_checks
from scripts.projections import HORIZONS, MDE, POWER_FACTOR, PRIMARY, projection_path, signed_iv
from scripts.snapshot import LOCAL_RECEIPT, RAW, digest, verify

import numpy as np
import pandas as pd

OUTPUT = Path("evidence")
START_2026 = "2026-01-01"
FUND_GRID = pd.bdate_range(START, END, name="date")
DAILY = pd.date_range(START, END, name="date")


def public_rows(panel, **kwargs):
    return [equation4(panel, h, **kwargs) for h in HORIZONS]


def stablecoin_analysis(raw, live):
    verify(raw, content=live)
    direct = not (raw / "auctions.json").is_file()
    stable, _, _ = stablecoin_inputs(raw)
    panel = stable.join(public_controls(raw, direct=direct, include_tga=True))
    rows = public_rows(panel, omit_current_3m=True)
    inherited = [rows[0]] + public_rows(panel)[1:]
    iv = projection_path(inherited, WEEKDAYS, "linear", "flow", instrument="giv5")
    modified = projection_path(rows, WEEKDAYS, "linear", "flow", instrument="giv5")
    ols = projection_path([row.drop(columns="giv5") for row in rows], WEEKDAYS, "linear", "flow")
    reduced = projection_path([row.drop(columns="flow") for row in rows], WEEKDAYS, "split", "giv5")
    interaction = projection_path([row.drop(columns="giv5") for row in rows],
                                  WEEKDAYS, "interaction", "flow")
    return {
        "mode": "public refetch" if live else "archived",
        "source_comparison": json.loads((raw / LOCAL_RECEIPT).read_text())["comparison_to_archive"]
        if live else None,
        "daily_tga": True,
        "auction_source": "TreasuryDirect" if direct else "Treasury Fiscal Data",
        "primary_horizons": PRIMARY,
        "stablecoin_flow_sign_counts": {label: int((panel["flow"] * multiplier > 0).sum())
                                       for label, multiplier in (("positive", 1), ("negative", -1))},
        "iv_inherited_modified_impact": iv, "iv_without_contemporaneous_3m": modified,
        "ols": ols, "reduced_form_signed_giv": reduced, "ols_may_interaction": interaction,
        "signed_iv": {h: signed_iv(rows[h], WEEKDAYS, h) for h in HORIZONS},
    }


def contract_ledger(events):
    """Aggregate integer-valued supply and balance changes, then convert six-decimal units."""
    owners = {address.lower(): label for label, address in WALLETS.items()} | {"supply": "supply"}
    changes = pd.DataFrame(0, index=DAILY, columns=["supply", *WALLETS], dtype="int64")
    for event in events:
        day = pd.Timestamp(event["day"])
        if not DAILY[0] <= day <= DAILY[-1]:
            raise ValueError("Transfer lies outside the pinned sample")
        for address, value in event_moves(event):
            if address in owners:
                changes.at[day, owners[address]] += value
    lgr = changes.cumsum()
    if (lgr < 0).any().any() or (lgr.drop(columns="supply").sum(axis=1) > lgr["supply"]).any():
        raise ValueError("Inconsistent supply or identified balances")
    return lgr / 1e6


def read_funds(raw):
    input_path = raw / "transfers.json"
    receipt = json.loads(FUND_RECEIPT.read_text())
    if digest(input_path) != receipt["history_sha256"]:
        raise ValueError("Transfer archive differs from the pinned receipt")
    events = json.loads(input_path.read_text())
    contracts = {label: contract_ledger(events[label]) for label in receipt["tokens"]}
    observed = contracts["buidl"] + contracts["buidl_i"]
    mapped = observed[[label for label in WALLETS if label != "bridge"]].sum(axis=1)
    series = pd.DataFrame({
        "gross": observed["supply"],
        "original_class": contracts["buidl"]["supply"],
        "net_mapped_reserve": observed["supply"] - mapped,
        "net_mapped_reserve_and_bridge": observed["supply"] - mapped - observed["bridge"],
    })
    coverage = {
        "calendar_days": len(observed), "fund_chain_pairs": 1,
        "contracts": list(contracts),
        "transfer_counts": {key: len(value) for key, value in events.items()},
        "active_weekdays": int((series["gross"].reindex(FUND_GRID) > 1e6).sum()),
        "nber_may_4_sector_reference_usd": 15.6e9,
        "nber_may_4_share": float(observed.loc["2026-05-04", "supply"] / 15.6e9),
        "ecb_dec_31_buidl_reference_eur": 1.481e9,
        "selected_day_assets_usd": {
            day: {**observed.loc[day].to_dict(),
                  **{f"{key}_supply": float(value.loc[day, "supply"]) for key, value in contracts.items()}}
            for day in ("2024-03-01", "2025-12-31", "2026-05-04", END)
        },
        "peak_tracked_wallet_balance_usd": observed.drop(columns="supply").max().to_dict(),
    }
    return series.reindex(FUND_GRID).diff(5) / 1e9, coverage, events


def macro_panel(raw):
    receipt = json.loads((raw / "receipt.json").read_text())

    demanded = macro_urls()
    for key, url in demanded.items():
        row = receipt.get(key, {})
        if row.get("url") != url or row.get("http_status") != 200 or digest(raw / key) != row.get("sha256"):
            raise ValueError(f"{key}: fund macro capture differs from its local receipt")
    # Start early enough for lagged weekday controls.
    extended = pd.bdate_range("2021-01-04", END, name="date")
    dates = pd.date_range("2021-01-04", END, name="date")
    stablecoin, _ = market_cap_flow(raw, dates, extended)
    panel = public_controls(raw, extended, direct=True, include_tga=False)
    selected = panel.assign(stablecoin_flow=stablecoin).loc["2024-02-01":]
    normalized = selected.to_csv(float_format="%.17g")
    fingerprint = hashlib.sha256(normalized.encode()).hexdigest()
    return selected, fingerprint, receipt


def fund_analysis(raw):
    flows, coverage, events = read_funds(raw)
    counterparties = Counterparties(events, FUND_GRID)
    public, fingerprint, receipt = macro_panel(raw / "macro")
    results = {}
    for sample, start in (("full", START), ("2026", START_2026)):
        scenarios, linear, diagnostics = {}, {}, {}
        for label, treatment, stable, forward, trim in [
            ("primary", "gross", True, True, False),
            ("omit_stablecoin_control", "gross", False, True, False),
            ("omit_forward_yields", "gross", True, False, False),
            ("trim_largest_one_percent", "gross", True, True, True),
            ("original_class_only", "original_class", True, True, False),
            ("net_mapped_reserve", "net_mapped_reserve", True, True, False),
            ("net_mapped_reserve_and_bridge", "net_mapped_reserve_and_bridge", True, True, False),
        ]:
            panel = public.assign(flow=flows[treatment])
            columns = ("flow", "stablecoin_flow") if stable else ("flow",)
            cutoff = panel.loc[start:, "flow"].abs().quantile(0.99) if trim else np.inf
            rows = [row.loc[start:].loc[lambda df: df["flow"].abs() <= cutoff] for row in
                    public_rows(panel, omit_current_3m=True, omit_forward=not forward, treatments=columns)]
            scenarios[label] = projection_path(rows, FUND_GRID, "split", "flow")
            linear[label] = projection_path(rows, FUND_GRID, "linear", "flow")
            if label in ("primary", "net_mapped_reserve"):
                diagnostics[label] = day10_checks(rows[10], flows[treatment], FUND_GRID)
                diagnostics[label]["largest_windows"] = counterparties.windows(
                    rows[10], adjusted=label == "net_mapped_reserve")
                diagnostics[label]["concentration"] = counterparties.variance(
                    rows[10], adjusted=label == "net_mapped_reserve")
        ten = scenarios["primary"][10]
        results[sample] = {
            "flow_summary_usd_bn": describe(flows.loc[start:, "gross"]),
            "day10_planning_mde_with_actual_n_sd": POWER_FACTOR * MDE["planning_noise_bp"] /
            (ten["flow_sd"] * np.sqrt(ten["n"])),
            "scenarios": scenarios, "exploratory_linear_paths": linear,
            "exploratory_day10": diagnostics,
        }
    return {
        "sample": {"start": START, "end": END},
        "flow_measure": "Ethereum onchain net supply change, two BUIDL contracts, USD at $1 per unit",
        "coverage": coverage, "fund_iv": "Unavailable: one fund-chain pair",
        "primary_horizons": PRIMARY, "macro_panel_sha256": fingerprint,
        "macro_input_sha256": {name: row["sha256"] for name, row in receipt.items()},
        "macro_input_urls": {name: row["url"] for name, row in receipt.items()},
        "samples": results, "counterparties": counterparties.receipt(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", choices=["stablecoin", "fund"])
    parser.add_argument("--directory", type=Path)
    parser.add_argument("--live", action="store_true", help="Use a stablecoin public refetch")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.analysis == "fund" and args.live:
        parser.error("--live describes the stablecoin data source only")
    try:
        if args.analysis == "fund":
            result = fund_analysis(args.directory or FUND_RAW)
            default_name = "fund-results.json"
        else:
            result = stablecoin_analysis(args.directory or RAW, args.live)
            default_name = "stablecoin-live-extension.json" if args.live else "stablecoin-extension.json"
    except (OSError, ValueError, KeyError, np.linalg.LinAlgError) as error:
        parser.exit(1, f"Approximate extension: {error}\n")
    destination = args.output or OUTPUT / default_name
    destination.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(f"Wrote {destination}")


if __name__ == "__main__":
    main()
