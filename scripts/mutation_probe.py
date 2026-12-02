"""Single-line mutation probe for the published estimates and audit counts.

Applies each mutant to a scratch copy, runs the unit suite and reports killed or SURVIVED.
Group r6 holds the audit-field, trim, label and mint/burn mutants the round-6 reviewer found surviving, plus
mutants of the round-6 additions. Group r5 holds the eight mutants the round-5 reviewer found surviving. Group r4 holds the seven that
round 4 listed (all killed since the round-4 repair). Group x adds further published-number rules.
Usage: python3 scripts/mutation_probe.py [--only GROUP]   (exits 1 if any mutant survives or cannot apply)"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P, D, E = "scripts/projections.py", "scripts/fund_diagnostics.py", "scripts/extend.py"
L, F, S, FS = "scripts/leave_out.py", "scripts/figure.py", "scripts/snapshot.py", "scripts/fund_snapshot.py"
# (name, file, old text, new text, group)
MUTANTS = [
    ("figure word limit > 20 to > 21", F, "if words > 20:", "if words > 21:", "r7"),
    ("figure contrast < 4.5 to < 1.0", F, "if contrast < 4.5:", "if contrast < 1.0:", "r7"),
    ("figure clipped upper bound dropped", F, "if bounds[0] < x_min or bounds[1] > x_max:", "if bounds[0] < x_min:", "r7"),
    ("snapshot HTTP status != 200 dropped", S, 'if record.get("url") != url or record.get("http_status") != 200:', 'if record.get("url") != url:', "r7"),
    ("fund_snapshot UTC day cutoff > to >=", FS, 'if int(current["timestamp"], 16) > cutoff:', 'if int(current["timestamp"], 16) >= cutoff:', "r7"),
    ("HAC df guard <= to <", P, "if len(score) <= max(k, lags):", "if len(score) < max(k, lags):", "r7"),
    ("leave_out counterparty slice [:2] to [:1]", L, 'for entry in top["counterparties"][:2]:', 'for entry in top["counterparties"][:1]:', "r7"),
    ("same_day_wallet_subtraction drops mapped", E, '"same_day_wallet_subtraction": observed["supply"] - mapped,', '"same_day_wallet_subtraction": observed["supply"],', "r7"),
    ("trim cutoff quantile .99 to .98", E, "quantile(0.99) if trim", "quantile(0.98) if trim", "r6"),
    ("trim keeps rows strictly below the cutoff", E, 'frame["flow"].abs() <= cutoff', 'frame["flow"].abs() < cutoff', "r6"),
    ("NBER share denominator 15.6e9 to 15.0e9", E, '"gross"] / 15.6e9)', '"gross"] / 15.0e9)', "r6"),
    ("NBER share uses May 5 close", E, 'series.loc["2026-05-04", "gross"] / 15.6e9', 'series.loc["2026-05-05", "gross"] / 15.6e9', "r6"),
    ("ambiguous days > to >=", E, "(ambiguity > 0).sum()", "(ambiguity >= 0).sum()", "r6"),
    ("peak allocation range max to min", E, "ambiguity.max() / 1e6", "ambiguity.min() / 1e6", "r6"),
    ("slope_range minimum label uses the upper bound", D,
     'low = min(by_month, key=lambda month: by_month[month]["pointwise95"][0])', 'low = min(by_month, key=lambda month: by_month[month]["pointwise95"][1])', "r6"),
    ("slope_range maximum label uses the lower bound", D,
     'high = max(by_month, key=lambda month: by_month[month]["pointwise95"][1])', 'high = max(by_month, key=lambda month: by_month[month]["pointwise95"][0])', "r6"),
    ("slope_range estimates reversed", D, '"estimates": [min(estimates), max(estimates)],', '"estimates": [max(estimates), min(estimates)],', "r6"),
    ("mint/burn-only removes the wrong group", E, 'stocks[False]["mapped_reserve"]', 'stocks[False]["issuer_routing"]', "r6"),
    ("mint/burn-only uses the adjusted stock", E, 'stocks[False]["mapped_reserve"]', 'stocks[True]["mapped_reserve"]', "r6"),
    ("deletion count requires both bounds", L, "return low > 0 or high < 0", "return low > 0 and high < 0", "r6"),
    ("deletion count counts a bound at zero", L, "return low > 0 or high < 0", "return low >= 0 or high < 0", "r6"),
    ("p-value divisor sqrt(2) to 2", P, "erfc(abs(b/s)/sqrt(2))", "erfc(abs(b/s)/2)", "r5"),
    ("counterparty window start -5 to -4", D, "self.calendar.get_loc(day) - 5]", "self.calendar.get_loc(day) - 4]", "r5"),
    ("transfer-date sensitivity uses mapped lots", E,
     '"redemption_transfer_date": observed["supply"] - mapped - pending["total"],',
     '"redemption_transfer_date": observed["supply"] - mapped - pending["mapped"],', "r5"),
    ("mapped_positive_closing_days > to >=", E, '(pending["mapped"] > 0).sum()', '(pending["mapped"] >= 0).sum()', "r5"),
    ("active_weekdays > to >=", E, '> 1e6).sum()', '>= 1e6).sum()', "r5"),
    ("flow_sd ddof 1 to 0", P, "x_raw.std(ddof=1)", "x_raw.std(ddof=0)", "r5"),
    ("hac_lags label h+1 to h", P, '"hac_lags": h + 1,', '"hac_lags": h,', "r5"),
    ("signed() epsilon on the positive part", P, "np.maximum(values, 0)", "np.maximum(values, 1e-12)", "r5"),
    ("equality difference score minus to plus", P, "scores[:, 0] - scores[:, 1]))", "scores[:, 0] + scores[:, 1]))", "r4"),
    ("interval upper bound uses 1.96", P, "float(b+Z95*s)", "float(b+1.96*s)", "r4"),
    ("FOMC window six closes to five", D, "TREATMENT_WEEKDAYS = 6", "TREATMENT_WEEKDAYS = 5", "r4"),
    ("lead placebo shift 16 to 15", D, "LEAD_PLACEBO_SHIFT = 16", "LEAD_PLACEBO_SHIFT = 15", "r4"),
    ("lag placebo shift 10 to 11", D, "LAG_PLACEBO_SHIFT = 10", "LAG_PLACEBO_SHIFT = 11", "r4"),
    ("FIFO consumes newest lot first", D, "origin, lot = pending.popleft()", "origin, lot = pending.pop()", "r4"),
    ("redemption lag off by one day", D, 'pd.Timestamp(origin["day"])).days', 'pd.Timestamp(origin["day"])).days + 1', "r4"),
    ("p-value drops the absolute value", P, "erfc(abs(b/s)/sqrt(2))", "erfc((b/s)/sqrt(2))", "x"),
    ("counterparty window includes start close", D, "for date in dates[1:]:", "for date in dates:", "x"),
    ("mapped redemption upper bound uncapped", D, "maximum = min(maximum, total[REDEMPTION])", "maximum = maximum", "x"),
    ("per-$100M conversion sign", D, '{"estimate": -coefficient["estimate"] / 10,', '{"estimate": coefficient["estimate"] / 10,', "x"),
    ("per-$100M conversion scale", D, "-high / 10, -low / 10]", "-high / 100, -low / 100]", "x"),
    ("leave-out month key dropped", D, "if month not in leave_out:\n            continue", "if False:\n            continue", "x"),
    ("fixed-b uses hac_lags not +1", D, 'b = (result["hac_lags"] + 1) / result["n"]', 'b = result["hac_lags"] / result["n"]', "x"),
    ("redemption transfer-date column uses mapped", E,
     '"redemption_wallet_usd": pending["total"],', '"redemption_wallet_usd": pending["mapped"],', "x"),
]


def main(only=None, repo=ROOT):
    repo = Path(repo)
    results = []
    for name, rel, old, new, group in MUTANTS:
        if only and group != only:
            continue
        source = (repo / rel).read_text()
        if old not in source:
            results.append((name, group, "NOT APPLIED"))
            continue
        with tempfile.TemporaryDirectory(prefix="mutant-") as tmp:
            work = Path(tmp) / "repo"
            shutil.copytree(repo, work, ignore=shutil.ignore_patterns("data", ".git", "__pycache__", ".venv"))
            if (repo / "data").exists():
                (work / "data").symlink_to((repo / "data").resolve())
            (work / rel).write_text(source.replace(old, new, 1))
            run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                                 cwd=work, capture_output=True, text=True)
            results.append((name, group, "killed" if run.returncode else "SURVIVED"))
    for group in ("r7", "r6", "r5", "r4", "x"):
        rows = [r for r in results if r[1] == group]
        if rows:
            print(f"group {group}: killed {sum(r[2] == 'killed' for r in rows)}/{len(rows)}")
    for name, group, status in results:
        print(f"{status:11} {group:3} {name}")
    return int(any(r[2] != "killed" for r in results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", choices=("r7", "r6", "r5", "r4", "x"))
    sys.exit(main(parser.parse_args().only))
