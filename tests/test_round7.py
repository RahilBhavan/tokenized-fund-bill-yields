"""Round-7 repair: figure guards, HTTP status, UTC bisection, HAC boundary, counterparties and clean-clone coverage."""
import csv
from datetime import date
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from matplotlib import pyplot as plt
from matplotlib.font_manager import FontProperties
import numpy as np
import pandas as pd

from scripts import extend, figure, fund_snapshot, leave_out, projections, snapshot
from tests.test_fund import INVESTOR, dump, event

ROOT = Path(__file__).resolve().parents[1]
GROVE = fund_snapshot.WALLETS["grove"].lower()


class FigureGuards(unittest.TestCase):
    def test_verify_layout_rejects_21_words(self):
        fig, _ = plt.subplots(figsize=(6, 4), dpi=100)
        try:
            words = ["word"] * 21
            with self.assertRaisesRegex(ValueError, "Card uses 21 words"):
                figure.verify_layout(fig, words)
        finally:
            plt.close(fig)

    def test_verify_layout_rejects_low_contrast_below_4_5(self):
        fig, _ = plt.subplots(figsize=(6, 4), dpi=100)
        try:
            # #9A9A9A on #F4F5EF has WCAG contrast ~2.55:1 (>= 1.0, < 4.5).
            with patch.object(figure, "INK", "#9A9A9A"):
                with self.assertRaisesRegex(ValueError, "Insufficient text contrast"):
                    figure.verify_layout(fig, ["Valid", "copy"])
        finally:
            plt.close(fig)

    def test_fund_rejects_interval_exceeding_upper_and_lower_x_bounds(self):
        source = json.loads((ROOT / "evidence/fund-results.json").read_text())
        font = FontProperties(fname=figure.FONT_DIR / "IBMPlexSans-Regular.ttf")

        for mutated_bounds in ([0.0, 90.0], [-40.0, 0.0]):
            with self.subTest(bounds=mutated_bounds):
                bad = json.loads(json.dumps(source))
                bad["samples"]["2026"]["scenarios"]["primary"]["10"]["coefficients"]["positive"] = {
                    "estimate": 0.0,
                    "pointwise95": mutated_bounds,
                }
                with self.assertRaisesRegex(ValueError, "Clipped fund interval"):
                    fig, _ = figure.fund(bad, font, font, check=True)
                    plt.close(fig)
                plt.close("all")


class SnapshotAndChainGuards(unittest.TestCase):
    def test_snapshot_verify_rejects_non_200_http_status(self):
        with TemporaryDirectory() as root:
            directory = Path(root)
            inputs = {}
            for name, url in snapshot.INPUTS.items():
                path = directory / name
                path.write_text("{}\n")
                inputs[name] = {
                    "url": url,
                    "http_status": 200,
                    "sha256": snapshot.digest(path),
                }
            first_name = next(iter(snapshot.INPUTS))
            inputs[first_name]["http_status"] = 500
            receipt = directory / "receipt.json"
            receipt.write_text(json.dumps({"inputs": inputs}))
            with self.assertRaisesRegex(ValueError, "URL or HTTP status disagrees"):
                snapshot.verify(directory, receipt=receipt)

    def test_day_block_keeps_block_whose_timestamp_equals_exact_cutoff(self):
        day = "2026-05-04"
        cutoff = (date.fromisoformat(day) - date(1970, 1, 1)).days * 86400 + 86399
        blocks = {
            hex(99): {"timestamp": hex(cutoff - 12), "hash": "0xprev"},
            hex(100): {"timestamp": hex(cutoff), "hash": "0xexact"},
            hex(101): {"timestamp": hex(cutoff + 12), "hash": "0xnext"},
        }

        def fake_rpc(method, params):
            self.assertEqual(method, "eth_getBlockByNumber")
            return blocks[params[0]]

        with patch.object(fund_snapshot, "load_url", return_value={"height": 100}), \
                patch.object(fund_snapshot, "rpc", side_effect=fake_rpc):
            self.assertEqual(fund_snapshot.day_block(day), {"number": 100, "hash": "0xexact"})


class InferenceAndLeaveOutGuards(unittest.TestCase):
    def test_calendar_scores_rejects_exact_df_boundary(self):
        for n_rows, lags, k in ((5, 5, 3), (5, 3, 5)):
            with self.subTest(n_rows=n_rows, lags=lags, k=k):
                score = np.ones((n_rows, 1))
                with self.assertRaisesRegex(ValueError, "Insufficient HAC degrees of freedom"):
                    projections.calendar_scores(score, np.arange(n_rows), n_rows, lags, k)

    def test_leave_out_lines_prints_both_top_counterparties(self):
        results = json.loads((ROOT / "evidence/fund-results.json").read_text())
        with (ROOT / "evidence/buidl-ethereum-daily.csv").open() as handle:
            daily = list(csv.DictReader(handle))
        printed = "\n".join(leave_out.lines(results, daily))
        top = results["samples"]["full"]["exploratory_day10"]["net_mapped_reserve"]["largest_outflow_windows"][0]
        self.assertGreaterEqual(len(top["counterparties"]), 2)
        for entry in top["counterparties"][:2]:
            expected = f"  {entry['address']} ({entry['group']}): {entry['flow_usd'] / 1e6:+,.1f} $M"
            self.assertIn(expected, printed)

    def test_same_day_wallet_subtraction_differs_from_gross_and_pending_adjusted_in_clean_clone(self):
        unit = 10**12  # $1M in 6-decimal units
        archive = {
            "buidl": [
                event("2024-03-04", fund_snapshot.ZERO, GROVE, 6 * unit),
                event("2024-03-04", fund_snapshot.ZERO, INVESTOR, 4 * unit, index=1),
                # Grove sends 4M to redemption custody without burn yet: mapped=2M, pending_mapped=4M.
                event("2024-03-11", GROVE, fund_snapshot.REDEMPTION, 4 * unit),
            ],
            "buidl_i": [
                event("2024-03-04", fund_snapshot.ZERO, INVESTOR, 1 * unit),
            ],
        }
        with TemporaryDirectory() as root:
            raw = Path(root)
            dump(raw / "transfers.json", archive)
            pin = raw / "pin.json"
            dump(pin, {"history_sha256": snapshot.digest(raw / "transfers.json"), "tokens": fund_snapshot.TOKENS})
            with patch.object(extend, "FUND_RECEIPT", pin):
                flows, _, _, _ = extend.read_funds(raw)
        day = pd.Timestamp("2024-03-11")
        # 5-weekday flow from March 4 to March 11: gross=0, same_day_wallet_subtraction=+4M, net_mapped_reserve=0.
        self.assertAlmostEqual(flows.at[day, "gross"], 0.0, places=12)
        self.assertAlmostEqual(flows.at[day, "same_day_wallet_subtraction"], 4e-3, places=12)
        self.assertAlmostEqual(flows.at[day, "net_mapped_reserve"], 0.0, places=12)


if __name__ == "__main__":
    unittest.main()
