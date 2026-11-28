"""Estimate approximate stablecoin and observed-Ethereum-fund local projections."""
import argparse
import hashlib
import json
from pathlib import Path

from scripts.replicate import (WEEKDAYS, describe, equation4, market_cap_flow, public_controls,
                               stablecoin_inputs)
from scripts.fund_snapshot import END, RAW as FUND_RAW, RECEIPT as FUND_RECEIPT, START, TRACKED, WALLETS, event_moves, macro_urls
from scripts.fund_diagnostics import Counterparties, day10_checks
from scripts.projections import HORIZONS, MDE, POWER_FACTOR, PRIMARY, projection_path, signed_iv
from scripts.snapshot import LOCAL_RECEIPT, RAW, digest, verify

import numpy as np
import pandas as pd

OUTPUT = Path("evidence")
START_2026 = "2026-01-01"
FUND_GRID = pd.bdate_range(START, END, name="date")
DAILY = pd.date_range(START, END, name="date")
RESERVE_LABELS = [label for label in WALLETS if label != "bridge"]
FUND_TREATMENTS = {
    "original_class_only": "original_class",
    "net_mapped_reserve": "net_mapped_reserve",
    "net_mapped_reserve_and_bridge": "net_mapped_reserve_and_bridge",
    "same_day_wallet_subtraction": "same_day_wallet_subtraction",
    "redemption_transfer_date": "redemption_transfer_date",
    "mint_burn_mapped_only": "mint_burn_mapped_only",
}
MINT_BURN_ONLY = "mint_burn_mapped_only"


def within_cutoff(frame, cutoff):
    """Keep rows whose absolute flow is at most the cutoff (the trimmed-scenario rule)."""
    return frame.loc[frame["flow"].abs() <= cutoff]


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


def contract_ledger(events, *, raw_units=False):
    """Aggregate integer-valued supply and tracked closing balances."""
    wallets = WALLETS | {"redemption": TRACKED["redemption"]}
    owners = {address.lower(): label for label, address in wallets.items()} | {"supply": "supply"}
    changes = pd.DataFrame(0, index=DAILY, columns=["supply", *WALLETS, "redemption"], dtype="int64")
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
    return lgr if raw_units else lgr / 1e6


def read_funds(raw):
    input_path = raw / "transfers.json"
    receipt = json.loads(FUND_RECEIPT.read_text())
    if digest(input_path) != receipt["history_sha256"]:
        raise ValueError("Transfer archive differs from the pinned receipt")
    events = json.loads(input_path.read_text())
    contracts = {label: contract_ledger(events[label], raw_units=True) for label in receipt["tokens"]}
    observed = contracts["buidl"] + contracts["buidl_i"]
    counterparties = Counterparties(events, FUND_GRID, DAILY)
    for label, balances in contracts.items():
        if not balances["redemption"].equals(counterparties.pending[label]["total"]):
            raise ValueError(f"{label}: daily redemption inventory differs from the ledger")
    pending = counterparties.pending["buidl"] + counterparties.pending["buidl_i"]
    bounds = counterparties.redemption_bounds["buidl"] + counterparties.redemption_bounds["buidl_i"]
    mapped = observed[RESERVE_LABELS].sum(axis=1)
    adjusted = observed["supply"] - mapped - pending["mapped"]
    for is_adjusted, supply in ((False, observed["supply"]), (True, adjusted)):
        if not supply.equals(counterparties.stocks[is_adjusted].sum(axis=1)):
            raise ValueError("Daily attributed supply does not reconcile to the treatment ledger")

    daily = pd.DataFrame({
        "gross_supply_usd": observed["supply"],
        **{f"{label}_balance_usd": observed[label] for label in WALLETS},
        "mapped_wallets_usd": mapped,
        "redemption_wallet_usd": pending["total"],
        "mapped_redemption_fifo_usd": pending["mapped"],
        "adjusted_supply_usd": adjusted,
    }) / 1e6
    series = pd.DataFrame({
        "gross": observed["supply"],
        "original_class": contracts["buidl"]["supply"],
        "net_mapped_reserve": adjusted,
        "net_mapped_reserve_and_bridge": adjusted - observed["bridge"],
        "same_day_wallet_subtraction": observed["supply"] - mapped,
        "redemption_transfer_date": observed["supply"] - mapped - pending["total"],
        # Rule-based sensitivity: remove only mints and burns attributed to mapped wallets, so a transfer
        # from an unmapped holder into a mapped wallet (the October 2025 Anchorage move) is not booked as a flow.
        MINT_BURN_ONLY: observed["supply"] - counterparties.stocks[False]["mapped_reserve"],
    }) / 1e6
    daily_csv = daily.to_csv(float_format="%.6f", lineterminator="\n")
    ambiguity = bounds["maximum"] - bounds["minimum"]
    coverage = {
        "calendar_days": len(observed), "fund_chain_pairs": 1,
        "contracts": list(contracts),
        "transfer_counts": {key: len(value) for key, value in events.items()},
        "active_weekdays": int((series["gross"].reindex(FUND_GRID) > 1e6).sum()),
        "nber_may_4_sector_reference_usd": 15.6e9,
        "nber_may_4_share": float(series.loc["2026-05-04", "gross"] / 15.6e9),
        "ecb_dec_31_buidl_reference_eur": 1.481e9,
        "selected_day_assets_usd": {
            day: {**(observed.loc[day] / 1e6).to_dict(),
                  **{f"{key}_supply": float(value.loc[day, "supply"] / 1e6) for key, value in contracts.items()},
                  "mapped_wallets": float(mapped.loc[day] / 1e6),
                  "mapped_wallets_share": float(mapped.loc[day] / observed.loc[day, "supply"])
                  if observed.loc[day, "supply"] else None,
                  "mapped_redemption_fifo": float(pending.loc[day, "mapped"] / 1e6)}
            for day in ("2024-03-01", "2025-12-31", "2026-05-04", END)
        },
        "peak_tracked_wallet_balance_usd": (observed[list(WALLETS)].max() / 1e6).to_dict(),
        "redemption_lot_audit": {
            "by_contract": counterparties.redemption,
            "mapped_positive_closing_days": int((pending["mapped"] > 0).sum()),
            "peak_mapped_closing_usd": float(pending["mapped"].max() / 1e6),
            "end_mapped_usd": float(pending["mapped"].iloc[-1] / 1e6),
            "ambiguous_mapped_closing_days": int((ambiguity > 0).sum()),
            "peak_mapped_closing_allocation_range_usd": float(ambiguity.max() / 1e6),
        },
        "daily_data_sha256": hashlib.sha256(daily_csv.encode()).hexdigest(),
    }
    return series.reindex(FUND_GRID).diff(5) / 1e9, coverage, counterparties, daily_csv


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


def fund_analysis(raw, daily_output=None):
    flows, coverage, counterparties, daily_csv = read_funds(raw)
    public, fingerprint, receipt = macro_panel(raw / "macro")
    results = {}
    for sample, start in (("full", START), ("2026", START_2026)):
        scenarios, linear, diagnostics = {}, {}, {}
        for label, treatment, stable, forward, trim in [
            ("primary", "gross", True, True, False),
            ("omit_stablecoin_control", "gross", False, True, False),
            ("omit_forward_yields", "gross", True, False, False),
            ("trim_largest_one_percent", "gross", True, True, True),
            *((label, treatment, True, True, False) for label, treatment in FUND_TREATMENTS.items()),
        ]:
            panel = public.assign(flow=flows[treatment])
            columns = ("flow", "stablecoin_flow") if stable else ("flow",)
            cutoff = panel.loc[start:, "flow"].abs().quantile(0.99) if trim else np.inf
            rows = [within_cutoff(row.loc[start:], cutoff) for row in
                    public_rows(panel, omit_current_3m=True, omit_forward=not forward, treatments=columns)]
            scenarios[label] = projection_path(rows, FUND_GRID, "split", "flow")
            linear[label] = projection_path(rows, FUND_GRID, "linear", "flow")
            if label in ("primary", "net_mapped_reserve", MINT_BURN_ONLY):
                diagnostics[label] = day10_checks(rows[10], flows[treatment], FUND_GRID)
            if label in ("primary", "net_mapped_reserve"):
                diagnostics[label]["largest_windows"] = counterparties.windows(
                    rows[10], adjusted=label == "net_mapped_reserve")
                diagnostics[label]["largest_outflow_windows"] = counterparties.windows(
                    rows[10], adjusted=label == "net_mapped_reserve", outflows=True)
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
    if daily_output is not None:
        daily_output.write_bytes(daily_csv.encode())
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
    parser.add_argument("--daily-output", type=Path, help="Write the derived UTC closing ledger (fund only)")
    args = parser.parse_args()
    if args.analysis == "fund" and args.live:
        parser.error("--live describes the stablecoin data source only")
    if args.daily_output and args.analysis != "fund":
        parser.error("--daily-output is available for fund analysis only")
    try:
        if args.analysis == "fund":
            result = fund_analysis(args.directory or FUND_RAW, args.daily_output)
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
