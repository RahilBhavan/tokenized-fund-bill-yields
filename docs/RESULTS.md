# Results

**Correction pending.** A mapped reserve sent shares for redemption one day before the issuer burned them. Same-day wallet subtraction misclassified the intervening balance. The 2026 reserve-adjusted estimates, chart and draft are under correction. [Final review](QUALITY.md).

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

| Horizon | Positive GIV slope [95%] | Negative GIV slope [95%] | Difference [95%] | Wald p | May-style interaction p | IV own-sign F, inflow / outflow | AR equality p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0, modified | −0.36 [−0.71, −0.02] | 0.22 [−0.25, 0.68] | −0.58 [−1.27, 0.11] | .099 | .602 | 85.13 / 5.55 | .556 |
| 10 | −2.13 [−3.80, −0.46] | 0.82 [−1.01, 2.66] | −2.96 [−5.93, 0.02] | .052 | .598 | 33.81 / 2.64 | .513 |
| 13 | −2.77 [−5.05, −0.50] | 1.58 [−0.71, 3.86] | −4.35 [−8.33, −0.37] | .032 | .692 | 33.02 / 2.67 | .316 |

Reduced-form units are bp per GIV percentage point. The positive-GIV slope points to lower yields at each primary horizon, with pointwise intervals below zero. The negative-GIV slopes are imprecise, and the point estimates also imply lower yields for negative shocks. This contrasts with the larger outflow response in the May 2025 draft's Eq. (7), which used a different instrument and structural scaling. [May 2025 draft](https://files-scs.pstatic.net/2026/01/22/CV5BWSDKR5/work1270.pdf)

At the three primary horizons, the reduced-form difference excludes zero pointwise only at day 13. Its simultaneous interval includes zero at all three. Across the full path the simultaneous interval excludes zero at day 21. The OLS interaction band includes zero throughout. The joint AR grid reaches both outflow boundaries at days 10 and 13 (±40 bp/$B). Its axial limits certify an unbounded outflow region at those horizons. The equality profile does not reject at any primary horizon. The negative-side first stage is weak, so these data fail to separately identify a usable structural outflow response at medium horizons. The reduced form characterizes reactions to positive and negative instrument values. [All signed paths, AR confidence grids and diagnostics](../evidence/stablecoin-extension.json) · [Sign convention and AR construction](METHOD.md#signed-flows-and-uncertainty)

## Observed Ethereum BUIDL fund flows

**At day 10, large Ethereum BUIDL moves in either direction lined up with higher 3-month bill yields in the full sample, and the pooled directional slope was inconclusive. In 2026, outflows lined up with higher yields and the negative pooled day-10 association persisted after subtracting mapped reserves.** Gross signed-slope equality rejects in both samples. Adjusted equality is sensitive to horizon and FOMC timing. These regressions cannot tell whether fund flows move yields. [Fund estimates](../evidence/fund-results.json)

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

If fund purchases compress bill yields and fund sales raise them, both signed slopes should be negative. The full-sample day-10 inflow slope of +7.18 [1.72, 12.64] has the opposite sign. Together with the negative outflow slope, it forms a V and is consistent with confounding or reverse causality. The gross equality rejection captures that shape. Comparing absolute effects would ask a different question about which side is larger.

The gross difference band excludes zero at h=6–12 and 22–23 for the full sample, and h=4–19 and 23 in 2026. At day 10, a $100M 2026 gross net burn is associated with **+5.97 bp** (pointwise 95% interval **[+3.87, +8.07]**). The reserve-adjusted counterpart is **+2.84 bp** (interval **[−0.09, +5.77]**). The latest usable treatment date at impact is November 20 and at day 10 it is November 10. Outcome and control availability determine complete-case dates. A complete December 2026 sample awaits source releases.

### Coverage and control sensitivities

Each row reports the day-10 signed-slope difference in bp/$B [pointwise 95% interval]. The original sensitivity paths report both pointwise and simultaneous intervals in the JSON.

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

### Pooled directional slopes

This exploratory single-slope fit uses the same day-10 rows as the signed fit. Units are bp/$B. The four day-10 simultaneous intervals span zero. The two 2026 pointwise intervals exclude zero.

| Sample | Treatment | Slope [pointwise 95%] | Simultaneous 95% |
| --- | --- | ---: | ---: |
| Full | Gross | −1.31 [−5.38, 2.76] | [−7.42, 4.81] |
| Full | Less mapped reserves | 2.28 [−0.48, 5.04] | [−1.81, 6.37] |
| 2026 | Gross | −23.19 [−42.10, −4.28] | [−51.74, 5.35] |
| 2026 | Less mapped reserves | −17.47 [−29.87, −5.07] | [−36.97, 2.03] |

The full-sample directional result is horizon-specific. The exploratory pooled bands exclude zero on the positive side at days 27–33 for gross flow and 31–39 for adjusted flow. The 2026 gross band excludes zero on the negative side at days 27–29 and 33–36. The 2026 adjusted band spans zero at every horizon. These bands cover each path individually. [Pooled and split paths](../evidence/fund-results.json)

### Exploratory calendar, timing and influence checks

Entries are day-10 signed-slope differences in bp/$B with pointwise 95% intervals unless indicated. The January–November 2026 treatment-window exclusion removes 37 of 187 rows. The full-sample exclusion removes 115 of 572. These are scheduled statement dates, so the checks capture calendar sensitivity rather than monetary-policy surprises. [Fed FOMC calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) · [Diagnostic definitions](METHOD.md#exploratory-fund-diagnostics)

| Check | Full gross | Full adjusted | 2026 gross | 2026 adjusted |
| --- | ---: | ---: | ---: | ---: |
| No FOMC decision in treatment window | 14.58 [7.12, 22.05] | 5.27 [−1.90, 12.43] | 59.18 [35.23, 83.13] | 50.81 [14.92, 86.69] |
| Decision-day dummy at t | 13.73 [6.78, 20.68] | 4.93 [−1.86, 11.72] | 57.44 [35.20, 79.67] | 20.11 [−15.83, 56.05] |
| Lead placebo, t+11 to t+16 | 5.25 [−1.44, 11.93] | 2.55 [−3.10, 8.20] | 13.28 [−10.96, 37.52] | 30.44 [−5.03, 65.92] |
| Lag placebo, t−15 to t−10 | 2.81 [−4.04, 9.65] | 7.09 [0.27, 13.91] | −19.45 [−40.77, 1.87] | −0.90 [−26.42, 24.62] |
| Leave one month out, estimate range | [10.72, 19.22] | [−0.75, 23.05] | [46.03, 68.44] | [1.43, 67.14] |
| Smallest leave-out lower 95% bound | 3.46 | −6.87 | 20.55 | −30.00 |
| Fixed-b 95% interval | [6.58, 20.92] | [−2.05, 11.96] | [33.71, 83.46] | [−24.02, 59.70] |

The gross difference stays positive in all month deletions and rejects with fixed-b critical values of 2.02 (full sample) and 2.15 (2026), against t-statistics of 3.88 and 5.07. The adjusted 2026 difference is inconclusive in the baseline day-10 fit and with the decision-day dummy. It excludes zero pointwise after dropping treatment windows around meetings and simultaneously at day 13. The adjusted 2026 pooled slope survives the day dummy pointwise (−16.20 [−28.53, −3.87]), but the interval widens across zero after the exclusion (−11.72 [−38.85, 15.40]). The full-sample adjusted lag placebo excludes zero pointwise, and the 2026 gross lag placebo leans negative (p=.074). These exploratory timing results leave room for confounding. The full-sample gross lead estimate of 5.25 [−1.44, 11.93] is close to the independent review's 5.24 [−1.33, 11.81]. The table uses exact weekday shifts with complete-case filtering after the shift. [Round 2 review](QUALITY.md) · [All sensitivity coefficients](../evidence/fund-results.json)

### Largest day-10 flow windows

The five largest absolute flows per treatment and sample are ranked among the day-10 regression rows. The table shows the largest address contributions in $M and the raw outcome in bp. Open the JSON for all addresses, amounts, groups, and FOMC dates. Overlapping windows often represent one episode. Anchorage dominates the October 2025 gross windows and Grove dominates the September 2026 gross windows. Several overlap the corresponding FOMC announcement. [Window and address evidence](../evidence/fund-results.json) · [Wallet role sources](SOURCES.md#fund-sources-and-coverage)

| Sample and flow | Window (t−5, t] | Net flow, $M | Yield change, bp | Largest address contributions, $M |
| --- | --- | ---: | ---: | --- |
| Full gross | 2025-10-17 → 2025-10-24 | −1,498.4 | −3 | Anchorage −1,498.9 |
| Full gross | 2025-10-16 → 2025-10-23 | −1,498.3 | −3 | Anchorage −1,498.8 |
| Full gross | 2025-10-22 → 2025-10-29 | −999.1 | +6 | Anchorage −999.6 |
| Full gross | 2025-10-20 → 2025-10-27 | −998.9 | +2 | Anchorage −999.4 |
| Full gross | 2025-09-25 → 2025-10-02 | +697.0 | +1 | 0x3a52…cb8b +471.0, 0xdbef…b910 +180.0, 0x72be…b63d +40.7 |
| Full less mapped reserves | 2025-10-10 → 2025-10-17 | −1,799.0 | −13 | Anchorage −1,799.8 |
| Full less mapped reserves | 2025-10-08 → 2025-10-15 | −1,798.8 | −9 | Anchorage −1,799.8 |
| Full less mapped reserves | 2025-10-09 → 2025-10-16 | −1,798.8 | −11 | Anchorage −1,799.8 |
| Full less mapped reserves | 2025-09-25 → 2025-10-02 | +696.7 | +1 | 0x3a52…cb8b +471.0, 0xdbef…b910 +180.0, 0x72be…b63d +40.7 |
| Full less mapped reserves | 2025-09-26 → 2025-10-03 | +686.2 | −2 | 0x3a52…cb8b +471.1, 0xdbef…b910 +210.0, 0x9283…5800 +4.9 |
| 2026 gross | 2026-09-10 → 2026-09-17 | −384.5 | +3 | Grove −374.7, 0x2e18…c4a8 −10.0 |
| 2026 gross | 2026-09-11 → 2026-09-18 | −361.5 | +7 | Grove −349.7, 0x2e18…c4a8 −10.0, 0xf19a…49e8 −2.0 |
| 2026 gross | 2026-09-15 → 2026-09-22 | −347.7 | +4 | Grove −324.8, 0xf2f4…510f −11.1, 0x2e18…c4a8 −10.0 |
| 2026 gross | 2026-09-14 → 2026-09-21 | −347.7 | +8 | Grove −324.8, 0xf2f4…510f −11.1, 0x2e18…c4a8 −10.0 |
| 2026 gross | 2026-09-16 → 2026-09-23 | −288.6 | +6 | Grove −274.9, 0xf2f4…510f −11.1, 0x2e18…c4a8 −10.0 |
| 2026 less mapped reserves | 2026-09-16 → 2026-09-23 | −213.8 | +6 | Grove −200.0, 0xf2f4…510f −11.1, 0x2e18…c4a8 −10.0 |
| 2026 less mapped reserves | 2026-09-09 → 2026-09-16 | +200.2 | +9 | Grove +200.0 |
| 2026 less mapped reserves | 2026-07-14 → 2026-07-21 | +139.4 | +3 | 0xf8b2…2e0c +135.2, 0xf19a…49e8 +4.0 |
| 2026 less mapped reserves | 2026-07-13 → 2026-07-20 | +139.4 | +6 | 0xf8b2…2e0c +135.2, 0xf19a…49e8 +4.0 |
| 2026 less mapped reserves | 2026-07-10 → 2026-07-17 | +134.4 | −1 | 0xf8b2…2e0c +135.2, 0x68a9…dff1 −4.9, 0xf19a…49e8 +4.0 |

### Concentration and reserve accounting

Shares below are covariance contributions to five-weekday flow variance on the day-10 rows. The adjusted mapped component includes debits and credits from subtracting each mapped wallet’s signed balance change. Transfers into those wallets can create a large adjusted flow even without a matching contemporaneous burn. The JSON also gives standalone variances, which omit cross-group covariance. [Definitions](METHOD.md#exploratory-fund-diagnostics) · [Group results and balance histories](../evidence/fund-results.json)

| Sample and flow | Flow SD, $M | Mapped reserve | Issuer routing | Top 10 unmapped | Rest |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full gross | 169.3 | 63.0% | 0.0% | 1.7% | 35.2% |
| Full less mapped reserves | 165.2 | 63.2% | 0.0% | 1.9% | 34.9% |
| 2026 gross | 85.2 | 85.8% | 0.0% | 11.1% | 3.1% |
| 2026 less mapped reserves | 36.5 | 34.6% | 0.0% | 60.4% | 5.0% |

At the cutoff, the top two unmapped addresses, `0x68a9…dff1` and `0xf8b2…2e0c`, hold $113.55M and $100.80M, or 89.5% of the $239.42M BUIDL-I supply. The ledger and archive `balanceOf` agree. Those addresses’ beneficial owners are unidentified. Securitize’s five Ethereum on/offramp addresses closed every day at zero in both ledgers. The RLUSD offramp processed 24 transfer logs and reached an intraday peak of $3M in BUIDL. The three USDC contracts show intraday activity in BUIDL-I, including a $22.99M peak at the larger onramp. The USDtb offramp shows no BUIDL transfers. RLUSD is included in the seven-asset stablecoin control. The redemption wallet finished at zero in both classes, with daily closing peaks of $25.41M in BUIDL and $200M in BUIDL-I. FIFO assigns its burns to upstream addresses. Intra-day custody and beneficial ownership can differ from this token-lot attribution. [Issuer routing and RPC checks](../evidence/fund-followup-checks.json)

**What this means for tokenization teams.** Mapped addresses contribute 85.8% of gross day-10 flow variance in 2026 under this attribution. Subtracting their balance changes reduces SD from $85.2M to $36.5M, about an 82% reduction in variance. The same bill-market exposure can show up in stablecoin growth and fund issuance when a stablecoin issuer uses new reserves to buy fund shares. Trace overlaps before combining the series. The NBER w35412 universe includes reserve positions and provides a scale comparison. The decomposition applies only to the two Ethereum ledgers and cannot quantify sector-wide double counting. [NBER WP 35412](https://www.nber.org/papers/w35412)

### NAV comparison feasibility

USTB and USYC are omitted from the comparison regressions after six archive checkpoints. USTB had 2.30M Ethereum units on March 1, 2024, but both checked oracles returned empty data. Its Chainlink feed returned a later price and the continuous oracle returned $11.291542 at the cutoff. USYC's current oracle returned no data on March 1. Its legacy oracle returned $1.03352153 then and $1.14472659 at the cutoff. Where both returned prices, the tested values agree within $0.00000001 after applying their 8- and 18-decimal scales. The legacy oracle is a viable Ethereum NAV source at the checkpoints. The public checks leave non-Ethereum and book-entry unit balances, bridge transfers and daily reconciliation unverified. An Ethereum-only price-weighted supply series would still confound chain reallocations with subscriptions and redemptions. [Decision](DECISIONS.md#round-2-follow-up-diagnostics) · [Archive receipt](../evidence/fund-followup-checks.json)

## Prior art and contribution

Lin, Prasad, Rabetti and Zhang combine 17 protocols, estimate sector flow volatility and leave the yield effect open. Their May 4, 2026 universe includes stablecoins, mixed products and reserve positions, so it is a scale benchmark for our two-contract ledger. Aggarwal, Song and Zhao study returns, costs and fragmentation across 79 products using RWA.xyz. The ECB and BIS document concentration and the distinction between shares issued onchain and underlying portfolios held offchain. Burgess and Ume find weak evidence of routine stablecoin–yield associations in their indexed abstract. [NBER WP 35412](https://www.nber.org/papers/w35412) · [Georgetown report](https://finpolicy.georgetown.edu/wp-content/uploads/2026/09/Psaros-Center-Tokenization-Sept-2026.pdf) · [ECB bulletin](https://www.ecb.europa.eu/press/financial-stability-publications/macroprudential-bulletin/html/ecb.mpbu202604_04.en.html) · [BIS Bulletin 115](https://www.bis.org/publications/bulletin-115-rise-tokenised-money-market-funds) · [Burgess and Ume abstract](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7362466)

The May 2025 BIS draft tested asymmetry with a crypto-price IV and reported roughly +6–8 bp for outflows against about −3 bp for inflows, with borderline outflow precision. The June 2026 GIV paper omits the formal test. Here the signed public GIV helps diagnose the weak outflow side. The observed Ethereum ledger supplies a directly checked but narrow fund-flow measure and an interval for the corresponding conditional yield association. [May 2025 draft, Eq. (7)](https://files-scs.pstatic.net/2026/01/22/CV5BWSDKR5/work1270.pdf) · [June revision](https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf)

## Reproduction

Use the public steps in the [README](../README.md#run-it). The round 2 repair rerun used an isolated checkout with no original provider archive, Python 3.13, and pinned dependencies. All 30 tests passed. The stablecoin diagnostic matched byte for byte. The stablecoin extension matched after excluding fetch-method metadata. Fund estimates and the normalized macro panel matched after excluding fund response-byte hashes. The prespecified fund paths match the pre-repair estimates exactly.

The new stablecoin refetch had 18 exact-byte matches and 39 canonical-observation matches across 57 responses. The Ethereum refetch matched all 19,408 normalized transfers, SHA-256 `95c9048a0f60d99fd05b3c29c0f9e057b043ad2380d0a3eb0cfe10478bf1da40`. The normalized macro panel matched `a6606e5a53e4340d728dd54b0bc77c68f858d2442d23efbde01c352d65c6d187`. Provider revisions may change a future refetch. The receipts expose such changes. [Source receipts and reuse terms](SOURCES.md#archive-and-redistribution)

Run `python -m scripts.check_estimates` after the README refetch. The separate implementation jointly fit the full design via least squares and reconstructed Bartlett HAC by direct lag-product sums on the weekday calendar. It matched all 1,356 fund fits (split and pooled paths, FOMC, placebos and leave-month-out) to maximum absolute discrepancies of 8.70 × 10⁻¹⁰ bp/$B in coefficients and 4.09 × 10⁻⁸ bp/$B in standard errors. The 41 stablecoin signed reduced-form fits matched to 3.09 × 10⁻¹¹ in coefficients and 9.30 × 10⁻¹² in standard errors. The tests separately cover the sup-t correlation cases and brute-force AR equality profile. Both cards also matched their committed PNGs byte for byte on the same renderer in this rerun. The figure checks use plotted data and geometry for portability. [Regression and inference tests](../tests)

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

The routing and NAV checkpoint receipt can also be refreshed with keyless requests. This check writes a new local receipt for the pinned blocks and records the access date and issuer feed hash.

```bash
curl -fsSL 'https://public-feed.securitize.io/asset-info?symbol=BUIDL' -o data/funds/issuer-feed.json
python -m scripts.fund_probe --issuer-copy data/funds/issuer-feed.json --output data/funds/followup-checks.json
```
