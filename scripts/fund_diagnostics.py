"""Exploratory calendar, influence and onchain counterparty diagnostics."""
from collections import Counter, defaultdict, deque

import numpy as np
import pandas as pd

from scripts.fund_snapshot import RAMPS, REDEMPTION, TRACKED, WALLETS, ZERO, event_moves
from scripts.projections import fit_slopes

FOMC_SOURCE = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
FOMC_DAYS = pd.to_datetime("""
2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18
2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29 2025-12-10
2026-01-28 2026-03-18 2026-04-29 2026-06-17 2026-07-29 2026-09-16 2026-10-28
""".split())
FIXED_B_SOURCE = "https://kiefer.economics.cornell.edu/newasym2.pdf"
MAPPED = {address.lower() for name, address in WALLETS.items() if name != "bridge"}
ROUTING = set(RAMPS.values()) | {REDEMPTION}
GROUPS = ("mapped_reserve", "issuer_routing", "top_10_unmapped", "rest")


def day10_checks(rows, flow, calendar):
    decision_days = pd.Series(calendar.isin(FOMC_DAYS), index=calendar)
    inside = decision_days.rolling(6, min_periods=1).max().astype(bool).reindex(rows.index)

    def fit(frame):
        return {model: fit_slopes(frame, calendar, 10, model, "flow")[0]
                for model in ("split", "linear")}

    base = fit(rows)
    fixed_b = {}
    for model, result in base.items():
        # Conservative effective-row denominator for the gap-preserving HAC fit.
        b = (result["hac_lags"] + 1) / result["n"]
        critical = 1.9600 + 2.9694*b + 0.4160*b**2 - 0.5324*b**3
        fixed_b[model] = {"b": b, "critical": critical, "coefficients": {}}
        for label, point in result["coefficients"].items():
            radius = point["se"] * critical
            fixed_b[model]["coefficients"][label] = {
                "t": point["estimate"] / point["se"],
                "interval95": [point["estimate"] - radius, point["estimate"] + radius],
            }

    months = rows.index.to_period("M")
    leave_out = {str(month): fit(rows.loc[months != month]) for month in months.unique()}
    differences = [row["split"]["coefficients"]["difference"] for row in leave_out.values()]
    return {
        "fomc_source": FOMC_SOURCE, "fomc_dates": FOMC_DAYS.strftime("%Y-%m-%d").tolist(),
        "fomc_treatment_exclusion": fit(rows.loc[~inside]),
        "fomc_excluded_rows": int(inside.sum()),
        "fomc_day_dummy": fit(rows.assign(fomc_day=decision_days.astype(int))),
        "placebo_post_outcome_t11_to_t16": fit(rows.assign(flow=flow.shift(-16)).dropna()),
        "placebo_pre_treatment_tminus15_to_tminus10": fit(rows.assign(flow=flow.shift(10)).dropna()),
        "fixed_b_bartlett": fixed_b | {"source": FIXED_B_SOURCE},
        "leave_one_month_out": {
            "estimates": [min(row["estimate"] for row in differences), max(row["estimate"] for row in differences)],
            "minimum_lower95": min(row["pointwise95"][0] for row in differences),
            "by_month": leave_out,
        },
    }


def attributed_moves(events):
    """Track mint/burn counterparties, assigning redemption wallet lots in FIFO order."""
    pending = deque()
    for event in events:
        sender, receiver, value = event["from"], event["to"], event["value"]
        day = event["day"]
        if sender == ZERO:
            yield day, receiver, value
        if receiver == REDEMPTION and value:
            pending.append((sender if sender != ZERO else REDEMPTION, value))
        if sender == REDEMPTION and value:
            left = value
            while left and pending:
                owner, lot = pending.popleft()
                amount = min(left, lot)
                if receiver == ZERO:
                    yield day, owner, -amount
                if lot > amount:
                    pending.appendleft((owner, lot - amount))
                left -= amount
            if left and receiver == ZERO:
                yield day, REDEMPTION, -left
        elif receiver == ZERO:
            yield day, sender, -value


class Counterparties:
    """Aggregate exact token moves into account, window and variance receipts."""

    def __init__(self, contracts, calendar):
        self.calendar = calendar
        self.balances = {}
        self.event_peaks = {}
        self.transfer_counts = {}
        mint_burn, adjustment = defaultdict(Counter), defaultdict(Counter)
        combined = Counter()
        for name, events in contracts.items():
            total = Counter()
            history = defaultdict(Counter)
            peaks, counts = Counter(), Counter()
            for row in events:
                day = row["day"]
                for address in {row["from"], row["to"]} - {ZERO}:
                    counts[address] += 1
                for address, value in event_moves(row):
                    total[address] += value
                    history[address][day] += value
                    peaks[address] = max(peaks[address], total[address])
                    if address in MAPPED:
                        adjustment[day][address] -= value
            combined.update(total)
            self.balances[name] = history
            self.event_peaks[name], self.transfer_counts[name] = peaks, counts
            for day, owner, value in attributed_moves(events):
                mint_burn[day][owner] += value
        excluded = MAPPED | ROUTING | {WALLETS["bridge"].lower(), "supply"}
        self.top = {owner: value for owner, value in combined.most_common()
                    if owner not in excluded and value > 0}
        self.top = dict(list(self.top.items())[:10])
        self.flow = {}
        self.window = {}
        first_day = min(pd.Timestamp(day) for day in mint_burn)
        days = pd.date_range(min(first_day, calendar[0]), calendar[-1])
        for adjusted in (False, True):
            by_day = {day: values.copy() for day, values in mint_burn.items()}
            if adjusted:
                for day, values in adjustment.items():
                    by_day.setdefault(day, Counter()).update(values)
            grouped = pd.DataFrame(0, index=days, columns=GROUPS, dtype="int64")
            for day, values in by_day.items():
                for owner, value in values.items():
                    grouped.at[day, self.group(owner)] += value
            self.flow[adjusted] = grouped.cumsum().reindex(calendar).diff(5) / 1e15
            self.window[adjusted] = by_day

    def group(self, owner):
        if owner in MAPPED:
            return GROUPS[0]
        if owner in ROUTING:
            return GROUPS[1]
        return GROUPS[2] if owner in self.top else GROUPS[3]

    def variance(self, rows, *, adjusted):
        components = self.flow[adjusted].loc[rows.index]
        total = rows["flow"]
        np.testing.assert_allclose(components.sum(axis=1), total, atol=2e-15, rtol=0)
        variance = total.var()
        return {
            "n": len(total), "total_sd_usd_bn": float(total.std()),
            "covariance_share": {column: float(components[column].cov(total) / variance) for column in GROUPS},
            "standalone_variance_over_total": (components.var() / variance).to_dict(),
        }

    def windows(self, rows, *, adjusted):
        output = []
        for day in rows["flow"].abs().nlargest(5).index:
            start = self.calendar[self.calendar.get_loc(day) - 5]
            dates = pd.date_range(start, day)
            amounts = Counter()
            for date in dates[1:]:
                amounts.update(self.window[adjusted].get(str(date.date()), {}))
            output.append({
                "start_exclusive": str(start.date()), "end": str(day.date()),
                "flow_usd": round(float(rows.at[day, "flow"]) * 1e9, 6),
                "day10_yield_change_bp": float(rows.at[day, "outcome"]),
                "fomc_decisions_in_window": dates.intersection(FOMC_DAYS).strftime("%Y-%m-%d").tolist(),
                "counterparties": [{"address": addr, "group": self.group(addr), "flow_usd": value / 1e6}
                                   for addr, value in sorted(amounts.items(), key=lambda item: -abs(item[1]))
                                   if value],
            })
        return output

    def receipt(self):
        histories = {}
        for contract, history in self.balances.items():
            histories[contract] = {}
            for name, address in (TRACKED | {addr: addr for addr in self.top}).items():
                address = address.lower()
                changes = history.get(address, {})
                running = peak = 0
                nonzero = {}
                for day, change in sorted(changes.items()):
                    if change:
                        running += change
                        peak = max(peak, running)
                        nonzero[day] = running
                histories[contract][name] = {
                    "end_raw": running, "peak_daily_raw": peak,
                    "peak_event_raw": self.event_peaks[contract][address],
                    "transfer_log_count": self.transfer_counts[contract][address],
                    "closing_balance_raw_on_change_days": nonzero,
                }
        return {"tracked_addresses": TRACKED, "top_10_unmapped_end_raw_combined": self.top,
                "balance_histories_raw_by_contract": histories}
