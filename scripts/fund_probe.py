"""Verify pinned NAV checkpoints and tracked wallet balances with keyless reads."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from scripts.fund_snapshot import ISSUER, RECEIPT, RPC, TOKENS, TRACKED, load_url
from scripts.snapshot import digest

NAV = {
    "ustb_continuous": "0xe4fa682f94610ccd170680cc3b045d77d9e528a8",
    "ustb_chainlink": "0x289B5036cd942e619E1Ee48670F98d214E745AAC",
    "usyc_current": "0x74f2199AEb743f68f05943e5715A33EaF2b61f53",
    "usyc_legacy": "0x4c48bcb2160F8e0aDbf9D4F3B034f1e36d1f8b3e",
}
SUPPLY = {
    "ustb_supply": "0x43415eB6ff9DB7E26A15b704e7A3eDCe97d31C4e",
    "usyc_supply": "0x136471a34f6ef19fE571EFFC1CA711fdb8E49f2b",
}


def read_batch(calls):
    requests = [{"jsonrpc": "2.0", "id": key, "method": method, "params": params}
                for key, (method, params) in calls.items()]
    # Keep the probe low-volume and recover explicit per-call failures in the receipt.
    records = {}
    for offset in range(0, len(requests), 3):
        batch = requests[offset:offset + 3]
        reply = load_url(RPC, json.dumps(batch).encode())
        responses = {row["id"]: row for row in reply}
        for request in batch:
            key = request["id"]
            response = responses[key]
            records[key] = {"method": request["method"], "params": request["params"],
                            "normalized_response_sha256": hashlib.sha256(
                                json.dumps(response, sort_keys=True).encode()).hexdigest()}
            if "result" in response:
                result = response["result"]
                if request["method"] == "eth_getBlockByNumber":
                    records[key].update(timestamp=int(result["timestamp"], 16), block_hash=result["hash"])
                else:
                    records[key]["result"] = result
            else:
                records[key]["rpc_error_code"] = response["error"]["code"]
    return records


def eth_call(address, selector, block):
    return "eth_call", [{"to": address, "data": selector}, hex(block)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--issuer-copy", type=Path, required=True, help="Raw issuer feed in ignored data/")
    parser.add_argument("--fund-results", type=Path, default=Path("evidence/fund-results.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = json.loads(RECEIPT.read_text())
    feed = json.loads(args.issuer_copy.read_text())
    ethereum = {item["TokenAddress"].lower(): item for item in feed["data"] if item.get("chainId") == 1}
    addresses = set()
    for contract in TOKENS.values():
        item = ethereum[contract.lower()]
        addresses.add(item["RedemptionWalletAddress"].lower())
        for route in ("onramp", "offramp"):
            addresses.update(ramp["address"].lower() for ramp in item[route] or [])
    routing = {name: value for name, value in TRACKED.items() if name not in source["wallets"]}
    if addresses != set(routing.values()):
        raise ValueError("Issuer's Ethereum routing addresses differ from pinned mappings")
    blocks = sorted({block["number"] for block in source["blocks"].values()} | {20800000})
    calls = {str(block): ("eth_getBlockByNumber", [hex(block), False]) for block in blocks}
    for day, anchor in source["blocks"].items():
        calls.update({f"{token}:supply:{day}": eth_call(contract, "0x18160ddd", anchor["number"])
                      for token, contract in TOKENS.items()})
    for block in blocks:
        calls.update({f"{key}:{block}": eth_call(address, "0xfeaf968c", block) for key, address in NAV.items()})
        calls.update({f"{key}:{block}": eth_call(address, "0x18160ddd", block) for key, address in SUPPLY.items()})
    end = blocks[-1]
    calls.update({f"{key}:decimals": eth_call(address, "0x313ce567", end)
                  for key, address in (NAV | SUPPLY).items()})
    result = json.loads(args.fund_results.read_text())
    attribution = result["counterparties"]
    for token, contract in TOKENS.items():
        checks = TRACKED | {address: address for address in attribution["top_10_unmapped_end_raw_combined"]}
        calls.update({f"{token}:{label}": eth_call(contract, "0x70a08231" + address[2:].lower().zfill(64), end)
                      for label, address in checks.items()})
    rows = read_batch(calls)
    for day, block in source["blocks"].items():
        if rows[str(block["number"])]["block_hash"] != block["hash"]:
            raise ValueError(f"Pinned Ethereum block hash differs for {day}")
        for token, expected in source["verified_raw_supply"][day].items():
            check = rows[f"{token}:supply:{day}"]
            value = check.get("result")
            if value is None or (int(value, 16) if value != "0x" else 0) != expected:
                raise ValueError(f"{token} {day}: pinned supply differs from RPC")
            check["ledger_supply_raw"] = expected
            check["matches_ledger"] = True
    for token, histories in attribution["balance_histories_raw_by_contract"].items():
        for label, history in histories.items():
            row = rows[f"{token}:{label}"]
            row["ledger_end_raw"] = history["end_raw"]
            if "result" not in row:
                raise ValueError(f"{token}: RPC balance check unavailable for {label}, code {row['rpc_error_code']}")
            row["matches_ledger"] = int(row["result"], 16) == history["end_raw"]
            if not row["matches_ledger"]:
                raise ValueError(f"{token}: event balance for {label} does not match RPC")
    for key, row in rows.items():
        label, _, suffix = key.partition(":")
        if label in NAV and suffix.isdigit() and row.get("result", "0x") != "0x":
            raw = row["result"][2:]
            if len(raw) != 320:
                raise ValueError(f"{key}: invalid latestRoundData payload")
            _, answer, _, updated, _ = (int(raw[offset:offset+64], 16) for offset in range(0, 320, 64))
            decimals = int(rows[f"{label}:decimals"]["result"], 16)
            row.update(answer_raw=answer, decimals_at_cutoff=decimals, price=answer / 10**decimals,
                       updated_at_unix=updated, age_days=(rows[suffix]["timestamp"] - updated) / 86400)
    args.output.write_text(json.dumps({
        "access_date_utc": str(datetime.now(timezone.utc).date()), "rpc": RPC,
        "issuer": {"url": ISSUER, "response_sha256": digest(args.issuer_copy), "routing_wallets": routing},
        "history_sha256": source["history_sha256"], "checks": rows,
    }, indent=2) + "\n")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Fund follow-up: {error}") from error
