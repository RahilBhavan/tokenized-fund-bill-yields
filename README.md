# Can Ethereum BUIDL flows move T-bill yields?

**Correction pending.** A mapped reserve sent shares for redemption one day before the issuer burned them. Same-day wallet subtraction misclassified the intervening balance. The 2026 reserve-adjusted estimates, chart and draft are under correction. [Final review](docs/QUALITY.md).

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

The data cannot tell whether BUIDL flows move bill yields. At day 10, large Ethereum BUIDL inflows and outflows both lined up with higher 3-month yields in the full sample, and the pooled directional slope was inconclusive. In 2026 through November, outflows lined up with higher yields, and the pooled day-10 slope stayed negative after subtracting mapped reserves. Both 2026 pointwise intervals excluded zero, but the simultaneous bands across horizons included zero at day 10. Gross signed slopes differ in both samples. The adjusted equality result is sensitive to horizon and FOMC timing. [Results](docs/RESULTS.md#observed-ethereum-buidl-fund-flows)

![Day-10 signed-flow estimates on a common scale. In the full sample, both gross flow directions are associated with higher yields. In 2026, outflows have the larger positive estimate. Pointwise 95% intervals widen after subtracting mapped reserves in 2026.](evidence/fund-yield-response.png)

## Results

| Test | Finding |
| --- | --- |
| **Ethereum BUIDL, March 2024–November 2026** | Day-10 gross signed-flow estimates imply **+7.18 bp per $1B inflow** and **+6.57 bp per $1B outflow**. The day-10 pooled slope is **−1.31 bp/$B [−5.38, 2.76]** (pointwise 95%). [Fund results](docs/RESULTS.md#observed-ethereum-buidl-fund-flows) |
| **2026 through November** | Day-10 pooled slopes are **−23.19 bp/$B [−42.10, −4.28]** gross and **−17.47 [−29.87, −5.07]** after mapped-reserve subtraction (pointwise 95%). The adjusted slope-equality test varies with window and horizon. [2026 estimates and sensitivities](docs/RESULTS.md#sign-asymmetry-test) |
| **Public stablecoin IV, 2021–March 2026** | The reconstructed instrument closely matches the paper's daily moments. Day 10 is **−3.49 bp per +$3.5B**, compared with roughly **−4 bp** in the paper. The simultaneous band includes zero throughout. The published impact coding and full inputs remain unverified. [Stablecoin benchmark](docs/RESULTS.md#june-baseline-and-public-reconstruction) · [Benchmark chart](docs/RESULTS.md#stablecoin-paths-and-asymmetry) |
| **Stablecoin sign test** | The day-10 outflow first-stage **F=2.64** and the weak-IV region is unbounded along the outflow slope. The signed structural equality test gives **p=.513**. [Stablecoin sign test](docs/RESULTS.md#approximate-stablecoin-sign-test) |

### What this means for tokenization teams

In the 2026 day-10 sample, subtracting changes in mapped reserve holdings cuts five-weekday flow SD from $85M to $36M. Mapped counterparties contribute 86% of gross flow variance on those rows. For a sector flow measure that combines tokenized fund issuance and stablecoin flows, follow the reserve leg before adding the two. A reserve-funded subscription can appear in both series. [Concentration and reserve accounting](docs/RESULTS.md#concentration-and-reserve-accounting)

### Prior art and contribution

NBER Working Paper 35412 measures tokenized Treasury sector flows and leaves the yield effect open. The Georgetown Psaros Center studies returns and fragmentation. The ECB and BIS document the concentration and structure of tokenized funds. This project estimates a conditional yield association for two observable share classes and tests how it changes when mapped stablecoin-linked holdings are removed. [Prior art](docs/RESULTS.md#prior-art-and-contribution)

## How it works

`scripts/fund_snapshot.py` fetches public Ethereum transfer history and macro inputs. `scripts/replicate.py` rebuilds the stablecoin market-cap flow and granular instrument. `scripts/extend.py` runs signed local projections and weak-instrument tests, and `scripts/projections.py` constructs HAC intervals and simultaneous bands. [Method](docs/METHOD.md)

## Run it

Use Python 3.12 or 3.13, curl and network access. The analysis endpoints use public reads and require zero credentials.

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements-figure.txt
.venv/bin/python -m unittest discover -s tests -v

.venv/bin/python -m scripts.snapshot refetch --directory data/stablecoin/refetch
.venv/bin/python -m scripts.replicate --live --directory data/stablecoin/refetch --output data/stablecoin/rerun.json
.venv/bin/python -m scripts.extend stablecoin --live --directory data/stablecoin/refetch --output data/stablecoin/extension-rerun.json

.venv/bin/python -m scripts.fund_snapshot chain
.venv/bin/python -m scripts.fund_snapshot macro
.venv/bin/python -m scripts.extend fund --output data/funds/rerun.json

.venv/bin/python -m scripts.figure --kind fund --input data/funds/rerun.json --output data/funds/fund-yield-response.png --check
.venv/bin/python -m scripts.figure --kind stablecoin --input data/stablecoin/extension-rerun.json --output data/stablecoin/stablecoin-yield-response.png --check
```

The figures also build directly from committed estimates with `python -m scripts.figure --kind fund --check` and `--kind stablecoin --check`. Both validate chart data against the input JSON. [Bundled OFL fonts](assets/fonts/README.md)

The Ethereum download can take several minutes and resumes from locally cached transfer pages. The stablecoin refetch writes request and content-comparison receipts. If Treasury Fiscal Data is unavailable, it uses TreasuryDirect awards and a pinned U.S. Treasury closing-balance extract. The original provider bodies stay local. [Verification commands and expected output](docs/RESULTS.md#reproduction)

## Repository layout

- `docs/` contains the method, results, source, decision and review records.
- `evidence/` contains source receipts, aggregate estimates, the federal closing-balance extract and the figure.
- `posts/` contains source-linked text drafts.
- `scripts/` and `tests/` contain the reproduction commands and synthetic tests.
- `data/` is the ignored local directory for provider responses and reruns.

## Documentation

- [Index](docs/README.md) links the research records.
- [Method](docs/METHOD.md) describes the input construction, timing, inference and limits.
- [Results](docs/RESULTS.md) gives the baseline comparison, fund paths and sign tests.
- [Sources](docs/SOURCES.md) lists the providers, contract provenance and reuse terms.
- [Decisions](docs/DECISIONS.md) records the pre-estimation protocol and power calculation.
- [Quality review](docs/QUALITY.md) preserves the round 2 independent review and earlier assessment.

## Sources

The benchmark uses CoinMarketCap, DeFiLlama, FRED, the U.S. Treasury and Coin Metrics. The fund analysis adds issuer-documented Ethereum contracts, Blockscout transfer logs and pinned dRPC state checks. The extended macro capture ends November 24, 2026. [Source details and receipts](docs/SOURCES.md)

## Scope and limits

- This is independent research. The project has no affiliation with the fund, the BIS or the providers.
- The Ethereum ledger covers two BUIDL share classes. Gross token changes can include dividends and class or chain changes. Published reserve addresses capture only mapped balances.
- The fund regression measures an association conditional on market controls. It lacks an eligible instrument and cannot identify the causal yield effect of tokenized funds across markets.
- Providers can revise observations or change keyless access. The receipts detect changes. Commercial inputs are fetched locally under their provider terms.

## License

The [MIT License](LICENSE) applies to the code. Third-party data retain their provider terms. The figures use [OFL-licensed fonts](assets/fonts/README.md). [Treasury extract reuse](docs/SOURCES.md#archive-and-redistribution)

Part of [Rahil Bhavan's projects](https://github.com/RahilBhavan).
