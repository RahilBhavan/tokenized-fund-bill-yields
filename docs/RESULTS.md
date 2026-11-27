# Stablecoin replication kill test

**Gate closed. The published baseline is unavailable.** The canonical June 2026 BIS revision reports an impact response of **−0.71 bp** for a **+$3.5 billion** five-trading-day stablecoin inflow. The pre-specified passing interval was **[−1.42, −0.355] bp** at h = 0. We could reconstruct the treatment moments and a DeFiLlama-only instrument, but could not obtain the study’s mixed-source instrument or complete controls. The gate has no observed published-baseline estimate. The fund panel, 2026 extension and outflow asymmetry are pending under a separately approved approximate design. [BIS WP 1270, Section 3.4 and Figure 7](https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf) · [Gate and proxy evidence](../evidence/stablecoin-results.json)

## What the public inputs reproduce

The keyless CoinMarketCap market-cap series yielded **1,362** five-weekday flows, with mean **$0.881B** and sample SD **$1.738B**. These round to the paper’s 1,362, $0.88B and $1.74B. DGS3MO yielded **1,310** daily observations with mean **3.373%** and SD **2.096 percentage points**, also matching Table 1 to its published precision. Matching these summaries supports the reconstruction of the treatment and outcome. The original daily data vintage remains unverified. [BIS WP 1270, Table 1](https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf) · [Source receipt](../evidence/stablecoin-sources.json) · [Series summaries](../evidence/stablecoin-results.json)

The DeFiLlama-only five-day GIV’s intercept-only first-stage slope was **$1.00B** in flow per percentage point of the instrument, with **HAC F = 46.7** and **R² = 0.094** on 1,362 rows. The corresponding published DeFiLlama-only comparator was **$1.04B**, **42.0** and **0.097**. The paper’s mixed-source baseline reported **$1.14B**, **54.4** and **0.123**. The public instrument is relevant in this sample. Its first-stage strength alone does not establish the exclusion restriction. [BIS WP 1270, Table 2](https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf) · [First-stage output](../evidence/stablecoin-results.json)

## Impact identity and public estimates

At h = 0, the printed lagged change and the contemporaneous five-day change in the 3-month yield together exactly determine the outcome. The identity held on all **1,154** complete impact rows to floating-point precision, with maximum absolute error **2.22 × 10⁻¹⁶ bp**. The literal specification therefore has no residual variation in the outcome. Dropping the contemporaneous three-month-yield change on the same rows yields **−0.53 bp** in the public sensitivity. It uses a modified specification with a different instrument and fewer controls and cannot open the gate. The study’s actual impact control coding remains unknown. [BIS WP 1270, Equation (4) and accompanying control description](https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf) · [Impact identity and sensitivity output](../evidence/stablecoin-results.json)

| Horizon | Public response (bp per +$3.5B) | HAC SE (bp) | Complete rows | Conditional first-stage HAC F |
| --- | ---: | ---: | ---: | ---: |
| 0, literal specification | Degenerate | — | 1,154 | 61.2 |
| 0, omit contemporaneous 3-month yield change | −0.53 | 0.36 | 1,154 | 61.4 |
| 10 weekdays | −3.49 | 1.82 | 1,102 | 24.4 |
| 13 weekdays | −4.00 | 2.25 | 1,089 | 22.6 |

The modified impact pointwise 95% interval is [−1.24, 0.18] bp, the day-10 interval is [−7.05, 0.07] bp, and the day-13 interval is [−8.42, 0.42] bp, using the unrounded estimates ± 1.96 HAC standard errors. Across the full path, pointwise 95% intervals exclude zero at horizons 6–9, 11–12, 20 and 22. These intervals are calculated separately by horizon. A simultaneous band remains pending. The proxy estimates use the available controls and the DeFiLlama-only instrument. The unresolved input and impact-coding gaps prevent an empirical pass or fail for the published effect. [BIS WP 1270, Section 3.4](https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf) · [All horizon estimates](../evidence/stablecoin-results.json)

## Reproduction evidence

Run `python -m unittest discover -s tests -v`, `python scripts/snapshot.py verify` and `python -m scripts.replicate` from the repository root with the environment in the [README](../README.md). The tests cover the gate, active-pair filtering, winsorization, projection timing and units, exact IV algebra, HAC variance and the degenerate impact regression. The local snapshot verified **57 analysis inputs**. The [source receipt](../evidence/stablecoin-sources.json) also records HTTP access failures for the credentialed CoinMarketCap and Token Terminal routes, the direct SSRN requests and the Yahoo Finance price probes.
