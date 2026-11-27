import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts import replicate, snapshot
from scripts.extend import contract_ledger
from scripts.fund_snapshot import WALLETS, ZERO
from scripts.projections import calendar_scores, fit_slopes, signed_iv


def dump(path, payload):
    path.write_text(json.dumps(payload))


class PublicInputTests(unittest.TestCase):
    def test_snapshot_read_failure(self):
        with TemporaryDirectory() as root, patch.object(snapshot, "INPUTS", {"test.json": "https://example.org"}):
            raw = Path(root)
            file = raw / "test.json"
            receipt = raw / "receipt.json"
            file.write_text("original")
            record = {"url": "https://example.org", "http_status": 200, "sha256": snapshot.digest(file)}
            dump(receipt, {"inputs": {file.name: record}})
            snapshot.verify(raw, receipt)
            file.write_text("changed")
            with self.assertRaisesRegex(ValueError, "snapshot SHA-256 mismatch"):
                snapshot.verify(raw, receipt)
            record["url"] = "https://example.net"
            dump(receipt, {"inputs": {file.name: record}})
            with self.assertRaisesRegex(ValueError, "URL or HTTP status disagrees"):
                snapshot.verify(raw, receipt)
            with self.assertRaisesRegex(ValueError, "Missing input directory"):
                snapshot.verify(raw / "missing", receipt)

    def test_cmc_identity_duplicates_and_negative_caps(self):
        with TemporaryDirectory() as root, patch.object(replicate, "CMC_IDS", {"USDT": 825}):
            raw = Path(root)
            row = {"timeOpen": "2024-01-01", "quote": {"marketCap": 10}}
            payload = {"data": {"id": 10, "symbol": "USDT", "quotes": [row]}}
            path = raw / "cmc-USDT-2024-01-01.json"
            dump(path, payload)
            with self.assertRaisesRegex(ValueError, "Wrong CoinMarketCap asset"):
                replicate.market_cap_flow(raw)
            payload["data"].update(id=825, quotes=[row, row])
            dump(path, payload)
            with self.assertRaisesRegex(ValueError, "duplicate market cap date"):
                replicate.market_cap_flow(raw)
            payload["data"]["quotes"] = [row]
            row["quote"]["marketCap"] = -2
            dump(path, payload)
            with self.assertRaisesRegex(ValueError, "missing or negative"):
                replicate.market_cap_flow(raw)

    def test_cmc_observation_fingerprint_ignores_envelope_and_price(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "cmc-USDT-2024-01-01.json"
            row = {"timeOpen": "2024-01-01", "quote": {"marketCap": 10, "close": 1}}
            payload = {"data": {"id": 825, "symbol": "USDT", "quotes": [row]}}
            dump(path, payload)
            initial = snapshot.observation_hash(path)
            row["quote"]["close"] = 0.999
            payload["status"] = {"timestamp": "unrelated"}
            dump(path, payload)
            self.assertEqual(snapshot.observation_hash(path), initial)
            row["quote"]["marketCap"] = 11
            dump(path, payload)
            self.assertNotEqual(snapshot.observation_hash(path), initial)

    def test_tga_stitches_closing_values_and_rejects_labels(self):
        with TemporaryDirectory() as root:
            raw = Path(root)
            dates = pd.bdate_range("2024-01-01", periods=3)
            for day, (key, label) in zip(dates, replicate.TGA_LABELS.items(), strict=True):
                dump(raw / f"treasury-{key}.json", {
                    "data": [{"record_date": str(day.date()), "account_type": label,
                              "open_today_bal": 1000, "close_today_bal": 2000}],
                    "meta": {"total-count": 1},
                })
            self.assertEqual(replicate.treasury_cash(raw, dates).tolist(), [2, 2, 1])
            file = raw / "treasury-closing-tga.json"
            payload = json.loads(file.read_text())
            payload["data"][0]["account_type"] = "Unexpected"
            dump(file, payload)
            with self.assertRaisesRegex(ValueError, "Unexpected or duplicate Treasury cash account"):
                replicate.treasury_cash(raw, dates)

    def test_collinear_controls_and_hac_dof_are_detected(self):
        with self.assertRaisesRegex(ValueError, "Collinear controls"):
            replicate.residualize(np.arange(4), np.ones((4, 2)))
        with self.assertRaisesRegex(ValueError, "Insufficient degrees of freedom"):
            replicate.hac_variance(np.ones(3), 1, 3, 2)


class ExtensionTests(unittest.TestCase):
    def test_hac_preserves_weekday_gap_and_matches_hand_calculation(self):
        scores = calendar_scores(np.array([[2.], [1.], [3.]]), [0, 2, 3], 4, 1, 1)
        self.assertAlmostEqual(float(scores[:, 0] @ scores[:, 0]), (4 + 1 + 9 + 3) * 1.5)

    def test_sign_split_and_ar_detect_known_asymmetry(self):
        rng = np.random.default_rng(350)
        index = pd.bdate_range("2024-01-01", periods=500)
        z = rng.normal(size=len(index))
        control = rng.normal(size=len(index))
        flow = z + rng.normal(scale=0.15, size=len(index))
        y = -2 * np.maximum(flow, 0) + 5 * np.minimum(flow, 0) + 4 * control
        y += rng.normal(scale=0.4, size=len(index))
        frame = pd.DataFrame({"outcome": y, "flow": flow, "giv5": z, "control": control}, index=index)
        result, _ = fit_slopes(frame.drop(columns="giv5"), index, 0, "split", "flow")
        self.assertAlmostEqual(result["coefficients"]["positive"]["estimate"], -2, delta=0.1)
        self.assertAlmostEqual(result["coefficients"]["negative"]["estimate"], 5, delta=0.1)
        self.assertLess(result["coefficients"]["difference"]["p"], 0.05)
        iv = signed_iv(frame, index, 0)
        self.assertLess(iv["ar_equality_conservative_p"], 0.05)
        true_inflow_slice = iv["ar_95_joint_grid"]["negative_runs_by_positive_grid_value"]["-2.0"]
        self.assertTrue(any(left <= 5 <= right for left, right in true_inflow_slice))
        self.assertGreater(iv["first_stages"]["negative"]["own_given_other_f"], 10)

    def test_ethereum_issuance_burn_and_reserve_transfers(self):
        owner = WALLETS["anchorage"].lower()
        investor = "0x" + "1" * 40
        ledger = contract_ledger([
            {"day": "2024-03-02", "from": ZERO, "to": investor, "value": 10_000_000},
            {"day": "2024-03-03", "from": investor, "to": owner, "value": 4_000_000},
            {"day": "2024-03-05", "from": owner, "to": ZERO, "value": 1_000_000},
        ])
        self.assertEqual(ledger.loc["2024-03-03", ["supply", "anchorage"]].tolist(), [10, 4])
        self.assertEqual(ledger.loc["2024-03-05", ["supply", "anchorage"]].tolist(), [9, 3])
        self.assertEqual(ledger.loc["2024-03-04", "supply"], 10)


class ArchiveIntegrationTest(unittest.TestCase):
    def test_main_runs_synthetic_three_asset_archive_and_checks_coefficient(self):
        with TemporaryDirectory() as root:
            raw = Path(root)
            gen = np.random.default_rng(437)
            days = pd.date_range("2024-01-01", periods=250)
            weekdays = days[days.dayofweek < 5]
            assets = {"A": 1, "B": 2, "C": 3}
            auction_indices = weekdays[::11]
            caps = []
            for coin, ident in assets.items():
                cap = 10e9 + np.cumsum(gen.normal(scale=0.4e9, size=len(days)))
                caps.append(cap)
                quotes = [{"timeOpen": str(d.date()), "quote": {"marketCap": n}} for d, n in zip(days, cap)]
                dump(raw / f"cmc-{coin}-2024-01-01.json", {"data": {"id": ident, "symbol": coin, "quotes": quotes}})
                balances = {f"chain-{i}": {"tokens": [
                    {"date": str(day.value // 10**9), "circulating": {"peggedUSD": float(value)}}
                    for day, value in zip(days, cap * fraction * np.exp(gen.normal(0, 0.05, len(days))))]
                } for i, fraction in enumerate((0.15, 0.3, 0.55))}
                dump(raw / f"{coin}.json", {"id": ident, "symbol": coin, "pegType": "peggedUSD",
                                           "chainBalances": balances})
            flow = pd.Series(np.sum(caps, axis=0), index=days).reindex(weekdays).diff(5).fillna(0) / 1e9
            for name in snapshot.FRED:
                values = (4 + (-2 * flow + gen.normal(0, 0.005, len(weekdays))).cumsum() / 100 if name == "DGS3MO"
                          else gen.uniform(1, 5, len(weekdays)))
                pd.DataFrame({name: values}, index=weekdays).to_csv(raw / f"{name}.csv", index_label="observation_date")
            prices = [{"asset": coin, "time": f"{day.date()}T00:00:00Z", "PriceUSD": str(gen.uniform(100, 600))}
                      for day in weekdays for coin in ("btc", "eth")]
            dump(raw / "crypto-prices.json", {"data": prices})
            auctions = [{"auction_date": str(day.date()), "cusip": str(i), "security_term": "13-Week",
                         "total_accepted": float(gen.uniform(1, 10) * 1e9)}
                        for i, day in enumerate(auction_indices)]
            file = raw / "auctions.json"
            dump(file, {"data": [dict(auctions[0], security_term="4-Week")], "meta": {"total-count": 1}})
            with self.assertRaisesRegex(ValueError, "Unexpected bill term"):
                replicate.public_controls(raw, weekdays, include_tga=False)
            dump(file, {"data": auctions, "meta": {"total-count": len(auctions)}})
            for days_chunk, (key, label) in zip(np.array_split(np.arange(len(weekdays)), 3),
                                               replicate.TGA_LABELS.items(), strict=True):
                records = [{"record_date": str(weekdays[index].date()), "account_type": label,
                            "open_today_bal": gen.uniform(100, 200), "close_today_bal": gen.uniform(100, 200)}
                           for index in days_chunk]
                dump(raw / f"treasury-{key}.json", {"data": records, "meta": {"total-count": len(records)}})
            paper = raw / "bis-june.pdf"
            paper.write_bytes(b"synthetic test fixture")
            inputs = {p.name: f"https://example.org/{p.name}" for p in raw.iterdir()}
            receipt = raw / "receipt.json"
            dump(receipt, {"inputs": {name: {"url": url, "http_status": 200, "sha256": snapshot.digest(raw / name)}
                                      for name, url in inputs.items()}})
            output = raw / "output.json"
            with patch.multiple(replicate, CMC_IDS=assets, COINS=assets, CALENDAR=days, WEEKDAYS=weekdays,
                                PAPER_SHA=snapshot.digest(paper)), patch.object(snapshot, "INPUTS", inputs):
                replicate.main(["--directory", str(raw), "--receipt", str(receipt), "--output", str(output)])
            result = json.loads(output.read_text())
            self.assertEqual(result["baseline_gate"]["status"], "CLOSED")
            proxy = result["public_proxy"]
            self.assertEqual(len(proxy["local_projections"]), 41)
            self.assertEqual(proxy["local_projections"]["0"]["reason"], "OUTCOME_SPANNED_BY_CONTROLS")
            self.assertAlmostEqual(
                proxy["impact_sensitivity_without_contemporaneous_3m_change"]["response_bp_per_3_5bn"], -7.0, delta=0.04)
