"""Fund archive integrity and an end-to-end synthetic signed treatment."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts import extend, fund_snapshot as funds, replicate
from scripts.fund_diagnostics import attributed_moves
from scripts.snapshot import FRED, digest

INVESTOR = "0x" + "1" * 40


def dump(path, obj):
    path.write_text(json.dumps(obj))


def event(day="2024-03-04", sender=funds.ZERO, receiver=INVESTOR, value=100):
    return {"day": day, "from": sender, "to": receiver, "value": value}


class TransferFailures(unittest.TestCase):
    def test_repeated_cursor(self):
        with TemporaryDirectory() as root, patch.object(funds, "load_url", return_value={
            "items": [], "next_page_params": {"block_number": 11, "index": 0},
        }):
            with self.assertRaisesRegex(ValueError, "Explorer repeated a transfer cursor"):
                funds.transfer_history("token", Path(root), 10)

    def test_duplicate_index_and_wrong_decimals(self):
        row = {"from": {"hash": funds.ZERO}, "to": {"hash": INVESTOR},
               "timestamp": "2024-03-05", "block_number": 10, "log_index": 2,
               "transaction_hash": "tx", "total": {"value": "1", "decimals": "6"}}
        for entries in ([row, row], [dict(row, total={"value": "1", "decimals": "18"})]):
            with self.subTest(entries=entries), TemporaryDirectory() as root, patch.object(
                funds, "load_url", return_value={"items": entries},
            ):
                with self.assertRaisesRegex(ValueError, "empty, duplicate, or non-six-decimal transfers"):
                    funds.transfer_history("token", Path(root), 10)

    def test_page_budget(self):
        with TemporaryDirectory() as root, patch.object(funds, "MAX_PAGES", 1), patch.object(
            funds, "load_url", return_value={"items": [], "next_page_params": {"block_number": 10}},
        ):
            with self.assertRaisesRegex(ValueError, "Transfer history exceeded the fixed page budget"):
                funds.transfer_history("token", Path(root), 10)

    def test_archive_digest(self):
        with TemporaryDirectory() as root:
            raw = Path(root)
            dump(raw / "transfers.json", {})
            receipt = raw / "pin.json"
            dump(receipt, {"history_sha256": "wrong"})
            with patch.object(extend, "FUND_RECEIPT", receipt):
                with self.assertRaisesRegex(ValueError, "Transfer archive differs from the pinned receipt"):
                    extend.read_funds(raw)

    def test_macro_receipt_digest(self):
        with TemporaryDirectory() as root:
            raw = Path(root)
            url = "https://example.org/macro"
            dump(raw / "input.json", {})
            dump(raw / "receipt.json", {"input.json": {"url": url, "http_status": 200, "sha256": "wrong"}})
            with patch.object(extend, "macro_urls", return_value={"input.json": url}):
                with self.assertRaisesRegex(ValueError, "input.json: fund macro capture differs from its local receipt"):
                    extend.macro_panel(raw)

    def test_archive_state_mismatches(self):
        for supply, message in ((101, "event supply 100 != RPC 101"),
                                (100, "event balance for anchorage does not match RPC")):
            def mock_call(token, selector, block):
                return {"0x18160ddd": supply, "0x313ce567": 6}.get(selector, 1)

            with self.subTest(supply=supply), TemporaryDirectory() as root, patch.multiple(
                funds, ANCHORS=(funds.END,), day_block=lambda _: {"number": 100},
                transfer_history=lambda *args: [event()], integer_call=mock_call,
            ):
                with self.assertRaisesRegex(ValueError, message):
                    funds.capture_chain(Path(root), discover=True)

    def test_inconsistent_ledger_and_shared_event_accounting(self):
        with self.assertRaisesRegex(ValueError, "Inconsistent supply or identified balances"):
            extend.contract_ledger([event(sender=INVESTOR, receiver=funds.ZERO)])
        owner = funds.WALLETS["anchorage"].lower()
        with self.assertRaisesRegex(ValueError, "Inconsistent supply or identified balances"):
            extend.contract_ledger([event(sender=INVESTOR, receiver=owner)])
        with self.assertRaisesRegex(ValueError, "Transfer lies outside the pinned sample"):
            extend.contract_ledger([event(day="2024-01-01")])
        rows = [event(), event("2024-03-05", INVESTOR, owner, 60), event("2024-03-07", owner, funds.ZERO, 10)]
        panel = extend.contract_ledger(rows)
        for day in ("2024-03-03", "2024-03-04", "2024-03-06", "2024-03-07"):
            self.assertEqual((panel.loc[day] * 1e6).round().astype(int).to_dict(), funds.ledger(rows, day))

    def test_redemption_fifo_partial_and_combined_burn(self):
        other = "0x" + "2" * 40
        day = "2024-03-05"
        rows = [event(sender=INVESTOR, receiver=funds.REDEMPTION, value=60),
                event(sender=other, receiver=funds.REDEMPTION, value=90),
                event(day, funds.REDEMPTION, funds.ZERO, 100),
                event(day, funds.REDEMPTION, funds.ZERO, 50)]
        self.assertEqual(list(attributed_moves(rows)), [(day, INVESTOR, -60), (day, other, -40), (day, other, -50)])


class FundIntegration(unittest.TestCase):
    def test_transfers_and_macro_archive_recover_known_signed_slopes(self):
        with TemporaryDirectory() as root:
            raw = Path(root)
            macro = raw / "macro"
            macro.mkdir()
            dates = pd.date_range("2024-02-01", extend.END)
            weekdays = dates[dates.dayofweek < 5]
            rng = np.random.default_rng(202604)
            changes = rng.integers(-70, 80, len(extend.FUND_GRID)) * 10**12
            changes[0] = 10**15
            self.assertTrue((changes.cumsum() > 0).all())
            events = [event(str(day.date()), funds.ZERO if change >= 0 else INVESTOR,
                            INVESTOR if change >= 0 else funds.ZERO, int(abs(change)))
                      for day, change in zip(extend.FUND_GRID, changes, strict=True)]
            transfers = raw / "transfers.json"
            dump(transfers, {"buidl": events, "buidl_i": []})
            pin = raw / "pin.json"
            dump(pin, {"history_sha256": digest(transfers), "tokens": funds.TOKENS})
            flow = pd.Series(changes.cumsum(), index=extend.FUND_GRID).diff(5).reindex(weekdays).fillna(0) / 1e15
            noise = rng.normal(0, 0.005, len(weekdays))
            outcome = -3 * flow.clip(lower=0) + 6 * flow.clip(upper=0) + noise
            for name in FRED:
                values = (5 + outcome.cumsum() / 100 if name == "DGS3MO" else rng.uniform(2, 6, len(weekdays)))
                pd.DataFrame({name: values}, index=weekdays).to_csv(macro / f"{name}.csv", index_label="observation_date")
            dump(macro / "crypto-prices.json", {"data": [
                {"asset": coin, "time": f"{day.date()}T00:00:00Z", "PriceUSD": rng.uniform(100, 500)}
                for day in weekdays for coin in ("btc", "eth")]})
            dump(macro / "auctions-direct.json", [
                {"securityTerm": "13-Week", "competitiveAuctionCloseDate": str(day.date()),
                 "grandTotalParAwarded": rng.uniform(1e9, 10e9), "cusip": str(i)}
                for i, day in enumerate(weekdays[::11])])
            dump(macro / "cmc-A-2024-02-01.json", {"data": {"id": 1, "symbol": "A", "quotes": [
                {"timeOpen": str(day.date()), "quote": {"marketCap": value}}
                for day, value in zip(dates, rng.uniform(10e9, 15e9, len(dates)), strict=True)]}})
            urls = {p.name: f"https://example.org/{p.name}" for p in macro.iterdir()}
            dump(macro / "receipt.json", {name: {"url": url, "http_status": 200, "sha256": digest(macro / name)}
                                          for name, url in urls.items()})
            with patch.multiple(extend, FUND_RECEIPT=pin, macro_urls=lambda: urls), patch.multiple(
                replicate, CMC_IDS={"A": 1}, COINS={"A": 1},
            ):
                result = extend.fund_analysis(raw)
            self.assertEqual(result["coverage"]["transfer_counts"], {"buidl": len(events), "buidl_i": 0})
            for sample in result["samples"].values():
                self.assertEqual(len(sample["exploratory_linear_paths"]["primary"]), 41)
                impact = sample["scenarios"]["primary"][0]["coefficients"]
                self.assertAlmostEqual(impact["positive"]["estimate"], -3, delta=0.03)
                self.assertAlmostEqual(impact["negative"]["estimate"], 6, delta=0.03)
                self.assertAlmostEqual(impact["difference"]["estimate"], -9, delta=0.06)
                groups = sample["exploratory_day10"]["primary"]["concentration"]["covariance_share"]
                self.assertAlmostEqual(groups["top_10_unmapped"], 1.0)
