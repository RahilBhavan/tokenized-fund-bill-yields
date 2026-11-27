# Quality review

## Round 2: November 27, 2026 UTC

This independent model-assisted review covers HEAD `e4aefd105c5403cb3c0c3aa636752ad9f603e109`, the stablecoin benchmark and sign tests, the Ethereum BUIDL fund panel, the documents, the post kit and chart, and the code. It follows the [project rubric](../QUALITY.json) (v1). The overall score is the lowest dimension score. Work that waits on the project owner or on a date does not lower a score. [Scores and gaps](../QUALITY.json)

| Answer | Evidence | Reproducibility | Usefulness | Completeness | Documentation | Post kit | Code | **Overall (min)** |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 7 | 8 | 6 | 8 | 8 | 8 | 7 | **6** |

Round 1 scored 5 overall at `a54e612`. The extension that round 1 asked for now exists: signed stablecoin tests with weak-IV inference, a reconciled two-class Ethereum ledger, reserve and control sensitivities, sup-t bands, a power calculation fixed before estimation, named prior art, a public refetch path and a chart. The cap now comes from how the fund finding is framed and interpreted, not from missing work.

### Independent rerun

The reviewer cloned HEAD into an isolated directory with no provider archive. The setup was a Python 3.13.15 venv, `pip install --only-binary=:all: -r requirements.txt`, then every README command in order. GitHub `origin/HEAD` equals the reviewed SHA.

| Check | Result |
|---|---|
| `python -m unittest discover -s tests -v` | **16 tests, OK** (1.1 s) |
| `scripts.snapshot refetch` | Exit 0 in 25 s. Fiscal Data auctions and the three DTS requests failed again, and the fallbacks ran and were recorded: 14 `EXACT_BYTES`, 39 `SAME_OBSERVATIONS`, 1 `SAME_OBSERVATIONS_VIA_TREASURYDIRECT`, 3 `PINNED_FEDERAL_EXTRACT` |
| `scripts.replicate --live …` then `cmp` against `evidence/stablecoin-results.json` | **Byte-identical** |
| `scripts.extend stablecoin --live …` then the documented `jq` diff | **Match.** Only `mode` and `auction_source` differ, as documented |
| `scripts.fund_snapshot chain` / `macro`, then `scripts.extend fund`, then the documented `jq` diff | 19,408 transfers; history fingerprint `95c9048a…` matches the receipt (4 min 19 s). **Estimates match** under the documented `jq` diff. Without that exclusion the files differ only in `macro_input_sha256`: 39 CoinMarketCap response hashes changed, while the normalized macro panel hash `a6606e5a…` matches. HANDOFF's "byte-identical" claim overstates this |
| `scripts.figure` (separate venv: matplotlib 3.11.2, fonttools 4.69.1, Proofline fonts) | Same data, ordering checks pass, same layout. **Not byte-identical**: `e78ba801…` against the published `6642efb8…`. The figure dependencies and fonts are undocumented |

### Number and source checks

- Every fund number in the README, RESULTS and drafts was checked against `evidence/fund-results.json`, and every stablecoin number against `evidence/stablecoin-extension.json`. No mismatches were found. Examples: 13.75 [3.28, 24.22] simultaneous; 58.59 [24.84, 92.34]; 4.96 [−4.92, 14.83]; 17.84 [−41.20, 76.88]; +5.97 bp per $100M = 59.67 × 0.1; F = 2.64; AR p = .513; Wald p = .052 and .032; MDE 6.57, 22.84 and 7.80 / 4.50 / 9.93.
- The issuer's public Securitize feed, fetched keylessly on November 27, lists both Ethereum contracts (`0x7712…2AEc`, `0x6a9D…9041`) and the bridge address used in the receipt.
- The Fed's public FOMC calendar confirms the September 15–16, 2026 and October 28–29, 2025 meetings used in the probes below.

### Red-team probes (reviewer code, pinned panel, project functions)

These probes use `fit_slopes` on the same `equation4` rows as the primary fund fit. They are review diagnostics, not project results.

| Probe, day 10 | Full sample | 2026 |
|---|---:|---:|
| Pooled **linear** slope, gross (bp/$B) | **−1.31 [−5.38, 2.76]** | **−23.19 [−42.10, −4.28]** |
| Pooled linear slope, mapped-reserve adjusted | 2.28 [−0.48, 5.04] | **−17.47 [−29.87, −5.07]** |
| Signed slopes, gross (from the evidence JSON) | +7.18 / −6.57 | −1.08 / −59.67 |
| Leave-one-month-out range, gross difference | 10.72–19.22 (min lower bound 3.46) | 46.03–68.44 (min lower bound 20.55) |
| Fixed-b Bartlett critical value against gross difference t | ≈2.02 against 3.88 | ≈2.15 against 5.07 |
| Placebo, flow at t+11..t+16, difference | 5.24 [−1.33, 11.81] | 13.28 [−10.96, 37.52] |
| Placebo, flow at t−15..t−10, difference | 2.81 [−4.04, 9.65] | −19.45 [−40.77, 1.87] |
| Drop FOMC in treatment window t−5..t, gross difference | 14.58 [7.12, 22.05] | 59.18 [35.23, 83.13] |
| Same exclusion, mapped-reserve difference | 5.27 [−1.90, 12.43] | **50.81 [14.92, 86.69]** |
| Parameters / n (h=10) | 27 / 572 | 27 / 187 |

What the probes show:

1. **The gross rejection is robust.** It survives leave-one-month-out, fixed-b critical values and FOMC treatment-window exclusion, and the placebos do not reject at 5%. The project deserves credit for this, and it should report these checks.
2. **The full-sample "asymmetry" is a V-shape, not larger outflow effects.** A $1B inflow is followed by about +7.2 bp and a $1B outflow by about +6.6 bp, both upward. The pooled directional slope is null. The inflow slope has the wrong sign for price pressure, which points to reverse causality or common shocks. Neither the README nor RESULTS says this, and "asymmetric association" will be read as the BIS outflow story.
3. **The 2026 contrast between gross and adjusted results is fragile.** The adjusted day-10 difference is insignificant in the primary fit, but it excludes zero at day 13 (simultaneous) and after FOMC treatment-window exclusion. The adjusted linear slope stays negative and excludes zero pointwise. "Weakens after reserve adjustment" holds for the full-sample day-10 test. It is not a stable 2026 conclusion.
4. **The identifying variation comes from a few episodes.** The largest 2026 burns are windows ending September 17–23, 2026 (−$289M to −$384M) across the September 15–16 FOMC. The largest full-sample burns are windows ending October 21–29, 2025 (up to −$1.5B) just before the October 28–29 FOMC.
5. **Large holders are unattributed.** Two unmapped BUIDL-I holders (`0x68A9…5Dff1`, a Gnosis Safe with about $113.6M, and `0xf8b2…2e0c` with about $100.8M) hold about 89% of current BUIDL-I supply. The issuer feed's USDtb and RLUSD offramp contracts are not in the receipt, although their current balances are zero.
6. **Stablecoin reduced-form direction.** At day 10 the positive-GIV slope is −2.13 [−3.80, −0.46] and the negative-GIV slope is +0.82 [−1.01, 2.66]. The response is inflow-side, with no detectable outflow response, opposite to the May 2025 draft's pattern. RESULTS gives only the difference.

### Dimension reasoning

- **Answer (6).** The lede is quick and free of jargon, with no causal overclaim in the limits. But the headline word "asymmetric" misdescribes the full-sample pattern: same-sign responses to opposite flows, with a null directional slope. The 2026 directional association that survives reserve subtraction is missing from the lede. The hero chart shows the stablecoin benchmark, not the headline finding. The strongest supportable one-line answer differs from the one printed.
- **Evidence (7).** Every checked number traces to JSON or a primary source. The five layers are kept apart, and the limits sit next to the claims. Points are lost for the missing sign interpretation, the unreported placebo and influence checks (which favour the project), the fragile 2026 adjusted null described as a clean result, the unattributed concentrated holders, and the undirected stablecoin reduced-form result.
- **Reproducibility (8).** A clean clone with no archive reproduced every estimate using the documented commands. The stablecoin diagnostic is byte-identical. The extension and fund estimates match under the documented comparisons. The Ethereum history fingerprint and macro panel hash match their pins. Provider outages (Fiscal Data) were handled by fallbacks and reported in receipts. Points are lost because the published chart cannot be rebuilt from the documented environment: undeclared matplotlib and fontTools, unnamed fonts and no figure command.
- **Usefulness (6).** Named prior art is engaged correctly. The reserve-adjusted onchain fund-flow association with path-wide inference, and the weak-IV diagnosis of the outflow side that the June paper dropped, go beyond NBER w35412, Georgetown and the ECB and BIS work. Coverage is narrow (8% of the NBER universe), and that limit is largely forced by keyless data access. The decision-relevant reading is missing: no directional price pressure in the full sample, and 2026 variation dominated by stablecoin-reserve allocators, which matters for double counting in sector flow series.
- **Completeness (8).** The brief is delivered: closed baseline gate, approximate stablecoin and fund designs, 2026 subsample, formal asymmetry tests, uncertainty, weak identification and nulls. The narrowing to Ethereum BUIDL is documented. The USTB and USYC comparisons promised in DECISIONS were neither run nor formally dropped. The full calendar-2026 rerun waits on time and is exempt.
- **Documentation (8).** The seven core documents agree with each other and with the code, and they read without the chat. Malformed math markup in METHOD, stale "working tree" and "pending review" lines in HANDOFF and STATE, and an undocumented figure build cost points.
- **Post kit (8).** There are four single-claim drafts of 183–213 characters. Every number matches RESULTS, every anchor resolves, and the language is associational. The chart has 18 words, a zero line, ordered bands checked in code and honest framing ("The yield dip is uncertain"). No card shows the fund finding, and draft 2 reports an interval for only one of its two estimates. Design approval stays with the project owner and is exempt.
- **Code (7).** Tests check behaviour: hand-computed HAC with weekday gaps, a known-asymmetry DGP recovered by the split and AR inference, ledger mint, burn and reserve accounting, replicate failure paths, and an end-to-end synthetic archive. Points are lost for the untested fund-pipeline failure paths, no synthetic `fund_analysis` end-to-end test, untested sup-t and AR-profile maths, duplicated ledger logic and an untested figure script with undeclared dependencies.

### Path to 9+

Lead with the directional and V-shape reading and a fund exhibit. Report the linear slopes, placebos, leave-one-out, fixed-b and FOMC sensitivities. Decompose flows by holder group. Fix the figure environment. Close the USTB and USYC item. Add the fund-pipeline and inference tests. Each gap in [QUALITY.json](../QUALITY.json) has an owner and a concrete fix.

### Not checked

Fresh `discover` archive reads at the five anchor blocks: the rerun used the pinned receipt blocks and its transfer-history fingerprint. Historical balances of the unmapped holders and offramp contracts. Full texts of SSRN items. Alternative HAC kernels beyond the fixed-b approximation.

---

## Round 1 record (preserved, reviewed `a54e612`)

This independent model-assisted assessment reviewed the archived stablecoin diagnostic on November 27, 2026 UTC. It also evaluated the proposed approximate extension. The scores reflect the state at that review. [Scores and follow-up](../QUALITY.json)

| Answer | Evidence | Reproducibility | Usefulness | Completeness | Documentation | Post kit | Code | **Overall (min)** |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 7 | 6 | 5 | 5 | 7 | 6 | 7 | **5** |

The review assessed completeness and usefulness against the reopened approximate-extension scope. The published-baseline gate remains closed.

### Independent rerun

The reviewer used an isolated checkout and the pinned Python environment.

| Check | Result |
|---|---|
| `python -m unittest discover -s tests -v` (clean clone, no archive) | 7 tests, OK |
| `scripts/snapshot.py verify` (clean clone, no archive) | `FileNotFoundError` traceback (documented limit, poor failure message) |
| Copied `data/stablecoin/raw/` (79 files, 63 MB) → `verify` | `Verified 57 files` |
| `python -m scripts.replicate --output …/results.json` | 5.6 s; `diff -u` against `evidence/stablecoin-results.json` is **byte-identical** |
| `git diff --check` | clean |
| `sha256sum bis-june.pdf` | `f98543e2…506a`, matching the pinned target |

### Number check against primary sources

The reviewer checked the archived June 2026 BIS PDF with `pdftotext` against the reproduced JSON.

| Claim in docs | Paper (June 2026) | Public JSON | Verdict |
|---|---|---|---|
| −0.71 bp on impact per $3.5B (2 SD) | p. 1 abstract; Section 3.4 | target | ✔ |
| ≈ −4 bp at day 10, trough ≈ −5 bp at day 13 | Section 3.4 text | −3.49 / −4.00 | ✔ quoted correctly |
| 5-day flow n / mean / SD | 1362 / 0.88 / 1.74 (Table 1) | 1362 / 0.881 / 1.738 | ✔ (min and max also match: −4.18 / 11.5) |
| DGS3MO n / mean / SD | 1310 / 3.37 / 2.10 | 1310 / 3.373 / 2.096 | ✔ |
| Table 2: baseline 1.14 / 54.4 / 0.123; DeFiLlama-only 1.04 / 42.0 / 0.097 | Table 2 | public 1.00 / 46.7 / 0.094 | ✔ |
| Auction max $96.1B | Table 5 | 96.14 | ✔. The mean of 14.49 against 14.4 is not reported. |
| Winsorization ±8 × 1.4826 × MAD, $1M activity rule, N ≥ 5 | footnote 18 | implemented | ✔ (the paper does not say whether the MAD is pooled) |
| Impact identity: Xt contains the 5-day change in the 3-month yield | Section 3.3, Xt (i) | max error 2.2e−16 bp on 1,154 rows | ✔ confirmed against the printed text |
| Modified impact −0.53 [−1.24, 0.18]; h10 [−7.05, 0.07]; h13 [−8.42, 0.42] | — | recomputed from unrounded values | ✔ |
| May 2025 version: crypto-shock IV, 2–2.5 bp in 10 days | May PDF | — | ✔ |

The probe receipts match the documented access failures: CoinMarketCap Pro 401 (error 1002), Token Terminal 403, SSRN 403 ×2, Yahoo 429 ×2, and Coin Metrics `ReferenceRateUSD` returning `{"data":[]}`.

### Findings at review

1. **Selective interval framing (evidence).** "All three reported pointwise 95% intervals include zero" is true, but in the same JSON the pointwise intervals exclude zero at h = 6–9, 11–12, 20 and 22. For example, h = 20 gives −5.22 bp with SE 2.62. The project reports only the three horizons that look null. The horizons were pre-specified. The README now shows the full stored path and Results names the horizons that exclude zero pointwise. A simultaneous band remains pending.
2. **The strongest validation is missing (evidence and answer).** The project's pooled-MAD winsorization reproduces the paper's daily-GIV moments almost exactly: **0.037 / 0.203 / −0.70 / 1.06 against 0.04 / 0.20 / −0.71 / 1.07** (Table 5). A per-pair MAD destroys the instrument (first-stage F = 0.1), and no winsorization gives F = 16.7 with the wrong sign. The 5-day GIV also matches (0.19 / 0.53 / −2.05 / 2.50 against 0.21 / 0.53 / −1.90 / 2.48). The IRF shape tracks the paper: −3.5 against about −4 at day 10, −4.0 against a trough of about −5 at day 13, roughly −4 to −5.5 over days 10–25, and reverting after about day 28. The public reconstruction is much closer to the paper than the README suggests. The original instrument and actual impact implementation remain unavailable.
3. **Post-treatment control at every horizon (evidence).** The inherited Xt includes y(t) − y(t−5) for h > 0 too, so every response is conditioned on the contemporaneous yield move. Only h = 0 is discussed.
4. **Clipping intensity.** 21.7% of active pair-days are clipped, and 27.7% of pair-day growth rates are exactly zero (stale provider values), which drives the pooled median to 0. The match in finding 2 suggests the paper did the same, but the docs should say so.

### Extension: feasibility, identification, prior art and the strongest supportable test

### Named prior art (verified unless marked)

- **Lin, Prasad, Rabetti and Zhang, *Digital Safe Havens: The Economics of Tokenized Treasuries*, NBER WP 35412 (July 2026).** [PDF](https://www.nber.org/system/files/working_papers/w35412/w35412.pdf). This is the closest work. It builds daily sector flows from DeFiLlama TVL for 17 protocols: $15.6B on 2026-05-04, 795 daily observations from 2024-03-01, daily SD $93.2M, maximum inflow $689M and maximum outflow −$562M. It leaves the effect on bill markets open and uses arithmetic to assess the direct channel.
- **Aggarwal, Song and Zhao, *What Does Tokenization Actually Intermediate?*, Georgetown Psaros Center (Sept 16, 2026).** [PDF](https://finpolicy.georgetown.edu/wp-content/uploads/2026/09/Psaros-Center-Tokenization-Sept-2026.pdf). An RWA.xyz API panel of 79 products (September 2021 – May 2026) on returns, fees and fragmentation. It does not test effects on yields.
- **ECB Macroprudential Bulletin 33, "Tokenised money market funds" (April 2026).** [Page](https://www.ecb.europa.eu/press/financial-stability-publications/macroprudential-bulletin/html/ecb.mpbu202604_04.en.html). About €7B in total, roughly doubled in a year, with the top ten funds holding over 90%. That concentration is what a GIV exploits, but only a few units are available.
- **BIS Bulletin 115 (Nov 2025)** on tokenised MMFs ([PDF](https://www.bis.org/publ/bisbull115.pdf)), checked only through a search snippet.
- **Burgess and Ume, SSRN 7362466**: routine stablecoin flows show no reliable association with T-bill yields. Search snippet only, because SSRN returns 403 in the reviewed request.
- **Ahmed and Aldasoro, May 2025 draft, Eq. (7)**: the formal asymmetry test. Outflows +6–8 bp against inflows about −3 bp at day 10, "marginal (in)significance". The **June 2026 GIV revision drops the formal test** and keeps only the "lower bound for outflow effects" argument (Section 4).

### Feasibility

- **Data.** DeFiLlama's protocol TVL for `blackrock-buidl` now returns an empty series (`dummy.js` adapter). `circle-usyc` and `ondo-yield-assets` behave the same, so the NBER route may not be reproducible keylessly today. The DeFiLlama stablecoin catalog has USDtb but no BUIDL, USTB, USYC, OUSG or BENJI. Keyless PublicNode Ethereum rejects archive `eth_call` and historical `eth_getLogs` ("Archive requests require a personal token"). `eth.drpc.org` served a keyless archive `eth_call`: BUIDL Ethereum `totalSupply` was about $0.52B at block 20,800,000 against $0.167B at the latest block. Ethereum history is therefore feasible, subject to Rahil confirming that the provider is allowed. BUIDL's migration across chains means a fund total requires per-chain history (Solana, Aptos, Avalanche, BNB, Stellar and others). That is the main build cost and the main coverage risk. Confirm each contract address against issuer documentation.
- **Power (reviewer arithmetic, approximate).** The fund-flow SD is estimated from NBER Table 2: $93.2M a day, so a 5-day SD of about $0.21–0.40B, against $1.74B for stablecoins. Assume a sample of 540–720 weekdays and the stablecoin residual variance and first-stage R². On those assumptions, a fund **IV** minimum detectable effect (80% power, two-sided 5%) is **about 8–19×** the public stablecoin per-dollar estimate at h = 5–13 (for example, about 10–17 bp per $1B at day 10 against about −1.0 bp). Even an **OLS** LP needs **about 2.4–5.7×**. These assumptions imply low power at the stablecoin per-dollar scale. Confirm the calculation against the actual fund panel.
- **Identification threats.** (i) Reverse causality: tokenized-fund yields equal bill yields minus fees, and flows chase DeFi spreads (sUSDe, Aave; NBER w35412). (ii) Double counting: USDtb, Sky/Spark and Frax hold BUIDL and USTB, so stablecoin inflows reappear as fund mints. (iii) Fund portfolios hold repo as well as bills (the October draft finds stablecoins put a third to a half of marginal inflows into bills). (iv) Bridge moves look like flows unless chains are summed. (v) Fund-chain pairs inflate the GIV's N mechanically.
- **Stablecoin asymmetry on existing data.** 466 of 1,362 five-day windows (34%) are outflows. Sign-split first stages: inflow on z⁺ gives F = 90.7, but outflow on z⁻ gives **F ≈ 3.6**. An IV asymmetry test is therefore weakly identified on the outflow side. It needs Anderson–Rubin sets or a reduced form, and an honest report that it is "not separately identified".

### Recommended strongest supportable test

Both stages must be labelled **approximate public design**. Neither can open the published-baseline gate.

1. **Stage A (stablecoins, archived data, about a day of work).** Record the specification in DECISIONS first. Then run a reduced-form sign-split LP (yield on giv5⁺ and giv5⁻), and IV with flow⁺ and flow⁻ instrumented by giv5⁺ and giv5⁻, with Anderson–Rubin confidence sets and per-component F. Add the May-style interaction as a labelled comparator. Report h = 0..40 with pointwise and sup-t bands, a Wald test of equality at the pre-specified horizons, and the controls-only OLS LP, which the paper also reports (under 1 bp at day 10, trough about 1.5 bp at day 20). This delivers the brief's formal asymmetry test with nulls. It fills a gap the June revision left, and the data are already pinned.
2. **Stage B (tokenized funds).** Build a pinned daily fund-unit panel: sum chains within each fund, use NAV-weighted flows, and subtract units held by stablecoin reserves. Record the MDE first. The primary test is an OLS LP with the public controls plus the 5-day stablecoin flow, with sign-split flows. Report it as a conditional association whose confidence interval bounds the per-dollar effect. The GIV is secondary, run only if at least 5 active pairs exist on at least 90% of days and F ≥ 10. Include a 2026 subsample, with the full year to be rerun after early January 2027. Interpret the interval as a bound on the estimated conditional association under the selected specification.

### Dimension reasoning

- **Answer (6).** The gate outcome is stated honestly and without overclaim. But the README opens with process jargon, the title question gets no one-line answer, and the strongest supportable statement is missing. That statement: the public data reproduce the paper's instrument and its roughly −4 bp ten-day response, while the printed impact controls algebraically determine the outcome and the actual author coding is unknown.
- **Evidence (7).** Every number traces to the JSON or the paper, the layers are separated, and limits sit next to the claims they qualify. Points are lost for the selective interval framing, for leaving out the daily-GIV and IRF-shape validation, for the unreported auction and TGA mismatches, and for not flagging the post-treatment control at h > 0.
- **Reproducibility (6).** The rerun is byte-identical with 57 verified checksums, a pinned paper and pinned packages. But a clean clone cannot reproduce the results, missing data produce a raw traceback, and a live refetch can never pass the byte-checksum check without a content-level comparison.
- **Usefulness (5).** No external prior art is named. The leading paper (NBER w35412) explicitly leaves this question open, so a power-bounded fund result plus a GIV asymmetry test would be the most useful answerable version. The current output is a replication note that would mostly interest a referee.
- **Completeness (5).** Under the reopened scope, the brief's core extension and asymmetry test are undelivered although feasible. The `full=True` control path is half-built.
- **Documentation (7).** The seven required docs agree with each other and with the code, and they read without chat history. At review, the reopening was absent from the decision, status and handoff records. Those records now include it. The prior-art check continues in the empirical slice.
- **Post kit (6).** Four text drafts of 245–275 characters, numbers matching RESULTS, and every anchor resolving. The drafts address the baseline diagnostic. Any social post or outreach requires separate authorization.
- **Code (7).** The tests check behaviour exactly: the IV against a direct matrix solve, the Bartlett HAC by hand, the GIV formula with lagged shares and the $1M rule, the clipping, the gate bounds, and the degenerate fit. Points are lost for untested failure paths, the speculative `full=True` path, no end-to-end fixture, and the raw missing-archive failure.

### Not checked

The authors' original data and code (unavailable). A live refetch of every input (bytes would differ for CoinMarketCap). Per-chain fund supply history beyond the single Ethereum BUIDL read. Full texts of the BIS Bulletin 115 and SSRN 7362466 items (snippets only). The RWA.xyz terms and API.


### README figure review

The [README figure](../evidence/stablecoin-yield-response.png) uses Proofline v1.0.0. Its SHA-256 is `3d0fa1738e69ee86d11b1b402bb5ef629309b18d578d0eeb38f95f5c202390b7`. The horizontal scale covers every stored horizon. The line and band use the stored estimates and ±1.96 HAC standard errors for horizons 1–40. The modified impact estimate uses a separate diamond and interval. The literal impact fit is degenerate.

The export was inspected at full size and 400 px width. Figure text contrast is 13.20:1 on the paper background, and the marker shape, line and interval remain distinguishable without color. The figure matches the README and computed evidence. Design approval remains pending.
