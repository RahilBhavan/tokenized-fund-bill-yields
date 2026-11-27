"""Capture bounded, public GET responses and verify the archived inputs."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
import hashlib
import json
import shutil
from pathlib import Path
import subprocess
from urllib.parse import urlencode

CONTENT_RECEIPT = Path("evidence/stablecoin-content.json")
LOCAL_RECEIPT = "refetch-receipt.json"
TGA_EXTRACT = Path("evidence/treasury-closing-balance.csv")
TGA_EXTRACT_SHA = "1045ef992c4072b4d4deeb0d580cbe167c26890bd449807c43bbcda231150d0b"
DIRECT = "https://www.treasurydirect.gov/TA_WS/securities/search?"
RAW = Path("data/stablecoin/raw")
RECEIPT = Path("evidence/stablecoin-sources.json")
START, END = "2021-01-04", "2026-03-31"
COINS = {"USDT": 1, "USDC": 2, "TUSD": 7, "BUSD": 4, "FDUSD": 119, "PYUSD": 120, "RLUSD": 250}
CMC_IDS = {"USDT": 825, "USDC": 3408, "TUSD": 2563, "BUSD": 4687,
           "FDUSD": 26081, "PYUSD": 27772, "RLUSD": 34387}
CMC_START = {"FDUSD": "2023-07-01", "PYUSD": "2023-08-01", "RLUSD": "2024-12-01"}
TGA_LABELS = {"fed-account": "Federal Reserve Account", "tga": "Treasury General Account (TGA)",
              "closing-tga": "Treasury General Account (TGA) Closing Balance"}
FRED = (
    "DGS3MO", "DGS1MO", "DGS6MO", "DGS1", "DGS2", "DGS10", "EFFR",
    "VIXCLS", "SP500", "DCOILBRENTEU", "DTWEXBGS", "RRPONTSYD",
)
FISCAL = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting"


def graph(series):
    return "https://fred.stlouisfed.org/graph/fredgraph.csv?" + urlencode(
        {"id": series, "cosd": START, "coed": END}
    )


def cmc_history():
    endpoint = "https://api.coinmarketcap.com/data-api/v3/cryptocurrency/historical?"
    epoch = date(1970, 1, 1)
    last = date.fromisoformat(END)
    for coin, asset_id in CMC_IDS.items():
        start = date.fromisoformat(CMC_START.get(coin, START))
        while start <= last:
            end = min(start + timedelta(days=359), last)
            query = urlencode({
                "id": asset_id, "convertId": 2781,
                "timeStart": (start - epoch).days * 86400, "timeEnd": (end - epoch).days * 86400,
            })
            yield f"cmc-{coin}-{start}.json", endpoint + query
            start = end + timedelta(days=1)


INPUTS = {
    **dict(cmc_history()),
    **{f"{coin}.json": f"https://stablecoins.llama.fi/stablecoin/{id_}" for coin, id_ in COINS.items()},
    **{f"{series}.csv": graph(series) for series in FRED},
    "auctions.json": FISCAL + "/od/auctions_query?" + urlencode({
        "filter": f"auction_date:gte:{START},auction_date:lte:{END},security_term:eq:13-Week,security_type:eq:Bill",
        "fields": "auction_date,security_term,offering_amt,total_accepted,cusip,issue_date,maturity_date",
        "page[size]": 1000,
    }),
    **{f"treasury-{key}.json": FISCAL + "/dts/operating_cash_balance?" + urlencode({
        "filter": f"record_date:gte:{START},record_date:lte:{END},account_type:eq:{label}",
        "fields": "record_date,account_type,open_today_bal,close_today_bal", "page[size]": 2000,
    }) for key, label in TGA_LABELS.items()},
    "crypto-prices.json": "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?" + urlencode({
        "assets": "btc,eth", "metrics": "PriceUSD", "frequency": "1d",
        "start_time": START, "end_time": END, "page_size": 10000,
    }),
    "bis-june.pdf": "https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf",
}

COVER_URL = INPUTS["bis-june.pdf"].removesuffix(".pdf")
CM_PUBLIC = "https://coinmarketcap.com/currencies/tether/historical-data/"
COIN_METRICS = INPUTS["crypto-prices.json"].replace("PriceUSD", "ReferenceRateUSD")
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/"
YAHOO_QUERY = "?period1=1609718400&period2=1775001600&interval=1d"
PROBES = {
    "bis-old-url.html": "https://www.bis.org/publ/work1270.pdf",
    "bis-landing.html": COVER_URL,
    "andersen-landing.html": "https://anderseninstitute.org/stablecoins-and-safe-asset-prices/",
    "ahmed-research.html": "https://sites.google.com/view/rashad-ahmed/research",
    "mci-paper.html": "https://www.bis.org/publications/working-paper-1250-predicting-financial-market-stress-machine-learning",
    "aldasoro-research.html": "https://sites.google.com/view/inakialdasoro/research",
    "ssrn-5242448.html": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5242448",
    "bilgen-7498604.html": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7498604",
    "cmc-no-key.json": "https://pro-api.coinmarketcap.com/v3/cryptocurrency/quotes/historical?id=825&time_start=2021-01-04&time_end=2021-01-05",
    "cmc-tether.html": CM_PUBLIC,
    "cmc-tether-range.html": CM_PUBLIC + "?start=20210104&end=20210106",
    "tt-no-key.json": "https://api.tokenterminal.com/v2/projects/tether/metrics",
    "yahoo-btc.html": YAHOO + "BTC-USD" + YAHOO_QUERY,
    "yahoo-eth.html": YAHOO + "ETH-USD" + YAHOO_QUERY,
    "coin-metrics-reference-rate.json": COIN_METRICS,
    "fred-weekly-tga.csv": graph("WTREGEN"),
    "bis-may.pdf": "https://files-scs.pstatic.net/2026/01/22/CV5BWSDKR5/work1270.pdf",
    "andersen-july.pdf": "https://anderseninstitute.org/wp-content/uploads/2025/10/wp_01-2025.pdf",
    "cleveland-august.pdf": "https://www.clevelandfed.org/-/media/project/clevelandfedtenant/clevelandfedsite/events/financial-stability-conferences/2025/ahmed_paper.pdf",
    "banque-february.pdf": "https://www.banque-france.fr/system/files/2026-02/Stablecoins-and-safe-asset-prices.pdf",
    "ecb-october.pdf": "https://www.ecb.europa.eu/press/conferences/shared/pdf/ALDASORO%20Inak%20-%20Stablecoins%20and%20safe%20asset%20prices.pdf",
    "defillama-assets.json": "https://stablecoins.llama.fi/stablecoins",
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def get(item, directory):
    name, url = item
    path = directory / name
    result = subprocess.run(
        ["curl", "-sSL", "--connect-timeout", "15", "--max-time", "120",
         "-o", str(path), "-w", "%{http_code}\n%{content_type}\n%{url_effective}", url],
        check=True, capture_output=True, text=True,
    )
    status, mime, effective_url = result.stdout.split("\n")
    return name, {
        "url": url, "effective_url": effective_url, "http_status": int(status), "content_type": mime,
        "bytes": path.stat().st_size, "sha256": digest(path),
    }


def auction_url(end):
    # The search date window can exclude an auction whose issue date follows the cutoff.
    # The parser applies the actual auction-date cutoff independently.
    issue_cutoff = date.fromisoformat(end) + timedelta(days=7)
    return DIRECT + urlencode({"type": "Bill", "startDate": START, "endDate": issue_cutoff, "format": "json"})


def canonical_observations(path):
    if path.suffix == ".pdf":
        return digest(path)
    if path.suffix == ".csv":
        with path.open(newline="") as stream:
            return list(csv.DictReader(stream))
    payload = json.loads(path.read_text())
    if path.name.startswith("cmc-"):
        asset = payload["data"]
        return [asset["id"], asset["symbol"],
                sorted((quote["timeOpen"][:10], quote["quote"].get("marketCap"))
                       for quote in asset["quotes"] if quote["timeOpen"][:10] <= END)]
    if path.name.removesuffix(".json") in COINS:
        la, lb = [int((date.fromisoformat(day) - date(1970, 1, 1)).days * 86400)
                  for day in (START, END)]
        return [payload["id"], payload["symbol"], payload["pegType"], {
            chain: sorted((int(row["date"]), row.get("circulating", {}).get("peggedUSD"))
                          for row in value["tokens"] if la <= int(row["date"]) <= lb)
            for chain, value in payload["chainBalances"].items()
            if any(la <= int(row["date"]) <= lb for row in value["tokens"])
        }]
    if path.name in ("auctions.json", "auctions-direct.json"):
        if path.name == "auctions-direct.json":
            return sorted([row["competitiveAuctionCloseDate"][:10], row["cusip"],
                           int(row["grandTotalParAwarded"])] for row in payload
                          if row["securityTerm"] == "13-Week"
                          and START <= row["competitiveAuctionCloseDate"][:10] <= END)
        return sorted([row["auction_date"], row["cusip"], int(float(row["total_accepted"]))]
                      for row in payload["data"])
    return sorted(payload["data"], key=lambda row: json.dumps(row, sort_keys=True))


def observation_hash(path):
    encoded = json.dumps(canonical_observations(path), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode()).hexdigest()


def verify(directory, receipt=None, *, content=False):
    if not directory.is_dir():
        raise ValueError(f"Missing input directory {directory}. Use snapshot.py refetch or supply the original archive.")
    receipt = receipt or (directory / LOCAL_RECEIPT if content else RECEIPT)
    if not receipt.is_file():
        raise ValueError(f"Missing input receipt {receipt}. Refetch into a new data directory first.")
    records = json.loads(receipt.read_text())["inputs"]
    expected = INPUTS.copy()
    if content:
        if "auctions-direct.json" in records:
            del expected["auctions.json"]
            expected["auctions-direct.json"] = auction_url(END)
        tga_available = [name for name in expected if name.startswith("treasury-") and name in records]
        if not tga_available:
            expected = {name: url for name, url in expected.items() if not name.startswith("treasury-")}
            if digest(directory / TGA_EXTRACT.name) != TGA_EXTRACT_SHA:
                raise ValueError("Treasury closing balance extract differs from the pinned SHA-256")
    for name, url in expected.items():
        record = records.get(name, {})
        if record.get("url") != url or record.get("http_status") != 200:
            raise ValueError(f"{name}: URL or HTTP status disagrees with the input receipt")
        if not (directory / name).is_file():
            raise ValueError(f"{name}: missing snapshot file")
        if digest(directory / name) != record["sha256"]:
            raise ValueError(f"{name}: snapshot SHA-256 mismatch")
    print(f"Verified {len(expected)} responses against {receipt}")


def fetch_public(directory):
    directory.mkdir(parents=True, exist_ok=False)
    with ThreadPoolExecutor(max_workers=4) as workers:
        records = dict(workers.map(lambda item: get(item, directory), INPUTS.items()))
    failures = {name: row for name, row in records.items() if row["http_status"] != 200}
    if "auctions.json" in failures:
        name, fallback = get(("auctions-direct.json", auction_url(END)), directory)
        if fallback["http_status"] != 200:
            raise ValueError(f"TreasuryDirect auction fallback returned HTTP {fallback['http_status']}")
        records[name] = fallback
        del records["auctions.json"]
        (directory / "auctions.json").unlink()
    if any(name.startswith("treasury-") for name in failures):
        for name in tuple(records):
            if name.startswith("treasury-"):
                del records[name]
                (directory / name).unlink()
        shutil.copyfile(TGA_EXTRACT, directory / TGA_EXTRACT.name)
    unavailable = set(failures) & records.keys()
    if unavailable:
        raise ValueError(f"Required provider requests failed: {sorted(unavailable)}")
    known = json.loads(CONTENT_RECEIPT.read_text())
    archived = json.loads(RECEIPT.read_text())["inputs"]
    comparison = {}
    for name in known:
        if name == "auctions.json" and name not in records:
            comparison[name] = ("SAME_OBSERVATIONS_VIA_TREASURYDIRECT"
                                if observation_hash(directory / "auctions-direct.json") == known[name]
                                else "CHANGED_OBSERVATIONS")
        elif name not in records:
            comparison[name] = "PINNED_FEDERAL_EXTRACT"
        elif records[name]["sha256"] == archived[name]["sha256"]:
            comparison[name] = "EXACT_BYTES"
        elif observation_hash(directory / name) == known[name]:
            comparison[name] = "SAME_OBSERVATIONS"
        else:
            comparison[name] = "CHANGED_OBSERVATIONS"
    (directory / LOCAL_RECEIPT).write_text(json.dumps({
        "inputs": records, "failed_requests": failures, "comparison_to_archive": comparison,
    }, indent=2) + "\n")
    for status in sorted(set(comparison.values())):
        print(f"{status}: {sum(value == status for value in comparison.values())}")
    verify(directory, content=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["verify", "refetch", "fingerprint"])
    parser.add_argument("--directory", type=Path, default=RAW)
    args = parser.parse_args()
    try:
        if args.action == "verify":
            verify(args.directory)
        elif args.action == "refetch":
            fetch_public(args.directory)
        else:
            verify(args.directory)
            hashes = {name: observation_hash(args.directory / name) for name in INPUTS}
            CONTENT_RECEIPT.write_text(json.dumps(hashes, indent=2, sort_keys=True) + "\n")
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Stablecoin snapshot: {error}\n")


if __name__ == "__main__":
    main()
