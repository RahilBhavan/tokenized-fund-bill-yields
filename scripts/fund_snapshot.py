"""Fetch Ethereum transfers and macro inputs into the local, ignored archive."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from scripts.snapshot import CMC_IDS, INPUTS, auction_url, get

START = "2024-03-01"
END = "2026-11-24"
RAW = Path("data/funds")
RECEIPT = Path("evidence/fund-sources.json")
RPC = "https://eth.drpc.org"
BLOCKS = "https://coins.llama.fi/block/ethereum/"
ISSUER = "https://public-feed.securitize.io/asset-info?symbol=BUIDL"
EXPLORER = "https://eth.blockscout.com/api/v2/tokens/"
TOKENS = {
    "buidl": "0x7712c34205737192402172409a8F7ccef8aA2AEc",
    "buidl_i": "0x6a9DA2D710BB9B700acde7Cb81F10F1fF8C89041",
}
WALLETS = {
    "anchorage": "0x2004F7f7B600d962170d7f28114Cc123c5e98451",
    "spark": "0x1601843c5E9bC251A3272907010AFa41Fa18347E",
    "grove": "0x491EDFB0B8b608044e227225C715981a30F3A44E",
    "frax": "0xe827abf9f462ac4f147753d86bc5f91e186e4e9c",
    "grove_basin": "0xCBa428fB052B365557DAf52b744DFfF20d5FbEdD",
    "bridge": "0xcbB5B950A76B82Ec7982bABa99F5D4a92bA2288E",
}
REDEMPTION = "0x8780dd016171b91e4df47075da0a947959c34200"
RAMPS = {
    "usdtb_offramp": "0x4580d3c5fff079bde60af9e98b62d4fb031ee0a0",
    "rlusd_offramp": "0x04fb23ef3cb3eb559d0ba096fbfda90241ff8e66",
    "usdc_onramp_1": "0x5f9479cb9d9ae2f37ca5dca94951c46a223252cd",
    "usdc_onramp_2": "0x533ed3be7ce9d4b1304bb0525e021f9d881249e7",
    "usdc_offramp": "0x6a4d6578f92d864d6d6d5977faba4911bc2067ca",
}
TRACKED = WALLETS | RAMPS | {"redemption": REDEMPTION}
ZERO = "0x" + "0" * 40
ANCHORS = ("2024-03-01", "2024-09-01", "2025-12-31", "2026-05-04", END)
MAX_PAGES = 400


def load_url(url, payload=None):
    request = Request(url, data=payload, headers={"Content-Type": "application/json",
                                                  "User-Agent": "fund-yield-research/1.0"})
    for attempt in range(5):
        try:
            with urlopen(request, timeout=25) as response:
                return json.load(response)
        except (OSError, ValueError):
            if attempt == 4:
                raise
            time.sleep(2 ** attempt)


def rpc(method, params):
    payload = {"method": method, "params": params, "id": 1, "jsonrpc": "2.0"}
    row = load_url(RPC, json.dumps(payload).encode())
    if "result" not in row or row["result"] is None:
        raise ValueError(f"RPC read failed: {row}")
    return row["result"]


def day_block(day):
    cutoff = (date.fromisoformat(day) - date(1970, 1, 1)).days * 86400 + 86399
    block = load_url(f"{BLOCKS}{cutoff}")["height"]
    for _ in range(16):
        current = rpc("eth_getBlockByNumber", [hex(block), False])
        following = rpc("eth_getBlockByNumber", [hex(block + 1), False])
        if int(current["timestamp"], 16) > cutoff:
            block -= 1
        elif int(following["timestamp"], 16) <= cutoff:
            block += 1
        else:
            return {"number": block, "hash": current["hash"]}
    raise ValueError(f"{day}: could not bracket UTC-day boundary")


def integer_call(token, selector, block):
    reply = rpc("eth_call", [{"to": token, "data": selector}, hex(block)])
    return 0 if reply == "0x" else int(reply, 16)


def normalize_transfer(row):
    return {"day": row["timestamp"][:10], "block": row["block_number"],
            "index": row["log_index"], "tx": row["transaction_hash"],
            "from": row["from"]["hash"].lower(), "to": row["to"]["hash"].lower(),
            "value": int(row["total"]["value"]), "decimals": int(row["total"]["decimals"])}


def transfer_history(address, directory, cutoff_block):
    """Walk newest-first cursor pages to inception, preserving raw responses locally."""
    directory.mkdir(parents=True, exist_ok=True)
    endpoint = f"{EXPLORER}{address}/transfers"
    # Starting from the cutoff avoids crawling transfers after the pinned sample.
    first_cache = directory / "000.json"
    cursor = ({} if first_cache.exists() and json.loads(first_cache.read_text())["url"] == endpoint
              else {"block_number": cutoff_block + 1, "index": 0})
    seen = set()
    events = []
    for page in range(MAX_PAGES):
        url = endpoint + ("?" + urlencode(cursor) if cursor else "")
        if url in seen:
            raise ValueError("Explorer repeated a transfer cursor")
        seen.add(url)
        path = directory / f"{page:03d}.json"
        cached = json.loads(path.read_text()) if path.exists() else None
        if cached and cached["url"] == url:
            reply = cached["response"]
        else:
            reply = load_url(url)
            path.write_text(json.dumps({"url": url, "response": reply}) + "\n")
        for row in reply["items"]:
            if row["block_number"] <= cutoff_block:
                events.append(normalize_transfer(row))
        next_cursor = reply.get("next_page_params")
        if next_cursor is None:
            break
        cursor = next_cursor
    else:
        raise ValueError("Transfer history exceeded the fixed page budget")
    events.sort(key=lambda row: (row["block"], row["index"]))
    keys = {(row["block"], row["index"]) for row in events}
    if not events or len(keys) != len(events) or {row["decimals"] for row in events} != {6}:
        raise ValueError(f"{address}: empty, duplicate, or non-six-decimal transfers")
    return events


def event_moves(row):
    """Integer changes to supply and to nonzero addresses for one Transfer."""
    sender, receiver, value = row["from"], row["to"], row["value"]
    yield "supply" if sender == ZERO else sender, value if sender == ZERO else -value
    yield "supply" if receiver == ZERO else receiver, -value if receiver == ZERO else value


def ledger(events, day, wallets=WALLETS):
    owners = {address.lower(): label for label, address in wallets.items()} | {"supply": "supply"}
    balances = dict.fromkeys(owners.values(), 0)
    for row in events:
        if row["day"] > day:
            break
        for address, change in event_moves(row):
            if address in owners:
                balances[owners[address]] += change
    return balances


def capture_chain(directory, discover):
    directory.mkdir(parents=True, exist_ok=True)
    if discover:
        cache = directory / "anchors.json"
        if cache.exists():
            blocks = json.loads(cache.read_text())
        else:
            blocks = {day: day_block(day) for day in ANCHORS}
            cache.write_text(json.dumps(blocks) + "\n")
    else:
        blocks = json.loads(RECEIPT.read_text())["blocks"]
    with ThreadPoolExecutor(max_workers=2) as workers:
        series = dict(zip(TOKENS, workers.map(
            lambda item: transfer_history(item[1], directory / item[0], blocks[END]["number"]),
            TOKENS.items()), strict=True))
    encoded = json.dumps(series, separators=(",", ":")) + "\n"
    fingerprint = hashlib.sha256(encoded.encode()).hexdigest()
    if discover:
        pinned = {}
        for day, block in blocks.items():
            pinned[day] = {}
            for token, address in TOKENS.items():
                tracked = ledger(series[token], day)
                chain_supply = integer_call(address, "0x18160ddd", block["number"])
                if chain_supply != tracked["supply"]:
                    raise ValueError(f"{token} {day}: event supply {tracked['supply']} != RPC {chain_supply}")
                pinned[day][token] = chain_supply
        closing_balances = {}
        for token, address in TOKENS.items():
            closing_balances[token] = {}
            if integer_call(address, "0x313ce567", blocks[END]["number"]) != 6:
                raise ValueError(f"{token}: unexpected token decimals")
            for label, owner in TRACKED.items():
                value = integer_call(address, "0x70a08231" + owner[2:].lower().zfill(64), blocks[END]["number"])
                closing_balances[token][label] = value
                if value != ledger(series[token], END, TRACKED)[label]:
                    raise ValueError(f"{token}: event balance for {label} does not match RPC")
        receipt = {"access_date_utc": str(datetime.now(timezone.utc).date()), "rpc": RPC, "explorer": EXPLORER,
                   "block_locator": BLOCKS, "issuer": ISSUER, "tokens": TOKENS, "wallets": WALLETS,
                   "routing_wallets": RAMPS | {"redemption": REDEMPTION},
                   "history_sha256": fingerprint, "transfer_counts": {k: len(v) for k, v in series.items()},
                   "blocks": blocks, "verified_raw_supply": pinned, "verified_end_raw_balances": closing_balances}
        RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n")
    elif fingerprint != json.loads(RECEIPT.read_text())["history_sha256"]:
        raise ValueError("Transfer history differs from the pinned fingerprint")
    (directory / "transfers.json").write_text(encoded)
    print(f"Verified Ethereum transfer history: {fingerprint}")


def macro_urls():
    urls = {name: url.replace("2026-03-31", END) for name, url in INPUTS.items()
            if not name.startswith("treasury-") and name not in ("bis-june.pdf", "auctions.json")
            and name.removesuffix(".json") not in CMC_IDS}
    urls["auctions-direct.json"] = auction_url(END)
    epoch = date(1970, 1, 1)
    beginning = (date(2026, 4, 1) - epoch).days * 86400
    ending = (date.fromisoformat(END) - epoch).days * 86400
    for symbol, asset in CMC_IDS.items():
        urls[f"cmc-{symbol}-2026-04-01.json"] = (
            "https://api.coinmarketcap.com/data-api/v3/cryptocurrency/historical?"
            f"id={asset}&convertId=2781&timeStart={beginning}&timeEnd={ending}"
        )
    return urls


def collect_macro(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as workers:
        records = dict(workers.map(lambda item: get(item, directory), macro_urls().items()))
    bad = {key: row["http_status"] for key, row in records.items() if row["http_status"] != 200}
    (directory / "receipt.json").write_text(json.dumps(records, indent=2) + "\n")
    if bad:
        raise ValueError(f"Macro fetch failed: {bad}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["chain", "discover", "macro"])
    parser.add_argument("--directory", type=Path, default=RAW)
    args = parser.parse_args()
    try:
        if args.action == "macro":
            collect_macro(args.directory / "macro")
        else:
            capture_chain(args.directory, args.action == "discover")
    except (ValueError, OSError) as error:
        parser.exit(1, f"Fund snapshot: {error}\n")


if __name__ == "__main__":
    main()
