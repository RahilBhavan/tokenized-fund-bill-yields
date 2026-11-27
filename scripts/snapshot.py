"""Capture bounded, public GET responses and verify the archived inputs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.parse import urlencode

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


def verify(directory):
    records = json.loads(RECEIPT.read_text())["inputs"]
    for name, url in INPUTS.items():
        record = records[name]
        if record["url"] != url or record["http_status"] != 200:
            raise ValueError(f"{name}: URL or HTTP status disagrees with the input receipt")
        if digest(directory / name) != record["sha256"]:
            raise ValueError(f"{name}: snapshot SHA-256 mismatch")
    print(f"Verified {len(INPUTS)} files against {RECEIPT}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["capture", "verify", "refetch"])
    parser.add_argument("--directory", type=Path, default=RAW)
    parser.add_argument("--access-date", help="UTC date of a new evidence capture")
    args = parser.parse_args()
    if args.action == "verify":
        verify(args.directory)
        return
    if args.action == "capture" and (not args.access_date or RECEIPT.exists()):
        parser.error("capture requires --access-date and a new receipt path")
    args.directory.mkdir(parents=True, exist_ok=False)
    sources = INPUTS | PROBES if args.action == "capture" else INPUTS
    with ThreadPoolExecutor(max_workers=4) as workers:
        records = dict(workers.map(lambda item: get(item, args.directory), sources.items()))
    for name in INPUTS:
        if records[name]["http_status"] != 200:
            raise ValueError(f"{name}: HTTP {records[name]['http_status']}")
    if args.action == "capture":
        receipt = {
            "access_date_utc": args.access_date,
            "inputs": {name: records[name] for name in INPUTS},
            "probes": {name: records[name] for name in PROBES},
        }
        RECEIPT.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    verify(args.directory)


if __name__ == "__main__":
    main()
