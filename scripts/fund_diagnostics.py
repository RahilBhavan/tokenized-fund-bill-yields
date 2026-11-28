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


def slope_range(by_month):
    """Range of leave-one-month-out estimates and the months behind the extreme pointwise bounds."""
    low = min(by_month, key=lambda month: by_month[month]["pointwise95"][0])
    high = max(by_month, key=lambda month: by_month[month]["pointwise95"][1])
    estimates = [row["estimate"] for row in by_month.values()]
    return {
        "estimates": [min(estimates), max(estimates)],
        "minimum_lower95": by_month[low]["pointwise95"][0], "month_of_minimum_lower95": low,
        "maximum_upper95": by_month[high]["pointwise95"][1], "month_of_maximum_upper95": high,
    }


DEPENDENCE_MONTHS = ("2025-10", "2026-08")  # the October 2025 Anchorage transfer and the August 2026 outflows


def per_100m_outflow(coefficient):
    """Convert a negative-flow slope in bp per $1B of flow to bp per $100M of outflow, with its interval."""
    low, high = coefficient["pointwise95"]
    return {"estimate": -coefficient["estimate"] / 10, "pointwise95": [-high / 10, -low / 10]}


def month_dependence(base, leave_out, months=DEPENDENCE_MONTHS):
    """Day-10 outflow and inflow slopes with all months and with one month left out (bp per $1B and per $100M)."""
    output = {}
    for month in months:
        if month not in leave_out:
            continue
        rows = {}
        for sign in ("positive", "negative"):
            kept = leave_out[month]["split"]["coefficients"][sign]
            rows[sign] = {"all_months": base["split"]["coefficients"][sign], "left_out": kept}
        rows["outflow_per_100m"] = {
            "all_months": per_100m_outflow(base["split"]["coefficients"]["negative"]),
            "left_out": per_100m_outflow(leave_out[month]["split"]["coefficients"]["negative"]),
        }
        output[month] = rows
    return output


TREATMENT_WEEKDAYS = 6  # a day-t row's flow window is the five weekday changes ending at t, so six dated closes
LEAD_PLACEBO_SHIFT = 16  # flow dated t+11 to t+16 (the five-weekday change ending at t+16)
LAG_PLACEBO_SHIFT = 10   # flow dated t-15 to t-10


def decision_days_in_window(calendar, decision_days=FOMC_DAYS):
    """Flag each calendar weekday whose six-close treatment window includes a decision date."""
    flags = pd.Series(calendar.isin(decision_days), index=calendar)
    return flags.rolling(TREATMENT_WEEKDAYS, min_periods=1).max().astype(bool)


def lead_placebo(rows, flow):
    return rows.assign(flow=flow.shift(-LEAD_PLACEBO_SHIFT)).dropna()


def lag_placebo(rows, flow):
    return rows.assign(flow=flow.shift(LAG_PLACEBO_SHIFT)).dropna()


def day10_checks(rows, flow, calendar):
    decision_days = pd.Series(calendar.isin(FOMC_DAYS), index=calendar)
    inside = decision_days_in_window(calendar).reindex(rows.index)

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
    pooled = {month: row["linear"]["coefficients"]["flow"] for month, row in leave_out.items()}
    max_upper_month = max(pooled, key=lambda month: pooled[month]["pointwise95"][1])
    split_slopes = {
        sign: slope_range({month: row["split"]["coefficients"][sign] for month, row in leave_out.items()})
        for sign in ("positive", "negative")
    }
    return {
        "fomc_source": FOMC_SOURCE, "fomc_dates": FOMC_DAYS.strftime("%Y-%m-%d").tolist(),
        "fomc_treatment_exclusion": fit(rows.loc[~inside]),
        "fomc_excluded_rows": int(inside.sum()),
        "fomc_day_dummy": fit(rows.assign(fomc_day=decision_days.astype(int))),
        "placebo_post_outcome_t11_to_t16": fit(lead_placebo(rows, flow)),
        "placebo_pre_treatment_tminus15_to_tminus10": fit(lag_placebo(rows, flow)),
        "fixed_b_bartlett": fixed_b | {"source": FIXED_B_SOURCE},
        "leave_one_month_out": {
            "estimates": [min(row["estimate"] for row in differences), max(row["estimate"] for row in differences)],
            "minimum_lower95": min(row["pointwise95"][0] for row in differences),
            "pooled": {
                "estimates": [min(row["estimate"] for row in pooled.values()),
                              max(row["estimate"] for row in pooled.values())],
                "maximum_upper95": pooled[max_upper_month]["pointwise95"][1],
                "month_of_maximum_upper95": max_upper_month,
            },
            "split_slopes": split_slopes,
            "month_dependence": month_dependence(base, leave_out),
            "by_month": leave_out,
        },
    }


def redemption_lots(events):
    """Yield each transfer with the FIFO lots it debits from redemption custody."""
    pending = deque()
    previous = (-1, -1)
    previous_day = ""
    for event in sorted(events, key=lambda row: (row["block"], row["index"])):
        key = event["block"], event["index"]
        if key <= previous or event["day"] < previous_day:
            raise ValueError("Duplicate log position or inconsistent UTC transfer dates")
        previous, previous_day = key, event["day"]
        sender, receiver, value = event["from"], event["to"], event["value"]
        if value < 0:
            raise ValueError("Negative transfer value")
        debits = []
        if value and sender != receiver:
            if receiver == REDEMPTION:
                pending.append((event, value))
            if sender == REDEMPTION:
                left = value
                while left and pending:
                    origin, lot = pending.popleft()
                    amount = min(left, lot)
                    debits.append((origin, amount))
                    if lot > amount:
                        pending.appendleft((origin, lot - amount))
                    left -= amount
                if left:
                    raise ValueError("Redemption debit exceeds the observed lot inventory")
        yield event, debits


class Counterparties:
    """Reconcile redemption custody, burn attribution and adjusted flow per contract."""

    def __init__(self, contracts, calendar, days):
        self.calendar = calendar
        self.balances = {}
        self.event_peaks = {}
        self.transfer_counts = {}
        self.redemption = {}
        self.pending = {}
        self.redemption_bounds = {}
        mint_burn, adjustment = defaultdict(Counter), defaultdict(Counter)
        combined = Counter()
        for name, events in contracts.items():
            total = Counter()
            history = defaultdict(Counter)
            peaks, counts = Counter(), Counter()
            queue = Counter()
            pending_at_close = {}
            bounds_at_close = {}
            minimum = maximum = 0
            audit = Counter(dict.fromkeys((
                "incoming_lots", "burns", "burned_raw", "mapped_burned_raw",
                "mixed_sender_burns", "mixed_mapped_unmapped_burns",
                "overnight_mapped_burned_raw", "max_mapped_lag_calendar_days",
                "nonburn_debits", "nonburn_debited_raw",
            ), 0))
            for row, debits in redemption_lots(events):
                day = row["day"]
                sender, receiver, value = row["from"], row["to"], row["value"]
                for address in {sender, receiver} - {ZERO}:
                    counts[address] += 1
                for address, change in event_moves(row):
                    total[address] += change
                    history[address][day] += change
                    peaks[address] = max(peaks[address], total[address])
                    if address in MAPPED:
                        adjustment[day][address] -= change
                if sender == ZERO:
                    mint_burn[day][receiver] += value
                if receiver == ZERO and sender != REDEMPTION:
                    mint_burn[day][sender] -= value
                if receiver == REDEMPTION and sender != REDEMPTION and value:
                    owner = REDEMPTION if sender == ZERO else sender
                    queue[owner] += value
                    audit["incoming_lots"] += 1
                    if owner in MAPPED:
                        adjustment[day][owner] -= value
                        minimum += value
                        maximum += value
                if debits:
                    # Any ordering can consume at most value of mapped inventory.
                    # The remaining mapped amount cannot exceed the remaining total.
                    minimum = max(0, minimum - value)
                    maximum = min(maximum, total[REDEMPTION])
                    if receiver == ZERO:
                        owners = {origin["from"] for origin, _ in debits}
                        audit["burns"] += 1
                        audit["burned_raw"] += value
                        audit["mixed_sender_burns"] += len(owners) > 1
                        audit["mixed_mapped_unmapped_burns"] += bool(owners & MAPPED and owners - MAPPED)
                    else:
                        audit["nonburn_debits"] += 1
                        audit["nonburn_debited_raw"] += value
                    for origin, amount in debits:
                        owner = REDEMPTION if origin["from"] == ZERO else origin["from"]
                        queue[owner] -= amount
                        if receiver == ZERO:
                            mint_burn[day][owner] -= amount
                        if owner in MAPPED:
                            adjustment[day][owner] += amount
                            if receiver == ZERO:
                                lag = (pd.Timestamp(day) - pd.Timestamp(origin["day"])).days
                                audit["mapped_burned_raw"] += amount
                                audit["overnight_mapped_burned_raw"] += amount if lag else 0
                                audit["max_mapped_lag_calendar_days"] = max(
                                    lag, audit["max_mapped_lag_calendar_days"])
                if REDEMPTION in (sender, receiver):
                    mapped = sum(queue[owner] for owner in MAPPED)
                    if queue.total() != total[REDEMPTION] or not minimum <= mapped <= maximum:
                        raise ValueError("Redemption lots do not reconcile to the transfer ledger")
                    pending_at_close[day] = [queue.total(), mapped]
                    bounds_at_close[day] = [minimum, maximum]
            combined.update(total)
            self.balances[name] = history
            self.event_peaks[name], self.transfer_counts[name] = peaks, counts
            for records, columns, destination in (
                (pending_at_close, ["total", "mapped"], self.pending),
                (bounds_at_close, ["minimum", "maximum"], self.redemption_bounds),
            ):
                frame = pd.DataFrame.from_dict(records, orient="index", columns=columns, dtype="int64")
                frame.index = pd.to_datetime(frame.index)
                destination[name] = frame.reindex(days, method="ffill", fill_value=0)
            self.redemption[name] = dict(audit)

        excluded = MAPPED | ROUTING | {WALLETS["bridge"].lower(), "supply"}
        self.top = {owner: value for owner, value in combined.most_common()
                    if owner not in excluded and value > 0}
        self.top = dict(list(self.top.items())[:10])
        self.stocks = {}
        self.window = {}
        for adjusted in (False, True):
            by_day = {day: values.copy() for day, values in mint_burn.items()}
            if adjusted:
                for day, values in adjustment.items():
                    by_day.setdefault(day, Counter()).update(values)
            grouped = pd.DataFrame(0, index=days, columns=GROUPS, dtype="int64")
            for day, values in by_day.items():
                for owner, value in values.items():
                    grouped.at[day, self.group(owner)] += value
            self.stocks[adjusted] = grouped.cumsum()
            self.window[adjusted] = by_day

    def group(self, owner):
        if owner in MAPPED:
            return GROUPS[0]
        if owner in ROUTING:
            return GROUPS[1]
        return GROUPS[2] if owner in self.top else GROUPS[3]

    def variance(self, rows, *, adjusted):
        components = (self.stocks[adjusted].reindex(self.calendar).diff(5) / 1e15).loc[rows.index]
        total = rows["flow"]
        np.testing.assert_allclose(components.sum(axis=1), total, atol=2e-15, rtol=0)
        variance = total.var()
        return {
            "n": len(total), "total_sd_usd_bn": float(total.std()),
            "covariance_share": {column: float(components[column].cov(total) / variance) for column in GROUPS},
            "standalone_variance_over_total": (components.var() / variance).to_dict(),
        }

    def windows(self, rows, *, adjusted, outflows=False):
        output = []
        ranked = (-rows["flow"] if outflows else rows["flow"].abs()).nlargest(5)
        for day in ranked.index:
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
