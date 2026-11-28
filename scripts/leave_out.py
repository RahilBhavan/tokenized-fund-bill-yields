"""Print the October 2025 and August 2026 leave-out estimates and the Anchorage transfer from committed evidence."""
import argparse
import csv
import json
from pathlib import Path

from scripts.fund_diagnostics import DEPENDENCE_MONTHS, per_100m_outflow

SAMPLES = {"2025-10": "full", "2026-08": "2026"}
TREATMENTS = (("gross", "primary"), ("adjusted for mapped reserves", "net_mapped_reserve"),
              ("adjusted, mint/burn only", "mint_burn_mapped_only"))


def interval(row):
    low, high = row["pointwise95"]
    return f"{row['estimate']:+.2f} [{low:+.2f}, {high:+.2f}]"


def excluding_zero(coefficient):
    low, high = coefficient["pointwise95"]
    return low > 0 or high < 0


def deletion_counts(results):
    """Count single-month deletions whose day-10 negative-slope (outflow) interval excludes zero.

    Returns {(sample, key): (months deleted, months whose deletion excludes zero, those months, all months excluded zero)}."""
    counts = {}
    for sample in ("full", "2026"):
        diagnostics = results["samples"][sample]["exploratory_day10"]
        for _, key in TREATMENTS:
            if key not in diagnostics:
                continue
            by_month = diagnostics[key]["leave_one_month_out"]["by_month"]
            months = sorted(month for month, row in by_month.items()
                            if excluding_zero(row["split"]["coefficients"]["negative"]))
            counts[sample, key] = (len(by_month), len(months), months)
    return counts


def lines(results, daily):
    out = ["Day-10 outflow association, bp per $100M of outflow (pointwise 95% interval)"]
    for month in DEPENDENCE_MONTHS:
        sample = results["samples"][SAMPLES[month]]["exploratory_day10"]
        for label, key in TREATMENTS:
            row = sample[key]["leave_one_month_out"]["month_dependence"][month]["outflow_per_100m"]
            out.append(f"{SAMPLES[month]:>4} sample, {label:<28} all months {interval(row['all_months'])}"
                       f" | {month} left out {interval(row['left_out'])}")
    out.append("Single-month deletions (day-10 outflow interval excludes zero)")
    for (sample, key), (total, kept, months) in deletion_counts(results).items():
        label = next(name for name, treatment in TREATMENTS if treatment == key)
        listed = ", ".join(months) if kept < 6 else "see by_month"
        out.append(f"{sample:>4} sample, {label:<28} {kept} of {total} deletions: {listed}")
    top = results["samples"]["full"]["exploratory_day10"]["net_mapped_reserve"]["largest_outflow_windows"][0]
    out.append(f"Largest adjusted full-sample outflow window: {top['end']}, {top['flow_usd'] / 1e6:,.1f} $M, "
               f"day-10 yield change {top['day10_yield_change_bp']:+.1f} bp")
    for entry in top["counterparties"][:2]:
        out.append(f"  {entry['address']} ({entry['group']}): {entry['flow_usd'] / 1e6:+,.1f} $M")
    before, after = (next(row for row in daily if row["date"] == day) for day in ("2025-10-12", "2025-10-13"))
    out.append("UTC closes 2025-10-12 to 2025-10-13: gross supply change "
               f"{(float(after['gross_supply_usd']) - float(before['gross_supply_usd'])) / 1e6:+,.1f} $M, "
               f"Anchorage balance change "
               f"{(float(after['anchorage_balance_usd']) - float(before['anchorage_balance_usd'])) / 1e6:+,.1f} $M")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=Path("evidence/fund-results.json"))
    parser.add_argument("--daily", type=Path, default=Path("evidence/buidl-ethereum-daily.csv"))
    args = parser.parse_args()
    with args.daily.open() as handle:
        daily = list(csv.DictReader(handle))
    print("\n".join(lines(json.loads(args.results.read_text()), daily)))


if __name__ == "__main__":
    main()
