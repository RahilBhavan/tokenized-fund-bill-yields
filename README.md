# Tokenized fund flows and T-bill yields: Fund effects remain unestimated

[![License: MIT](https://img.shields.io/badge/License-MIT-142E28)](LICENSE)

![Stablecoin proxy for January 2021 to March 2026. The estimated 3-month yield response was −3.49 basis points at day 10 per $3.5 billion of five-day inflows. The chart shows horizons 1–40 and pointwise 95% intervals, with a separate marker for the modified impact specification.](evidence/stablecoin-yield-response.png)

This project asks whether daily tokenized Treasury and money market fund flows are associated with 3-month Treasury yields. Its first step reconstructed a stablecoin diagnostic for Ahmed and Aldasoro’s BIS Working Paper 1270 using public market-cap, circulating-supply and rate data. The published baseline remains unverified. The fund-flow estimate and formal outflow-asymmetry tests are pending.

## Results

The stablecoin proxy covers January 4, 2021 through March 31, 2026. Responses are in basis points per **$3.5 billion** of five-weekday stablecoin inflows. [Stored estimates](evidence/stablecoin-results.json)

| Check | Result |
| --- | --- |
| Published impact benchmark | −0.71 bp. The original mixed-source instrument and full controls were unavailable, and the printed controls algebraically determine the impact outcome. |
| Modified public impact fit | −0.53 bp, pointwise 95% interval −1.24 to +0.18 bp. The fit omits one overlapping yield control. |
| Public day-10 fit | −3.49 bp, pointwise 95% interval −7.05 to +0.07 bp. |
| Public day-13 fit | −4.00 bp, pointwise 95% interval −8.42 to +0.42 bp. |

The figure displays the full stored path. The intervals are pointwise, and eight horizons exclude zero at that level. The intervals do not establish a joint test across horizons. [Results and benchmark sources](docs/RESULTS.md)

## How it works

`scripts/snapshot.py` records public input URLs and verifies captures against their SHA-256 receipts. `scripts/replicate.py` constructs flows from market caps, builds a granular instrument from token–chain circulating supply, and estimates local projections with HAC standard errors. The modified impact fit is reported separately from the literal specification.

## Run it

From the repository root, use Python 3.12. Install the pinned dependencies and run the seven tests. The tests use synthetic inputs.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
```

The archived-input rerun requires the original responses at `data/stablecoin/raw/`. With that archive available, verify all 57 inputs, rerun the diagnostic and compare it with the committed output.

```bash
.venv/bin/python scripts/snapshot.py verify
.venv/bin/python -m scripts.replicate --output data/stablecoin/rerun.json
diff -u evidence/stablecoin-results.json data/stablecoin/rerun.json
```

The archive is excluded from Git. For a keyless attempt to retrieve the historical inputs, use curl and an unused, git-ignored destination.

```bash
.venv/bin/python scripts/snapshot.py refetch --directory data/stablecoin/refetch
```

The refetch command checks the downloaded bytes against the archived receipt. Provider updates and response timestamps can cause a checksum failure even when historical observations agree. HTTP failures can also prevent a refetch. A fresh checkout can run the tests and inspect the evidence, but exact reproduction requires the original archive. [Capture details](docs/SOURCES.md#archive-and-redistribution)

## Repository layout

- `docs/` contains the research records.
- `evidence/` contains the source receipts, computed results and README figure.
- `posts/` contains text drafts.
- `scripts/` contains the snapshot and estimation code.
- `tests/` contains the synthetic replication tests.
- `data/` is an ignored destination for local captures and reruns.

## Documentation

[Public repository](https://github.com/RahilBhavan/tokenized-fund-bill-yields)

- [Index](docs/README.md) guides readers through the project records.
- [Method](docs/METHOD.md) explains the target, instrument, controls and impact identity.
- [Results](docs/RESULTS.md) reports the baseline gate and public estimates.
- [Sources](docs/SOURCES.md) records provenance, access failures and archive handling.
- [Decisions](docs/DECISIONS.md) records the replication rule and the approved approximate extension.
- [Quality review](docs/QUALITY.md) records the independent assessment and follow-up work.

## Sources

CoinMarketCap supplies end-of-day market caps and DeFiLlama supplies token–chain circulation. Federal Reserve data via FRED, Treasury Fiscal Data and Coin Metrics supply yields and controls. The input window is January 2021 through March 2026. The November 26, 2026 UTC capture is pinned by URL and SHA-256. [Source receipt](evidence/stablecoin-sources.json) · [Provider notes](docs/SOURCES.md)

## Scope and limits

- This is independent empirical research. The project has no affiliation with the BIS, data providers or fund issuers.
- The proxy uses substitute inputs and incomplete controls. The author implementation remains unverified. The fund extension will estimate conditional associations.
- The repository contains public source receipts, code and aggregate results. Exact input reproduction remains archive-dependent.

## License

The project code is licensed under the [MIT License](LICENSE). Third-party filings, papers and data retain their own terms.

Part of [Rahil Bhavan's projects](https://github.com/RahilBhavan).
