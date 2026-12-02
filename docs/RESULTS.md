# Results

**November 27, 2026 correction.** Shares sent by mapped reserve wallets remain in that group while awaiting burn, including $200M from Grove on September 16. [Correction details](#november-27-2026-settlement-correction)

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

The data cannot tell whether BUIDL flows move bill yields. After accounting for market conditions in the full sample, both inflows and outflows preceded higher 3-month yields after 10 weekdays, with no clear overall direction. In 2026 through November 24, a $100M outflow was associated with a 5.97 bp rise in yields after 10 weekdays, or 4.88 bp after removing mapped stablecoin reserves. [Fund estimates](../evidence/fund-results.json)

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

The gross difference band excludes zero at h=6–12 and 22–23 for the full sample, and h=4–19 and 23 in 2026. At day 10, a $100M 2026 gross net burn is associated with **+5.97 bp** (pointwise 95% interval **[+3.87, +8.07]**). The reserve-adjusted counterpart is **+4.88 bp** (interval **[+1.85, +7.90]**). The adjusted negative slope also excludes zero in the day-10 simultaneous band (−48.76 bp/$B, band [−95.61, −1.90]). **The adjusted 2026 outflow estimate rests on one late-August episode.** Four overlapping five-weekday windows ending August 21–27, 2026 carry the largest adjusted outflows (−$98M to −$120M), almost all from `0xf8b2…2e0c`, an unlabeled holder that also supplied the July inflows below ([windows](#largest-day-10-outflow-windows)). The next largest adjusted outflow is −$31M (window ending October 26). Leaving August out keeps the sign (−63.45 bp/$B, or +6.35 bp per $100M outflow) but widens the interval to [−188.14, 61.23] bp/$B, or [−6.12, +18.81] bp per $100M, which includes zero. No other single-month deletion does that: every other upper bound is at most −11.2 bp/$B. The gross 2026 outflow estimate does not depend on any one month (largest leave-out upper bound −25.3 bp/$B, June). **In the full sample, the near-zero adjusted outflow estimate rests on one transfer.** The adjusted slope is 0.67 bp/$B [−2.00, 3.35], or −0.07 bp per $100M outflow [−0.34, 0.20], against −6.57 gross. On 2025-10-13, $1.8B of BUIDL moved from unmapped holders through `0xa38e…3f68` into Anchorage (`0x2004…8451`) with no mint or burn: gross supply is unchanged that day and Anchorage's balance rises by $1,799.1M. The adjustment subtracts mapped balances, so it books that transfer as a −$1.8B non-reserve outflow. It makes up the three largest adjusted full-sample windows (−$1,799M, raw yield change −9 to −13 bp). Leaving October 2025 out, the adjusted outflow association is +1.56 bp per $100M [+0.10, +3.01] and the gross association is +0.99 [+0.21, +1.77], so dropping the month strengthens the gross slope. That deletion is the only one of 33 that moves the adjusted full-sample interval off zero, so the ex-October figure is a sensitivity, not the corrected estimate. A rule-based mint/burn-only adjustment gives +1.53 [+0.09, +2.98] ([month dependence](#month-dependence-of-the-outflow-estimates)). The near-zero adjusted result reflects that transfer. It is not evidence that mapped reserve moves explain the gross association. The adjusted treatment counts any transfer into a mapped wallet as a reduction in non-reserve supply, whether or not shares were minted or burned ([month dependence](#month-dependence-of-the-outflow-estimates)). The adjusted equality difference is 42.19 [9.88, 74.51] bp/$B at day 10 (p=.0105) with simultaneous bounds [−7.39, 91.78]. The latest usable treatment date at impact is November 20 and at day 10 it is November 10. Outcome and control availability determine complete-case dates. A complete December 2026 sample awaits source releases.

### Coverage and control sensitivities

Each row reports the day-10 signed-slope difference in bp/$B [pointwise 95% interval]. The sensitivity paths report both pointwise and simultaneous intervals in the JSON.

| Specification | Full sample | 2026 |
| --- | ---: | ---: |
| Gross two classes | 13.75 [6.80, 20.70] | 58.59 [35.93, 81.24] |
| Omit stablecoin flow | 12.72 [5.51, 19.92] | 58.76 [36.13, 81.38] |
| Omit forward yields | 16.48 [6.75, 26.21] | 85.12 [39.77, 130.48] |
| Trim largest 1% of windows | 19.52 [10.32, 28.72] | 59.23 [37.14, 81.32] |
| Original class only | 10.58 [−15.36, 36.53] | 220.27 [52.77, 387.77] |
| Subtract mapped reserves and their pending redemption lots | 5.12 [−1.66, 11.89] | 42.19 [9.88, 74.51] |
| Also subtract mapped bridge escrow | 5.12 [−1.66, 11.89] | 42.19 [9.88, 74.51] |
| Legacy same-day wallet subtraction | 4.96 [−1.83, 11.74] | 17.84 [−20.28, 55.96] |
| Book all redemption-wallet inflows on transfer date | 5.04 [−1.75, 11.83] | 43.33 [10.37, 76.29] |

Day-10 signed slopes behind the adjusted and gross differences, in bp/$B with pointwise 95% intervals. The last column restates the outflow slope as the implied reaction to a $100M outflow in bp (outflow slope × −0.1).

| Sample and treatment | Positive slope | Negative slope | Implied bp per $100M outflow |
| --- | ---: | ---: | ---: |
| Full, gross | 7.18 [1.72, 12.64] | −6.57 [−9.72, −3.43] | +0.66 [0.34, 0.97] |
| Full, less mapped reserves | 5.79 [0.00, 11.58] | 0.67 [−2.00, 3.35] | −0.07 [−0.34, 0.20] |
| 2026, gross | −1.08 [−12.89, 10.72] | −59.67 [−80.68, −38.66] | +5.97 [3.87, 8.07] |
| 2026, less mapped reserves | −6.56 [−26.59, 13.47] | −48.76 [−79.03, −18.49] | +4.88 [1.85, 7.90] |
| 2026, less mapped reserves, August 2026 left out | −12.28 [−30.14, 5.59] | −63.45 [−188.14, 61.23] | +6.35 [−6.12, 18.81] |

At day 13, the corrected reserve-adjusted difference is 10.06 [0.56, 19.56] bp/$B in the full sample and 101.47 [59.28, 143.66] in 2026. The respective simultaneous intervals are [−3.76, 23.88] and [36.74, 166.21]. The 2026 adjusted outflow association excludes zero in both the day-10 and day-13 simultaneous bands. Booking all inflows to the redemption wallet on transfer date gives a similar 2026 day-10 outflow slope (−49.90 [−80.75, −19.06] bp/$B) and pooled slope (−20.66 [−42.20, 0.87]). Across the full 2026 grid, gross five-weekday flows range from −$384.5M to +$156.7M. The per-$1B slope is a scaling convention. The card uses $100M. Unmapped holdings, class and chain moves, yield-driven subscriptions and shared market shocks remain possible. Monthly dividend issuance can change token supply without an equivalent purchase or sale of bills.

The pre-estimation linear planning MDE was 2.5–5.5 bp/$B full-sample and 4.5–8.6 in 2026 under the sector volatility assumptions. Plugging the actual day-10 gross SD and n into that calculation raises the MDE to **6.57** and **22.84 bp/$B**, respectively. For the day-10 gross regression, the realized HAC MDE for the positive slope, negative slope and equality difference is **7.80 / 4.50 / 9.93** in the full sample and **16.87 / 30.03 / 32.38 bp/$B** in 2026. The measured differences and model intervals therefore speak to large conditional movements. The observed ledger has one fund-chain pair, so no fund GIV was fitted. [Pre-specified MDE](DECISIONS.md#approximate-extension-protocol-fixed-before-new-estimates) · [Complete estimates and sensitivities](../evidence/fund-results.json)

### Pooled directional slopes

This exploratory single-slope fit uses the same day-10 rows as the signed fit. Units are bp/$B. The four day-10 simultaneous intervals span zero. Only the 2026 gross pointwise interval excludes zero.

| Sample | Treatment | Slope [pointwise 95%] | Simultaneous 95% |
| --- | --- | ---: | ---: |
| Full | Gross | −1.31 [−5.38, 2.76] | [−7.42, 4.81] |
| Full | Less mapped reserves | 2.40 [−0.39, 5.19] | [−1.72, 6.52] |
| 2026 | Gross | −23.19 [−42.10, −4.28] | [−51.74, 5.35] |
| 2026 | Less mapped reserves | −20.17 [−41.28, 0.94] | [−53.03, 12.69] |

The full-sample directional result is horizon-specific. The exploratory pooled bands exclude zero on the positive side at days 27–33 for gross flow and at days 6–7 and 31–39 for adjusted flow. The 2026 gross band excludes zero on the negative side at days 27–29 and 33–36. The 2026 adjusted band spans zero at every horizon. These bands cover each path individually. [Pooled and split paths](../evidence/fund-results.json)

### Exploratory calendar, timing and influence checks

Entries are day-10 signed-slope differences in bp/$B with pointwise 95% intervals unless indicated. The January–November 2026 treatment-window exclusion removes 37 of 187 rows. The full-sample exclusion removes 115 of 572. These are scheduled statement dates, so the checks capture calendar sensitivity rather than monetary-policy surprises. [Fed FOMC calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) · [Diagnostic definitions](METHOD.md#exploratory-fund-diagnostics)

| Check | Full gross | Full adjusted | 2026 gross | 2026 adjusted |
| --- | ---: | ---: | ---: | ---: |
| No FOMC decision in treatment window | 14.58 [7.12, 22.05] | 5.19 [−1.98, 12.36] | 59.18 [35.23, 83.13] | 48.73 [12.54, 84.92] |
| Decision-day dummy at t | 13.73 [6.78, 20.68] | 5.10 [−1.67, 11.87] | 57.44 [35.20, 79.67] | 41.65 [8.85, 74.46] |
| Lead placebo, t+11 to t+16 | 5.25 [−1.44, 11.93] | 2.28 [−3.33, 7.89] | 13.28 [−10.96, 37.52] | 4.47 [−44.01, 52.94] |
| Lag placebo, t−15 to t−10 | 2.81 [−4.04, 9.65] | 7.08 [0.19, 13.97] | −19.45 [−40.77, 1.87] | 7.54 [−53.05, 68.13] |
| Leave one month out, signed difference range | [10.72, 19.22] | [−0.40, 24.20] | [46.03, 68.44] | [29.84, 112.71] |
| Smallest leave-out lower 95% bound, signed difference | 3.46 | −6.32 | 20.55 | −73.65 |
| Leave one month out, pooled slope range | [−3.47, 2.83] | [0.68, 5.76] | [−35.97, −14.11] | [−37.33, −6.59] |
| Largest leave-out upper 95% bound, pooled slope | 8.93 (2025-10) | 11.92 (2025-10) | 0.77 (2026-08) | 22.76 (2026-09) |
| Fixed-b 95% interval, signed difference | [6.58, 20.92] | [−1.87, 12.11] | [33.71, 83.46] | [6.71, 77.68] |
| Leave one month out, positive slope range | [4.34, 9.36] | [0.37, 8.64] | [−8.17, 5.64] | [−15.90, 60.05] |
| Leave one month out, negative slope range | [−9.86, −5.71] | [−15.56, 1.60] | [−68.37, −47.28] | [−63.45, −44.45] |
| Largest leave-out upper 95% bound, negative slope | −2.06 (2025-10) | 4.10 (2024-09) | −25.32 (2026-06) | 61.23 (2026-08) |
| Smallest leave-out lower 95% bound, negative slope | −17.67 (2025-10) | −30.07 (2025-10) | −95.24 (2026-08) | −188.14 (2026-08) |

The gross difference stays positive in all month deletions and rejects with fixed-b critical values of 2.02 (full sample) and 2.15 (2026), against t-statistics of 3.88 and 5.07. The corrected 2026 adjusted equality test rejects pointwise with the FOMC exclusion, the decision-day dummy and the fixed-b interval. The minimum lower bound over month deletions is negative. The full-sample adjusted lag placebo still excludes zero pointwise. These timing checks leave room for confounding.

In 2026, the gross pooled pointwise interval excludes zero when FOMC treatment windows are dropped (−22.07 [−43.49, −0.65]), with the decision-day dummy (−23.59 [−42.06, −5.13]) and under fixed-b ([−43.95, −2.43]). The corrected adjusted pooled intervals include zero in all three checks. Dropping September 2026 moves the adjusted pooled slope to −6.59 [−35.94, 22.76] bp/$B. [Round 3 review](QUALITY.md#round-3-november-27-2026-utc) · [All sensitivity coefficients](../evidence/fund-results.json)

### Month dependence of the outflow estimates

`python -m scripts.leave_out` prints this table from `evidence/fund-results.json` (key `month_dependence`) and the daily ledger. Values are day-10 bp per $100M of outflow with pointwise 95% intervals.

| Sample and treatment | All months | One month left out |
| --- | ---: | ---: |
| Full, gross | +0.66 [+0.34, +0.97] | +0.99 [+0.21, +1.77] (2025-10) |
| Full, less mapped reserves | −0.07 [−0.34, +0.20] | +1.56 [+0.10, +3.01] (2025-10) |
| Full, mint/burn-only adjustment (rule-based sensitivity) | +1.53 [+0.09, +2.98] | +1.50 [+0.05, +2.94] (2025-10) |
| 2026, gross | +5.97 [+3.87, +8.07] | +6.84 [+4.15, +9.52] (2026-08) |
| 2026, less mapped reserves | +4.88 [+1.85, +7.90] | +6.35 [−6.12, +18.81] (2026-08) |

On the 2025-10-12 to 2025-10-13 UTC closes, gross supply changes by +$0.0M while the Anchorage balance changes by +$1,799.1M. Of the 33 single-month deletions in the full sample, leaving out October 2025 is the only one that moves the reserve-adjusted outflow interval off zero (1 of 33); the other 32 keep it around zero. For gross flows all 33 intervals exclude zero. The count is the second block of `python -m scripts.leave_out` and is pinned by `tests/test_round6.py`. The ex-October figure is a sensitivity chosen for a stated reason, not a corrected estimate.

The mint/burn-only row removes only mints and burns attributed to mapped wallets (`mint_burn_mapped_only`, built from the same FIFO ledger), so a transfer from an unmapped holder into a mapped wallet is not booked as a flow. It handles the October 2025 transfer by rule rather than by calendar month. Its full-sample estimate of +1.53 bp per $100M [+0.09, +2.98] is close to the ex-October adjusted figure, but its lower bound is also barely above zero and 7 of its 33 single-month deletions put zero back inside the interval (26 of 33 stay off it). In 2026 it equals the mapped-reserve adjustment (+4.88 [+1.85, +7.90], +6.35 [−6.12, +18.81] without August) because no comparable transfer occurs then. Limits: a burn is attributed to the wallet that sent the shares to redemption, so shares an unmapped holder moved into a mapped wallet before redemption are netted as a mapped burn, and mapped wallets' own purchases from unmapped holders count as investor flow. It enters no card and no post.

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
| 2026 less mapped reserves | 2026-07-14 → 2026-07-21 | +139.4 | +3 | 0xf8b2…2e0c +135.2, 0xf19a…49e8 +4.0, 0x68a9…dff1 +0.1 |
| 2026 less mapped reserves | 2026-07-13 → 2026-07-20 | +139.4 | +6 | 0xf8b2…2e0c +135.2, 0xf19a…49e8 +4.0, 0x68a9…dff1 +0.1 |
| 2026 less mapped reserves | 2026-07-10 → 2026-07-17 | +134.4 | -1 | 0xf8b2…2e0c +135.2, 0x68a9…dff1 −4.9, 0xf19a…49e8 +4.0 |
| 2026 less mapped reserves | 2026-07-09 → 2026-07-16 | +130.4 | -1 | 0xf8b2…2e0c +135.2, 0x68a9…dff1 −4.9 |
| 2026 less mapped reserves | 2026-07-08 → 2026-07-15 | +130.3 | -1 | 0xf8b2…2e0c +135.2, 0x68a9…dff1 −4.9 |

### Largest day-10 outflow windows

The same ranking applied to net outflows only, which are the windows behind the negative slope. Open the JSON (`largest_outflow_windows`) for every address. `0xf8b2…2e0c` and `0x7137…a258` carry no published label, and their beneficial owners are unknown. [Window and address evidence](../evidence/fund-results.json)

| Sample and flow | Window (t−5, t] | Net flow, $M | Yield change, bp | Largest address contributions, $M |
| --- | --- | ---: | ---: | --- |
| 2026 less mapped reserves | 2026-08-18 → 2026-08-25 | −119.8 | +7 | 0xf8b2…2e0c −100.0, 0x7137…a258 −15.0, 0x2e18…c4a8 −5.0 |
| 2026 less mapped reserves | 2026-08-14 → 2026-08-21 | −119.7 | +4 | 0xf8b2…2e0c −99.9, 0x7137…a258 −15.0, 0x2e18…c4a8 −5.0 |
| 2026 less mapped reserves | 2026-08-19 → 2026-08-26 | −113.3 | +9 | 0xf8b2…2e0c −100.0, 0x7137…a258 −15.0 |
| 2026 less mapped reserves | 2026-08-20 → 2026-08-27 | −98.3 | +15 | 0xf8b2…2e0c −100.0 |
| 2026 less mapped reserves | 2026-10-19 → 2026-10-26 | −31.3 | +2 | 0x2e18…c4a8 −23.0, 0x7137…a258 −20.0, 0xf8b2…2e0c +15.0 |
| Full less mapped reserves | 2025-10-10 → 2025-10-17 | −1,799.0 | −13 | Anchorage −1,799.8 |

The four August 2026 windows overlap and are one episode. The 2026 gross outflow windows are different: September 2026 gross windows (up to −$384.5M) are dominated by Grove (`0x491e…a44e`), a mapped reserve wallet, and drop out of the adjusted series. That is why the gross estimate does not depend on August while the adjusted estimate does.

### Concentration and reserve accounting

Shares below are covariance contributions to five-weekday flow variance on the day-10 rows. The adjusted mapped component includes debits and credits from subtracting each mapped wallet’s direct and pending-lot balance changes. Transfers into those wallets can create a large adjusted flow even without a matching contemporaneous burn. The JSON also gives standalone variances, which omit cross-group covariance. [Definitions](METHOD.md#exploratory-fund-diagnostics) · [Group results and balance histories](../evidence/fund-results.json)

| Sample and flow | Flow SD, $M | Mapped reserve | Issuer routing | Top 10 unmapped | Rest |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full gross | 169.3 | 63.0% | 0.0% | 1.7% | 35.2% |
| Full less mapped reserves | 164.7 | 63.0% | 0.0% | 1.9% | 35.1% |
| 2026 gross | 85.2 | 85.8% | 0.0% | 11.1% | 3.1% |
| 2026 less mapped reserves | 29.3 | 0.0% | 0.0% | 94.8% | 5.2% |

At the cutoff, the top two unmapped addresses, `0x68a9…dff1` and `0xf8b2…2e0c`, hold $113.55M and $100.80M, or 89.5% of the $239.42M BUIDL-I supply. The ledger and archive `balanceOf` agree. Those addresses’ beneficial owners are unidentified. Securitize’s five Ethereum on/offramp addresses closed every day at zero in both ledgers. The RLUSD offramp processed 24 transfer logs and reached an intraday peak of $3M in BUIDL. The three USDC contracts show intraday activity in BUIDL-I, including a $22.99M peak at the larger onramp. The USDtb offramp shows no BUIDL transfers. RLUSD is included in the seven-asset stablecoin control. The redemption wallet finished at zero in both classes, with daily closing peaks of $25.41M in BUIDL and $200M in BUIDL-I. FIFO assigns its burns to upstream addresses. Intra-day custody and beneficial ownership can differ from this token-lot attribution. [Issuer routing and RPC checks](../evidence/fund-followup-checks.json)

**What this means for tokenization teams.** Subtracting mapped reserve exposure reduces the 2026 day-10 five-weekday flow SD from $85.2M to $29.3M, an 88% drop in variance. The remaining five largest adjusted windows are overlapping July inflows dominated by one unmapped address. The full-sample adjusted decomposition still assigns a 63.0% covariance contribution to mapped addresses, including the October 2025 transfer into Anchorage. Subtracting the holdings can classify a direct transfer from an unmapped address into a mapped wallet as a reduction in non-reserve exposure even when no shares burn.

Mapped wallets held $195.41M of $496.10M (39.4%) on the ECB benchmark date and $1,000.38M of $1,268.68M (78.9%) on the NBER date. Adding these reserve positions to BUIDL supply counts the same shares twice. A reserve-funded subscription can also enter both the fund and stablecoin flow series. The ledger measures overlap for the observed contracts and mapped wallets. [NBER WP 35412](https://www.nber.org/papers/w35412) · [Daily series and reuse](SOURCES.md#daily-buidl-ledger)

| UTC close | Gross $M | Anchorage | Spark | Grove | Frax | Grove Basin | Mapped $M | Share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025-12-31 | 496.10 | 0.98 | 0.00 | 178.97 | 15.46 | 0.00 | 195.41 | 39.4% |
| 2026-05-04 | 1,268.68 | 0.00 | 0.00 | 984.76 | 15.63 | 0.00 | 1,000.38 | 78.9% |
| 2026-11-24 | 406.38 | 0.00 | 0.00 | 0.00 | 15.91 | 0.00 | 15.91 | 3.9% |

Balances are in nominal $M. No mapped redemption lots were pending at these three closes.

### November 27, 2026 settlement correction

The September 16 Grove transfer left $200M of BUIDL-I in the issuer redemption wallet overnight. Grove sent another $50M the next day, and the issuer burned the resulting $250M balance. A separate $50M Grove transfer and burn had already settled on September 16. Public receipt and archive balance reads agree with the transfer ledger. The legacy same-day wallet subtraction created a spurious +$200M in the adjusted window ending September 16 and −$200M in the window ending September 23. The corrected series excludes the Grove inventory until the burn and removes both entries. The gross paths are unchanged. The legacy day-10 adjusted difference was 17.84 [−20.28, 55.96] bp/$B, and its pooled slope was −17.47 [−29.87, −5.07] bp/$B. The corrected intervals support a day-10 outflow association and a difference between the two signed slopes pointwise; the adjusted pooled interval now spans zero. [Method](METHOD.md#redemption-custody-and-settlement) · [Verified onchain logs](SOURCES.md#september-2026-redemption) · [Independent review](QUALITY.md#round-3-november-27-2026-utc)

Of 291 incoming lots, the two redemption-wallet ledgers attribute 231 burns covering $5.169B, of which $3.431B originated at mapped addresses. There were 28 burns spanning multiple senders, including 3 spanning mapped and unmapped senders. Both classes ended at zero and had zero nonburn debits. The $425.0M of mapped lots burned after their transfer date took at most four calendar days, and mapped inventory was positive at 11 closes. The peak mapped closing inventory was $200M. Allocating each debit to mapped shares first or last bounds how much mapped supply could remain under other lot orderings. Across all 999 closes the two bounds coincide, so the aggregate mapped daily series is invariant to this ordering assumption in the observed sample. Intraday address-level attribution can still depend on ordering. No mapped wallet sent shares directly to a burn address or to the five listed on/offramps. Three outbound transfers outside the mapped wallets and main redemption route, totaling $24.20M, went through other addresses and burned on the same UTC day. Reassigning those burns to their mapped origins leaves all daily stocks and regressions intact and moves the mapped covariance share by at most 0.011 percentage points across the four day-10 cells. [Other redemption paths](SOURCES.md#other-observed-redemption-paths)

The timing sensitivity treats non-mapped shares as redeemed on transfer into the issuer wallet. Neither proxy observes the offchain cash settlement or when a bill would be sold. [Audit counts and checksums](../evidence/fund-results.json)

### NAV comparison feasibility

USTB and USYC are omitted from the comparison regressions after six archive checkpoints. USTB had 2.30M Ethereum units on March 1, 2024, but both checked oracles returned empty data. Its Chainlink feed returned a later price and the continuous oracle returned $11.291542 at the cutoff. USYC's current oracle returned no data on March 1. Its legacy oracle returned $1.03352153 then and $1.14472659 at the cutoff. Where both returned prices, the tested values agree within $0.00000001 after applying their 8- and 18-decimal scales. The legacy oracle is a viable Ethereum NAV source at the checkpoints. The public checks leave non-Ethereum and book-entry unit balances, bridge transfers and daily reconciliation unverified. An Ethereum-only price-weighted supply series would still confound chain reallocations with subscriptions and redemptions. [Decision](DECISIONS.md#round-2-follow-up-diagnostics) · [Archive receipt](../evidence/fund-followup-checks.json)

## Prior art and contribution

Lin, Prasad, Rabetti and Zhang combine 17 protocols, estimate sector flow volatility and leave the yield effect open. Their May 4, 2026 universe includes stablecoins, mixed products and reserve positions, so it is a scale benchmark for our two-contract ledger. Aggarwal, Song and Zhao study returns, costs and fragmentation across 79 products using RWA.xyz. The ECB and BIS document concentration and the distinction between shares issued onchain and underlying portfolios held offchain. Burgess and Ume find weak evidence of routine stablecoin–yield associations in their indexed abstract. [NBER WP 35412](https://www.nber.org/papers/w35412) · [Georgetown report](https://finpolicy.georgetown.edu/wp-content/uploads/2026/09/Psaros-Center-Tokenization-Sept-2026.pdf) · [ECB bulletin](https://www.ecb.europa.eu/press/financial-stability-publications/macroprudential-bulletin/html/ecb.mpbu202604_04.en.html) · [BIS Bulletin 115](https://www.bis.org/publications/bulletin-115-rise-tokenised-money-market-funds) · [Burgess and Ume abstract](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7362466)

The May 2025 BIS draft tested asymmetry with a crypto-price IV and reported roughly +6–8 bp for outflows against about −3 bp for inflows, with borderline outflow precision. The June 2026 GIV paper omits the formal test. Here the signed public GIV helps diagnose the weak outflow side. The observed Ethereum ledger supplies a directly checked but narrow fund-flow measure and an interval for the corresponding conditional yield association. [May 2025 draft, Eq. (7)](https://files-scs.pstatic.net/2026/01/22/CV5BWSDKR5/work1270.pdf) · [June revision](https://www.bis.org/publications/working-paper-1270-stablecoins-and-safe-asset-prices.pdf)

## Reproduction

Use the [README commands](../README.md#run-it) with Python 3.13.15 and the pinned dependencies. The November 27 repair rerun started with empty input directories. The stablecoin refetch matched 18 files by bytes and 39 by canonical observations. The Ethereum refetch recovered all 19,408 transfers and matched normalized SHA-256 `95c9048a0f60d99fd05b3c29c0f9e057b043ad2380d0a3eb0cfe10478bf1da40`. The normalized macro panel matched `a6606e5a53e4340d728dd54b0bc77c68f858d2442d23efbde01c352d65c6d187`. Provider revisions or access changes may affect future refetches. [Source receipts and terms](SOURCES.md#archive-and-redistribution)

All 60 tests passed (50 before the round-6 repair), including delayed mapped redemption, mixed-sender partial settlement, a fund-analysis run that recovers known signed slopes with a delayed $200M mapped burn, and unit cases for the equality-difference contrast, interval symmetry, the six-weekday FOMC window, the placebo alignments, partial-lot FIFO order, the redemption lag audit, the p-value formula, the sample flow SD and HAC lag label, the counterparty window start, the reported audit counts, the transfer-date series, the fixed-b width and the October 2025 leave-out summary, the 1-of-33 deletion count, the mint/burn-only series, the NBER coverage share, the ambiguous-day audit, the trim rule and the slope-range month labels. A golden test rebuilds `evidence/fund-results.json` and the daily CSV offline from the pinned `data/funds` archive (floats within 1e-9 relative, because BLAS thread order moves the last digits; skipped with a stated reason when `data/` is absent, as in a clean clone). `python scripts/mutation_probe.py` reruns the single-line mutants. Run `python -m scripts.check_estimates` after the refetch. Its full-design least-squares and direct-lag Bartlett HAC cross-check matched 1,684 fund fits to 8.70 × 10⁻¹⁰ bp/$B in coefficients and 4.91 × 10⁻⁸ bp/$B in standard errors. The 41 stablecoin signed reduced-form fits matched to 3.09 × 10⁻¹¹ in coefficients and 9.83 × 10⁻¹² in standard errors. The stablecoin diagnostic, daily ledger and both charts matched byte for byte. The gross fund paths and non-reserve sensitivities match the assessed revision within 2 × 10⁻¹¹ across numeric fields. The legacy same-day sensitivity reproduces the former adjusted paths within the same tolerance. [Regression and inference tests](../tests)

Run these comparisons after the README commands. The stablecoin extension metadata fields identify its fetch mode. The fund comparison also ignores response-byte hashes, which may change without affecting observations. The normalized macro panel hash and all estimates remain in the comparisons.

```bash
cmp evidence/stablecoin-results.json data/stablecoin/rerun.json
diff -u \
  <(jq -S 'del(.mode, .source_comparison, .auction_source)' evidence/stablecoin-extension.json) \
  <(jq -S 'del(.mode, .source_comparison, .auction_source)' data/stablecoin/extension-rerun.json)
diff -u \
  <(jq -S 'del(.macro_input_sha256)' evidence/fund-results.json) \
  <(jq -S 'del(.macro_input_sha256)' data/funds/rerun.json)
cmp evidence/buidl-ethereum-daily.csv data/funds/buidl-ethereum-daily.csv
cmp evidence/fund-yield-response.png data/funds/fund-yield-response.png
cmp evidence/stablecoin-yield-response.png data/stablecoin/stablecoin-yield-response.png
sha256sum evidence/buidl-ethereum-daily.csv evidence/{fund,stablecoin}-yield-response.png
git diff --exit-code -- QUALITY.json docs/QUALITY.md
git diff --check
```

With the original stablecoin archive locally available, `python -m scripts.snapshot verify` checks all 57 responses by SHA-256 and `python -m scripts.replicate` regenerates the archived diagnostic. The raw archive stays private.

The routing and NAV checkpoint receipt can also be refreshed with keyless requests. The November 27 refresh agreed with the archived routing addresses and all pinned RPC values, including ten BUIDL supply and 44 end-balance checks. The command writes a new local receipt and records the access date and issuer feed hash.

```bash
curl -fsSL 'https://public-feed.securitize.io/asset-info?symbol=BUIDL' -o data/funds/issuer-feed.json
python -m scripts.fund_probe --issuer-copy data/funds/issuer-feed.json --output data/funds/followup-checks.json
```

The settlement correction can be checked against the public RPC using the normalized transfer archive from `scripts.fund_snapshot chain`. This verifies five transaction logs and three archive balances.

```bash
python - <<'PY'
from datetime import datetime, timezone
import json
from scripts.fund_snapshot import RAW, REDEMPTION, TOKENS, integer_call, rpc

transfer = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
events = json.loads((RAW / "transfers.json").read_text())["buidl_i"]
rows = [row for row in events if row["day"] in ("2026-09-16", "2026-09-17")
        and REDEMPTION in (row["from"], row["to"])]
assert len(rows) == 5
for row in rows:
    receipt = rpc("eth_getTransactionReceipt", [row["tx"]])
    assert receipt["status"] == "0x1"
    log, = [log for log in receipt["logs"] if int(log["logIndex"], 16) == row["index"]]
    assert log["address"].lower() == TOKENS["buidl_i"].lower()
    assert int(log["blockNumber"], 16) == row["block"]
    assert log["topics"] == [transfer, "0x" + row["from"][2:].zfill(64),
                             "0x" + row["to"][2:].zfill(64)]
    assert int(log["data"], 16) == row["value"]
    block = rpc("eth_getBlockByNumber", [hex(row["block"]), False])
    assert log["blockHash"] == block["hash"]
    assert datetime.fromtimestamp(int(block["timestamp"], 16), timezone.utc).date().isoformat() == row["day"]
for block, amount in ((25_990_740, 0), (25_992_409, 200_000_000), (25_999_169, 0)):
    selector = "0x70a08231" + REDEMPTION[2:].zfill(64)
    assert integer_call(TOKENS["buidl_i"], selector, block) == amount * 10**6
print("Verified five settlement logs and three redemption-wallet balances")
PY
```
