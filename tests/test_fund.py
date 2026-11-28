"""Fund archive integrity and an end-to-end synthetic signed treatment."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts import extend, fund_snapshot as funds, replicate
from scripts.fund_diagnostics import Counterparties, redemption_lots
from scripts.snapshot import FRED, digest

INVESTOR = "0x" + "1" * 40


def dump(path, obj):
    path.write_text(json.dumps(obj))


def event(day="2024-03-04", sender=funds.ZERO, receiver=INVESTOR, value=100, *, index=0):
    return {"day": day, "block": int(day.replace("-", "")), "index": index,
            "from": sender, "to": receiver, "value": value}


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
        panel = extend.contract_ledger(rows, raw_units=True)
        for day in ("2024-03-03", "2024-03-04", "2024-03-06", "2024-03-07"):
            self.assertEqual(panel.loc[day].to_dict(), funds.ledger(rows, day, funds.WALLETS | {"redemption": funds.REDEMPTION}))

    def test_redemption_fifo_from_mixed_senders_in_chain_order(self):
        mapped = funds.WALLETS["grove"].lower()
        day, later = "2024-03-05", "2024-03-06"
        rows = [
            event(sender=funds.ZERO, receiver=mapped, value=60),
            event(sender=funds.ZERO, receiver=INVESTOR, value=90, index=1),
            event(day, mapped, funds.REDEMPTION, 60, index=4),
            event(day, INVESTOR, funds.REDEMPTION, 90, index=8),
            event(day, funds.REDEMPTION, funds.ZERO, 100, index=11),
            event(later, funds.REDEMPTION, funds.ZERO, 50),
        ]
        debits = [(row["day"], [(origin["from"], value) for origin, value in lots])
                  for row, lots in redemption_lots(reversed(rows)) if lots]
        self.assertEqual(debits, [(day, [(mapped, 60), (INVESTOR, 40)]), (later, [(INVESTOR, 50)])])
        counterparties = Counterparties({"buidl": rows}, extend.FUND_GRID, extend.DAILY)
        self.assertEqual(counterparties.pending["buidl"].loc[day].tolist(), [50, 0])
        self.assertEqual(counterparties.redemption_bounds["buidl"].loc[day].tolist(), [0, 50])
        self.assertEqual(counterparties.redemption["buidl"]["mixed_mapped_unmapped_burns"], 1)
        self.assertEqual(counterparties.stocks[True].loc[day].sum(), 50)
        self.assertEqual(counterparties.window[True][day][mapped], 0)

    def test_redemption_delayed_burn_keeps_mapped_inventory_out_of_adjusted_supply(self):
        mapped = funds.WALLETS["spark"].lower()
        rows = [
            event(receiver=mapped, value=60),
            event("2024-03-05", mapped, funds.REDEMPTION, 60),
            event("2024-03-06", funds.REDEMPTION, funds.ZERO, 60),
        ]
        counterparties = Counterparties({"buidl": rows}, extend.FUND_GRID, extend.DAILY)
        days = slice("2024-03-04", "2024-03-06")
        self.assertEqual(counterparties.stocks[False].loc[days].sum(axis=1).tolist(), [60, 60, 0])
        self.assertEqual(counterparties.stocks[True].loc[days].sum(axis=1).tolist(), [0, 0, 0])
        self.assertEqual(counterparties.pending["buidl"].loc[days, "mapped"].tolist(), [0, 60, 0])

    def test_redemption_nonburn_debits_and_incomplete_history(self):
        mapped = funds.WALLETS["spark"].lower()
        rows = [
            event(receiver=mapped),
            event("2024-03-05", mapped, funds.REDEMPTION, 100),
            event("2024-03-06", funds.REDEMPTION, funds.REDEMPTION, 100),
            event("2024-03-07", funds.REDEMPTION, mapped, 25),
            event("2024-03-08", funds.REDEMPTION, funds.ZERO, 75),
        ]
        counterparties = Counterparties({"buidl": rows}, extend.FUND_GRID, extend.DAILY)
        self.assertEqual(counterparties.pending["buidl"].loc["2024-03-07"].tolist(), [75, 75])
        self.assertEqual(counterparties.redemption["buidl"]["nonburn_debited_raw"], 25)
        self.assertEqual(counterparties.redemption["buidl"]["mapped_burned_raw"], 75)
        self.assertTrue((counterparties.stocks[True].sum(axis=1) == 0).all())
        with self.assertRaisesRegex(ValueError, "exceeds the observed lot inventory"):
            list(redemption_lots(rows[2:]))
        with self.assertRaisesRegex(ValueError, "Duplicate log position"):
            list(redemption_lots(rows[:1] * 2))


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
            mapped = funds.WALLETS["grove"].lower()
            amount = 200 * 10**12
            routed = [
                event("2026-09-14", funds.ZERO, mapped, amount),
                event("2026-09-16", mapped, funds.REDEMPTION, amount),
                event("2026-09-17", funds.REDEMPTION, funds.ZERO, amount),
            ]
            transfers = raw / "transfers.json"
            dump(transfers, {"buidl": events, "buidl_i": routed})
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
                output = raw / "daily.csv"
                result = extend.fund_analysis(raw, output)
                daily = pd.read_csv(output, index_col="date")
            self.assertEqual(result["coverage"]["daily_data_sha256"], digest(output))
            self.assertEqual(result["coverage"]["transfer_counts"], {"buidl": len(events), "buidl_i": len(routed)})
            self.assertEqual(daily.at["2026-09-16", "mapped_redemption_fifo_usd"], 200e6)
            self.assertEqual(daily.at["2026-09-17", "mapped_redemption_fifo_usd"], 0)
            np.testing.assert_array_equal(
                daily["adjusted_supply_usd"].reindex(extend.FUND_GRID.strftime("%Y-%m-%d")), changes.cumsum() / 1e6)
            gross = pd.Series(changes.cumsum(), index=extend.FUND_GRID).diff(5) / 1e15
            for (start, sample), removed in zip((("2024-03-01", result["samples"]["full"]), ("2026-01-01", result["samples"]["2026"])), (8, 3)):
                magnitude = gross.loc[start:].abs()
                above = int((magnitude > magnitude.quantile(0.99)).sum())
                self.assertEqual(above, removed)
                primary, trimmed = (sample["scenarios"][label][10]["n"] for label in ("primary", "trim_largest_one_percent"))
                self.assertEqual(primary - trimmed, above)
            for sample in result["samples"].values():
                self.assertEqual(len(sample["exploratory_linear_paths"]["primary"]), 41)
                impact = sample["scenarios"]["net_mapped_reserve"][0]["coefficients"]
                self.assertAlmostEqual(impact["positive"]["estimate"], -3, delta=0.03)
                self.assertAlmostEqual(impact["negative"]["estimate"], 6, delta=0.03)
                self.assertAlmostEqual(impact["difference"]["estimate"], -9, delta=0.06)
                groups = sample["exploratory_day10"]["net_mapped_reserve"]["concentration"]["covariance_share"]
                self.assertAlmostEqual(groups["top_10_unmapped"], 1.0)
