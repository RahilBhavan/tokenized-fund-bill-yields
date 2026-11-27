# Tokenized fund flows: Ethereum BUIDL yield asymmetry weakens after reserve adjustment

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

![The public stablecoin IV estimate dips at medium horizons. Its simultaneous 95% band includes zero at all horizons.](evidence/stablecoin-yield-response.png)

Gross Ethereum BUIDL supply changes showed an asymmetric association with 3-month Treasury yields at day 10. The same test could not distinguish the slopes after subtracting mapped reserve holdings. This study reconstructs two Ethereum share classes through November 24, 2026 and uses the stablecoin design in BIS Working Paper 1270 as a benchmark. [Results](docs/RESULTS.md)

## Results

| Test | Finding |
| --- | --- |
| **Ethereum BUIDL, March 2024–November 2026** | The day-10 gross signed-slope difference is **13.75 bp/$B**, with a simultaneous 95% interval of **[3.28, 24.22]**. Subtracting mapped reserves gives **4.96 [−4.92, 14.83]**. [Fund results](docs/RESULTS.md#observed-ethereum-buidl-fund-flows) |
| **2026 through November** | The day-10 gross difference is **58.59 bp/$B [24.84, 92.34]**. The reserve-adjusted difference is **17.84 [−41.20, 76.88]**. The adjusted 2026 difference still excludes zero at day 13. [2026 estimates and sensitivities](docs/RESULTS.md#sign-asymmetry-test) |
| **Public stablecoin IV, 2021–March 2026** | The reconstructed instrument closely matches the paper's daily moments. Day 10 is **−3.49 bp per +$3.5B**, compared with roughly **−4 bp** in the paper. The simultaneous band includes zero throughout. The published impact coding and full inputs remain unverified. [Stablecoin benchmark](docs/RESULTS.md#june-baseline-and-public-reconstruction) |
| **Stablecoin sign test** | The day-10 outflow first-stage **F=2.64** and the weak-IV region is unbounded along the outflow slope. The signed structural equality test gives **p=.513**. [Stablecoin sign test](docs/RESULTS.md#approximate-stablecoin-sign-test) |

### Prior art and contribution

NBER Working Paper 35412 measures tokenized Treasury sector flows and leaves the yield effect open. The Georgetown Psaros Center studies returns and fragmentation. The ECB and BIS document the concentration and structure of tokenized funds. This project estimates a conditional yield association for two observable share classes and tests how it changes when mapped stablecoin-linked holdings are removed. [Prior art](docs/RESULTS.md#prior-art-and-contribution)

## How it works

`scripts/fund_snapshot.py` fetches public Ethereum transfer history and macro inputs. `scripts/replicate.py` rebuilds the stablecoin market-cap flow and granular instrument. `scripts/extend.py` runs signed local projections and weak-instrument tests, and `scripts/projections.py` constructs HAC intervals and simultaneous bands. [Method](docs/METHOD.md)

## Run it

Use Python 3.12 or 3.13, curl and network access. The test suite has 16 tests. The analysis endpoints use public reads and require zero credentials.

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v

.venv/bin/python -m scripts.snapshot refetch --directory data/stablecoin/refetch
.venv/bin/python -m scripts.replicate --live --directory data/stablecoin/refetch --output data/stablecoin/rerun.json
.venv/bin/python -m scripts.extend stablecoin --live --directory data/stablecoin/refetch --output data/stablecoin/extension-rerun.json

.venv/bin/python -m scripts.fund_snapshot chain
.venv/bin/python -m scripts.fund_snapshot macro
.venv/bin/python -m scripts.extend fund --output data/funds/rerun.json
```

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
- [Quality review](docs/QUALITY.md) records the independent assessment of the earlier slice.

## Sources

The benchmark uses CoinMarketCap, DeFiLlama, FRED, the U.S. Treasury and Coin Metrics. The fund analysis adds issuer-documented Ethereum contracts, Blockscout transfer logs and pinned dRPC state checks. The extended macro capture ends November 24, 2026. [Source details and receipts](docs/SOURCES.md)

## Scope and limits

- This is independent research. The project has no affiliation with the fund, the BIS or the providers.
- The Ethereum ledger covers two BUIDL share classes. Gross token changes can include dividends and class or chain changes. Published reserve addresses capture only mapped balances.
- The fund regression measures an association conditional on market controls. It lacks an eligible instrument and cannot identify the causal yield effect of tokenized funds across markets.
- Providers can revise observations or change keyless access. The receipts detect changes. Commercial inputs are fetched locally under their provider terms.

## License

The [MIT License](LICENSE) applies to the code. Third-party material retains its provider terms. [Treasury extract reuse](docs/SOURCES.md#archive-and-redistribution)

Part of [Rahil Bhavan's projects](https://github.com/RahilBhavan).
