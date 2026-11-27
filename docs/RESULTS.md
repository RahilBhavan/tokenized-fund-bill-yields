# Results

This report separates the June 2026 BIS baseline, the approximate stablecoin tests and the observed Ethereum BUIDL estimates.

## June baseline and public reconstruction

**The public IV path reaches −3.49 bp at day 10 per +$3.5B in five-weekday stablecoin inflows, close to the June BIS paper’s roughly −4 bp.** The published impact estimate is −0.71 bp. We could not recover the authors’ mixed-source instrument, complete controls or impact implementation. The printed outcome and two 3-month change controls are algebraically dependent at h=0, with a maximum identity error of 2.22×10⁻¹⁶ bp on 1,154 rows. Removing the contemporaneous 3-month change gives −0.53 bp. The author-baseline verification gate stays closed, with no observed author-baseline coefficient to compare with the pre-specified [−1.42, −0.355] bp range. [BIS WP 1270, §3.3–3.4](https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf) · [Archived diagnostic](../evidence/stablecoin-results.json)

| Horizon | June BIS text, bp per +$3.5B | Public diagnostic, bp per +$3.5B |
| --- | ---: | ---: |
| Impact | −0.71 | Literal fit degenerate. Modified fit −0.53 |
| 10 weekdays | About −4 | −3.49 |
| 13 weekdays | About −5 | −4.00 |
| 20–25 weekdays | About −3 to −4 across the broader day 10–25 window, excluding the trough | −5.55 to −4.59 |

The public estimate recovers the direction and magnitude at medium horizons, with larger compression later in the window. The intercept-only five-day GIV first stage is $1.00B per instrument percentage point, HAC F=46.7 and R²=.094. The paper's DeFiLlama-only comparison is $1.04B, 42.0 and .097. The mixed-source baseline is $1.14B, 54.4 and .123. [BIS Table 2](https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf) · [First-stage output](../evidence/stablecoin-results.json)

### Published and public moments

Each cell is n / mean / SD / minimum / maximum. The public columns use the full weekday grid. Missing provider dates stay missing. BTC and ETH log-price summaries are in the JSON. The paper's Tables 1 and 5 give no corresponding moments for those two series. Individual token flows enter the public aggregate, while the mixed-source MMF, ETF, OIS, gold, CESI and MCI controls were unavailable. [BIS Tables 1 and 5](https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf) · [Public output](../evidence/stablecoin-results.json)

| Variable | Published | Public |
| --- | --- | --- |
| Five-day stablecoin flow ($B) | 1362 / 0.88 / 1.74 / −4.18 / 11.5 | 1362 / 0.881 / 1.738 / −4.179 / 11.539 |
| 13-week auction amount ($B) | 1367 / 14.4 / 29.4 / 0.00 / 96.1 | 1367 / 14.49 / 29.45 / 0.00 / 96.14 |
| Effective fed funds rate (%) | 1314 / 3.24 / 2.07 / 0.05 / 5.33 | 1314 / 3.24 / 2.07 / 0.05 / 5.33 |
| 1-month yield (%) | 1310 / 3.30 / 2.14 / 0.00 / 6.02 | 1310 / 3.30 / 2.14 / 0.00 / 6.02 |
| 3-month yield (%) | 1310 / 3.37 / 2.10 / 0.01 / 5.63 | 1310 / 3.37 / 2.10 / 0.01 / 5.63 |
| 6-month yield (%) | 1310 / 3.40 / 2.01 / 0.02 / 5.61 | 1310 / 3.40 / 2.01 / 0.02 / 5.61 |
| 1-year yield (%) | 1310 / 3.33 / 1.87 / 0.04 / 5.49 | 1310 / 3.33 / 1.87 / 0.04 / 5.49 |
| 2-year yield (%) | 1310 / 3.22 / 1.64 / 0.09 / 5.19 | 1310 / 3.22 / 1.64 / 0.09 / 5.19 |
| 10-year yield (%) | 1310 / 3.41 / 1.14 / 0.93 / 4.98 | 1310 / 3.41 / 1.14 / 0.93 / 4.98 |
| GIV, weekday daily (pp) | 1367 / 0.04 / 0.20 / −0.71 / 1.07 | 1366 / 0.037 / 0.203 / −0.699 / 1.058 |
| GIV, 5-weekday sum (pp) | 1367 / 0.21 / 0.53 / −1.90 / 2.48 | 1362 / 0.186 / 0.534 / −2.049 / 2.503 |
| TGA closing balance ($B) | 1365 / 652 / 294 / 44.8 / 1669 | 1314 / 653.46 / 293.00 / 22.89 / 1664.60 |
| ON RRP ($B) | 1308 / 945 / 844 / 0.00 / 2554 | 1308 / 944.96 / 844.16 / 0.00 / 2553.72 |
| VIX | 1367 / 19.3 / 5.25 / 11.9 / 52.3 | 1345 / 19.36 / 5.26 / 11.86 / 52.33 |
| Log S&P 500 | 1367 / 8.49 / 0.19 / 8.18 / 8.85 | 1316 / 8.49 / 0.19 / 8.18 / 8.85 |
| Log Brent | 1367 / 4.37 / 0.16 / 3.93 / 4.85 | 1326 / 4.38 / 0.17 / 3.92 / 4.89 |
| Log broad dollar, Fed substitute | 1367 / 4.79 / 0.04 / 4.71 / 4.87 | 1310 / 4.79 / 0.04 / 4.71 / 4.87 |

The pooled clipping rule clips 35,501 of 163,285 active pair-days (21.7%). Exact zero growth occurs on 45,165 (27.7%), consistent with stale inputs contributing to a zero pooled median. The weekday daily GIV matches the paper's moments closely. Per-pair MAD clipping lowers the unconditional first-stage HAC F to 0.05. The unclipped instrument has F=16.7 and a negative first-stage slope. Similar pooled moments corroborate the reconstruction choice while leaving the authors' clipping implementation uncertain. [Clipping diagnostics](../evidence/stablecoin-results.json)

## Stablecoin paths and asymmetry

![Public 3-month yield response after a $3.5B stablecoin inflow. The simultaneous band includes zero across all 41 horizons.](../evidence/stablecoin-yield-response.png)

The chart uses the inherited controls at h>0 and modified controls at h=0 (diamond). Controlling for the contemporaneous 3-month change at h>0 conditions on a potential response to the flow. The all-horizon sensitivity drops it. Each cell below is estimate [pointwise 95% interval] in bp per +$3.5B. These intervals use weekday-calendar HAC. The original output uses complete-row HAC with a different adjacency convention. [Every horizon, both intervals and OLS comparator](../evidence/stablecoin-extension.json)

| Horizon | Public IV | IV without contemporaneous 3-month change | Public-controls OLS |
| --- | ---: | ---: | ---: |
| 0 | −0.53 [−1.24, 0.18] | −0.53 [−1.24, 0.18] | −0.18 [−0.43, 0.06] |
| 10 | −3.49 [−6.96, −0.01] | −3.74 [−7.29, −0.19] | −1.22 [−2.78, 0.34] |
| 13 | −4.00 [−8.35, 0.36] | −4.22 [−8.61, 0.16] | −1.77 [−3.67, 0.13] |
| 20 | −5.22 [−10.39, −0.06] | −5.33 [−10.46, −0.19] | −2.65 [−4.64, −0.67] |

In the legacy output the pointwise intervals exclude zero at h=6–9, 11–12, 20 and 22. Weekday-calendar HAC also gives a marginal day-10 interval excluding zero in the inherited extension path. The simultaneous 95% bands include zero at every horizon for the inherited IV path, the modified IV path and the linear OLS path. This applies to the entire 0–40 test family per path.

### Approximate stablecoin sign test

There are 466 negative-flow windows out of 1,362 before applying LP controls. For signed negative exposure, the response to an outflow of size one is the negative of the reported negative-side slope. The Wald test compares the two signed slopes. The May-style OLS interaction uses the same sign threshold on observed market-cap flow, so the split is endogenous. The reduced-form split uses GIV sign.

| Horizon | Reduced-form GIV difference, bp per instrument percentage point [95%] | Wald p | May-style interaction p | IV own-sign F, inflow / outflow | AR equality p |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0, modified | −0.58 [−1.27, 0.11] | .099 | .602 | 85.13 / 5.55 | .556 |
| 10 | −2.96 [−5.93, 0.02] | .052 | .598 | 33.81 / 2.64 | .513 |
| 13 | −4.35 [−8.33, −0.37] | .032 | .692 | 33.02 / 2.67 | .316 |

At the three primary horizons, the reduced-form difference excludes zero pointwise only at day 13. Its simultaneous interval includes zero at all three. Across the full path the simultaneous interval excludes zero at day 21. The OLS interaction band includes zero throughout. The joint AR grid reaches both outflow boundaries at days 10 and 13 (±40 bp/$B). Its axial limits certify an unbounded outflow region at those horizons. The equality profile does not reject at any primary horizon. The negative-side first stage is weak, so these data fail to separately identify a usable structural outflow response at medium horizons. The reduced form characterizes reactions to positive and negative instrument values. [All signed paths, AR confidence grids and diagnostics](../evidence/stablecoin-extension.json) · [Sign convention and AR construction](METHOD.md#signed-flows-and-uncertainty)

## Observed Ethereum BUIDL fund flows

**Gross Ethereum BUIDL flows showed asymmetric yield associations at day 10. Removing mapped reserves weakened the day-10 result in both samples.** The gross association survived path-wide uncertainty at day 10. At day 13 the reserve-adjusted 2026 difference still excluded zero path-wide. These tests distinguish gross and adjusted issuance and their conditional associations. [Fund estimates](../evidence/fund-results.json)

### Coverage

We reconstructed 999 UTC dates from March 1, 2024 through November 24, 2026 for both Ethereum BUIDL share classes. The ledger uses 17,742 transfers from the original class and 1,666 from BUIDL-I. The two series reconcile at five archive blocks, including end block 26,488,468. The end value is $406.4M at the issuer's $1 NAV. Mapped wallet peaks include $1.82B at Anchorage, $0.81B at Spark and $0.99B at Grove. The published Ethereum bridge account showed no held token balance in this reconstruction, so the escrow adjustment gives the same path as the mapped-reserve adjustment. It leaves burn-and-mint and other bridge effects unresolved. [Archive checks](../evidence/fund-sources.json) · [Ownership and NAV sources](SOURCES.md#fund-sources-and-coverage)

- On May 4, 2026, the Ethereum ledger showed $1.269B gross, or **8.1%** of the NBER paper's approximately $15.6B sector universe and **45%** of its $2.823B BUIDL figure. The mix of products and measurement conventions differ. [NBER Table 1](https://www.nber.org/papers/w35412)
- On December 31, 2025, the ledger showed $496.1M (about €422M at $1.175 per euro). That is about **6%** of the ECB's roughly €7B TMMF market scale and **28.5%** of the ECB's €1.481B BUIDL NAV for that date. The sector comparison is illustrative. [ECB market estimate](https://www.ecb.europa.eu/press/financial-stability-publications/macroprudential-bulletin/html/ecb.mpbu202604_04.en.html) · [ECB reference rate](https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2025/12/20251231.pdf)

### Sign-asymmetry test

The gross two-class treatment is five-weekday net supply change. Positive and negative columns show **signed slopes** in bp/$B, with pointwise 95% intervals. The implied reaction to a $1B outflow has the opposite sign of the negative slope. Actual flow windows were typically much smaller. The difference tests equality of the signed slopes. The simultaneous column bounds that difference across the entire path. [Model and signs](METHOD.md#signed-flows-and-uncertainty)

| Sample | Horizon | n | Positive slope [95%] | Negative slope [95%] | Difference [95%] | Wald p | Simultaneous 95% difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full | 0 | 601 | 0.46 [−0.37, 1.30] | −0.02 [−0.81, 0.76] | 0.49 [−0.77, 1.74] | .446 | [−1.40, 2.38] |
| Full | 10 | 572 | 7.18 [1.72, 12.64] | −6.57 [−9.72, −3.43] | 13.75 [6.80, 20.70] | <.001 | [3.28, 24.22] |
| Full | 13 | 566 | 5.16 [−2.54, 12.86] | −6.72 [−10.17, −3.26] | 11.88 [2.98, 20.77] | .009 | [−1.54, 25.29] |
| 2026 | 0 | 198 | −0.01 [−3.08, 3.06] | −1.60 [−6.96, 3.77] | 1.59 [−4.47, 7.64] | .607 | [−7.43, 10.60] |
| 2026 | 10 | 187 | −1.08 [−12.89, 10.72] | −59.67 [−80.68, −38.66] | 58.59 [35.93, 81.24] | <.001 | [24.84, 92.34] |
| 2026 | 13 | 183 | 10.60 [1.07, 20.13] | −80.21 [−101.45, −58.97] | 90.81 [70.95, 110.67] | <.001 | [61.22, 120.40] |

The gross difference band excludes zero at h=6–12 and 22–23 for the full sample, and h=4–19 and 23 in 2026. At day 10, a $100M 2026 gross net burn is associated with **+5.97 bp** (pointwise 95% interval **[+3.87, +8.07]**). The reserve-adjusted counterpart is **+2.84 bp** (interval **[−0.09, +5.77]**). The latest usable treatment date at impact is November 20 and at day 10 it is November 10. Outcome and control availability determine complete-case dates. A complete December 2026 sample awaits source releases.

### Coverage and control sensitivities

Each row reports the day-10 signed-slope difference in bp/$B [pointwise 95% interval]. All paths report both pointwise and simultaneous intervals in the JSON.

| Specification | Full sample | 2026 |
| --- | ---: | ---: |
| Gross two classes | 13.75 [6.80, 20.70] | 58.59 [35.93, 81.24] |
| Omit stablecoin flow | 12.72 [5.51, 19.92] | 58.76 [36.13, 81.38] |
| Omit forward yields | 16.48 [6.75, 26.21] | 85.12 [39.77, 130.48] |
| Trim largest 1% of windows | 19.52 [10.32, 28.72] | 59.23 [37.14, 81.32] |
| Original class only | 10.58 [−15.36, 36.53] | 220.27 [52.77, 387.77] |
| Subtract mapped reserves | 4.96 [−1.83, 11.74] | 17.84 [−20.28, 55.96] |
| Also subtract mapped bridge escrow | 4.96 [−1.83, 11.74] | 17.84 [−20.28, 55.96] |

At day 13, the mapped-reserve difference is 9.95 bp/$B with simultaneous bounds [−3.75, 23.64] in the full sample and 92.94 with bounds [22.74, 163.15] in 2026. Both the horizon and which shares are counted matter. The 2026 day-10 flow SD falls from $85M gross to $36M after subtracting mapped reserves. Across all candidate windows, gross 2026 flows range from −$384M to +$157M. Per-$1B slopes are a reporting scale, with substantial extrapolation for that dollar amount. The narrow Ethereum design cannot rule out unmapped holdings, class and chain moves, yield-driven subscriptions or shared market shocks. Same-day settlement and monthly dividend issuance can change measured units without an equivalent purchase or sale of 3-month bills.

The pre-estimation linear planning MDE was 2.5–5.5 bp/$B full-sample and 4.5–8.6 in 2026 under the sector volatility assumptions. Plugging the actual day-10 gross SD and n into that calculation raises the MDE to **6.57** and **22.84 bp/$B**, respectively. For the day-10 gross regression, the realized HAC MDE for the positive slope, negative slope and equality difference is **7.80 / 4.50 / 9.93** in the full sample and **16.87 / 30.03 / 32.38 bp/$B** in 2026. The measured differences and model intervals therefore speak to large conditional movements. The observed ledger has one fund-chain pair, so no fund GIV was fitted. [Pre-specified MDE](DECISIONS.md#approximate-extension-protocol-fixed-before-new-estimates) · [Complete estimates and sensitivities](../evidence/fund-results.json)

## Prior art and contribution

Lin, Prasad, Rabetti and Zhang combine 17 protocols, estimate sector flow volatility and leave the yield effect open. Their May 4, 2026 universe includes stablecoins, mixed products and reserve positions, so it is a scale benchmark for our two-contract ledger. Aggarwal, Song and Zhao study returns, costs and fragmentation across 79 products using RWA.xyz. The ECB and BIS document concentration and the distinction between shares issued onchain and underlying portfolios held offchain. Burgess and Ume find weak evidence of routine stablecoin–yield associations in their indexed abstract. [NBER WP 35412](https://www.nber.org/papers/w35412) · [Georgetown report](https://finpolicy.georgetown.edu/wp-content/uploads/2026/09/Psaros-Center-Tokenization-Sept-2026.pdf) · [ECB bulletin](https://www.ecb.europa.eu/press/financial-stability-publications/macroprudential-bulletin/html/ecb.mpbu202604_04.en.html) · [BIS Bulletin 115](https://www.bis.org/publications/bulletin-115-rise-tokenised-money-market-funds) · [Burgess and Ume abstract](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7362466)

The May 2025 BIS draft tested asymmetry with a crypto-price IV and reported roughly +6–8 bp for outflows against about −3 bp for inflows, with borderline outflow precision. The June 2026 GIV paper omits the formal test. Here the signed public GIV helps diagnose the weak outflow side. The observed Ethereum ledger supplies a directly checked but narrow fund-flow measure and an interval for the corresponding conditional yield association. [May 2025 draft, Eq. (7)](https://files-scs.pstatic.net/2026/01/22/CV5BWSDKR5/work1270.pdf) · [June revision](https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf)

## Reproduction

Use the public steps in the [README](../README.md#run-it). An isolated checkout passed **16 tests**, fetched the required inputs without the original archive, and reproduced the stablecoin diagnostic and fund output byte for byte. The stablecoin extension matched after excluding fetch-method metadata. The reference environment used Python 3.13 and the pinned requirements.

The stablecoin refetch matched 14 responses byte for byte and another 39 by canonical content. TreasuryDirect matched all 274 auction keys and amounts. The remaining three responses supplied the Treasury closing-balance series, which the pinned 1,314-row federal extract preserved. The Ethereum rerun matched all 19,408 normalized transfers and the same cutoff. Fund controls matched the pinned panel digest. Future provider revisions can change the refetch, and the receipts identify such changes. [Source receipts and reuse terms](SOURCES.md#archive-and-redistribution)

Run these comparisons after the README commands. The stablecoin extension metadata fields identify its fetch mode. The fund comparison also ignores response-byte hashes, which may change without affecting observations. The normalized macro panel hash and all estimates remain in the comparisons.

```bash
cmp evidence/stablecoin-results.json data/stablecoin/rerun.json
diff -u \
  <(jq -S 'del(.mode, .source_comparison, .auction_source)' evidence/stablecoin-extension.json) \
  <(jq -S 'del(.mode, .source_comparison, .auction_source)' data/stablecoin/extension-rerun.json)
diff -u \
  <(jq -S 'del(.macro_input_sha256)' evidence/fund-results.json) \
  <(jq -S 'del(.macro_input_sha256)' data/funds/rerun.json)
```

With the original stablecoin archive locally available, `python -m scripts.snapshot verify` checks all 57 responses by SHA-256 and `python -m scripts.replicate` regenerates the archived diagnostic. The raw archive stays private.
