# Can Ethereum BUIDL flows move T-bill yields?

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

The data cannot tell whether Ethereum BUIDL flows move 3-month T-bill yields: with mapped reserve holdings subtracted, the full-sample outflow estimate is near zero (−0.07 bp per $100M of outflow). That near-zero figure rests on one $1.8B transfer into Anchorage on October 13, 2025, which minted and burned nothing but which the adjustment counts as an outflow. As a sensitivity, not a corrected estimate, leaving out October 2025 gives +1.56 bp [+0.10, +3.01], a lower bound barely above zero, and it is the only one of the 33 single-month deletions that moves the adjusted estimate away from zero (`python -m scripts.leave_out` prints the count). [Results](docs/RESULTS.md#month-dependence-of-the-outflow-estimates)

![Day-10 conditional 3-month yield estimates per $100M of Ethereum BUIDL flow. In 2026, gross and reserve-adjusted outflows correspond to rises of 5.97 and 4.88 bp, respectively. Whiskers show pointwise 95% intervals.](evidence/fund-yield-response.png)

**2026.** Through November 24, a $100M outflow was associated with a 5.97 bp rise in yields after 10 weekdays, or 4.88 bp after the adjustment. The adjusted figure rests on one late-August episode: leaving August 2026 out gives +6.35 bp [−6.12, +18.81], which includes zero. [Results](docs/RESULTS.md#sign-asymmetry-test)

**November 27, 2026 correction.** Shares sent by mapped reserve wallets remain in that group while awaiting burn, including $200M from Grove on September 16. [Correction details](docs/RESULTS.md#november-27-2026-settlement-correction)

## Results

| Test | Finding |
| --- | --- |
| **Ethereum BUIDL, March 2024–November 2026** | Day-10 gross signed-flow estimates imply **+7.18 bp per $1B inflow** and **+6.57 bp per $1B outflow**. After removing mapped reserves the outflow estimate is **−0.67 bp per $1B [−3.35, 2.00]**, indistinguishable from zero, but only because of one $1.8B transfer into Anchorage on 2025-10-13 that burned nothing. Without October 2025 the outflow estimate is **+15.56 bp per $1B [+1.05, +30.07]** adjusted and **+9.86 [+2.06, +17.67]** gross, the only one of 33 single-month deletions that moves the adjusted interval off zero. A rule-based mint/burn-only adjustment, which ignores transfers into mapped wallets, gives **+1.53 bp per $100M [+0.09, +2.98]** for the full sample, with 26 of 33 deletions keeping the interval off zero (`python -m scripts.leave_out` prints all of these). The day-10 pooled slope is **−1.31 bp/$B [−5.38, 2.76]** (pointwise 95%). [Fund results](docs/RESULTS.md#observed-ethereum-buidl-fund-flows) |
| **2026 through November** | Per $100M outflow, day-10 estimates are **+5.97 bp [3.87, 8.07]** gross and **+4.88 bp [1.85, 7.90]** after removing mapped reserves (pointwise 95%). The adjusted estimate rests on August 2026: without it, **+6.35 bp [−6.12, +18.81]**. The gross estimate survives every month deletion (largest upper bound −25.3 bp/$B). The adjusted day-10 pooled slope interval includes zero. [2026 estimates and sensitivities](docs/RESULTS.md#sign-asymmetry-test) |
| **Public stablecoin IV, 2021–March 2026** | The reconstructed instrument closely matches the paper's daily moments. Day 10 is **−3.49 bp per +$3.5B**, compared with roughly **−4 bp** in the paper. The simultaneous band includes zero throughout. The published impact coding and full inputs remain unverified. [Stablecoin benchmark](docs/RESULTS.md#june-baseline-and-public-reconstruction) · [Benchmark chart](docs/RESULTS.md#stablecoin-paths-and-asymmetry) |
| **Stablecoin sign test** | The day-10 outflow first-stage **F=2.64** and the weak-IV region is unbounded along the outflow slope. The signed structural equality test gives **p=.513**. [Stablecoin sign test](docs/RESULTS.md#approximate-stablecoin-sign-test) |

### What this means for tokenization teams

In the 2026 day-10 sample, removing mapped reserve exposure cuts the five-weekday flow SD from $85.2M to $29.3M, an 88% drop in variance. Mapped wallets held 39.4% of observed Ethereum BUIDL on the ECB benchmark date and 78.9% on the NBER date. Adding these reserve positions to BUIDL supply counts the same shares twice. [Concentration and reserve accounting](docs/RESULTS.md#concentration-and-reserve-accounting) · [Daily ledger CSV](evidence/buidl-ethereum-daily.csv)

| UTC close | Gross $M | Anchorage | Spark | Grove | Frax | Grove Basin | Mapped $M | Share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025-12-31 | 496.10 | 0.98 | 0.00 | 178.97 | 15.46 | 0.00 | 195.41 | 39.4% |
| 2026-05-04 | 1,268.68 | 0.00 | 0.00 | 984.76 | 15.63 | 0.00 | 1,000.38 | 78.9% |
| 2026-11-24 | 406.38 | 0.00 | 0.00 | 0.00 | 15.91 | 0.00 | 15.91 | 3.9% |

Balances are in nominal $M. FIFO reserve lots awaiting burn were zero at all three closes. [Provenance and reuse](docs/SOURCES.md#daily-buidl-ledger)

### Prior art and contribution

NBER Working Paper 35412 measures tokenized Treasury sector flows and leaves the yield effect open. The Georgetown Psaros Center studies returns and fragmentation. The ECB and BIS document the concentration and structure of tokenized funds. This project estimates a conditional yield association for two observable share classes and tests how it changes when mapped stablecoin-linked holdings are removed. [Prior art](docs/RESULTS.md#prior-art-and-contribution)

## How it works

`scripts/fund_snapshot.py` fetches public Ethereum transfer history and macro inputs. `scripts/replicate.py` rebuilds the stablecoin market-cap flow and granular instrument. `scripts/extend.py` runs signed local projections and weak-instrument tests, and `scripts/projections.py` constructs HAC intervals and simultaneous bands. [Method](docs/METHOD.md)

## Run it

Use Python 3.12, 3.13 or 3.14, curl and network access. The analysis endpoints use public reads and require zero credentials.

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements-figure.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/mutation_probe.py   # reruns single-line mutants against the tests
.venv/bin/python -m scripts.leave_out        # prints the leave-outs, the 1-of-33 deletion count and the mint/burn-only sensitivity

.venv/bin/python -m scripts.snapshot refetch --directory data/stablecoin/refetch
.venv/bin/python -m scripts.replicate --live --directory data/stablecoin/refetch --output data/stablecoin/rerun.json
.venv/bin/python -m scripts.extend stablecoin --live --directory data/stablecoin/refetch --output data/stablecoin/extension-rerun.json

.venv/bin/python -m scripts.fund_snapshot chain
.venv/bin/python -m scripts.fund_snapshot macro
.venv/bin/python -m scripts.extend fund --output data/funds/rerun.json \
  --daily-output data/funds/buidl-ethereum-daily.csv

.venv/bin/python -m scripts.figure --kind fund --input data/funds/rerun.json --output data/funds/fund-yield-response.png --check
.venv/bin/python -m scripts.figure --kind stablecoin --input data/stablecoin/extension-rerun.json --output data/stablecoin/stablecoin-yield-response.png --check
```

The figures also build directly from committed estimates with `python -m scripts.figure --kind fund --check` and `--kind stablecoin --check`. Both validate chart data against the input JSON. [Bundled OFL fonts](assets/fonts/README.md)

The Ethereum download can take several minutes and resumes from locally cached transfer pages. The stablecoin refetch writes request and content-comparison receipts. If Treasury Fiscal Data is unavailable, it uses TreasuryDirect awards and a pinned U.S. Treasury closing-balance extract. The original provider bodies stay local. [Verification commands and expected output](docs/RESULTS.md#reproduction)

## Repository layout

- `docs/` contains the method, results, source, decision and review records.
- `evidence/` contains source receipts, aggregate estimates, the daily Ethereum ledger, the federal closing-balance extract and the figures.
- `posts/` contains source-linked text drafts.
- `scripts/` and `tests/` contain the reproduction commands and synthetic tests.
- `data/` is the ignored local directory for provider responses and reruns.

## Documentation

- [Index](docs/README.md) links the research records.
- [Method](docs/METHOD.md) describes the input construction, timing, inference and limits.
- [Results](docs/RESULTS.md) gives the baseline comparison, fund paths and sign tests.
- [Sources](docs/SOURCES.md) lists the providers, contract provenance and reuse terms.
- [Decisions](docs/DECISIONS.md) records the pre-estimation protocol and power calculation.
- [Quality review](docs/QUALITY.md) preserves the independent reviews (rounds 1–6, score trend 5 → 6 → 7 → 8 → 7 → 7).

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

## Roadmap

Where this study goes next and what each step needs: [ROADMAP.md](ROADMAP.md).
