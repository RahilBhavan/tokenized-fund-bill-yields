# Quality review

## Round 7 (final): November 28, 2026 UTC

This independent review covers HEAD `8509ee05cec423e43c94aac6f9b3a716e72c173a`, the round-6 repair, and is the last round of the review loop. Rubric v1; the overall score is the lowest dimension; owner-only and date-bound work does not lower a score. Reviewer: `claude-opus-5-5` (the builder is GPT-6.2 Sol).

| Answer | Evidence | Reproducibility | Usefulness | Completeness | Documentation | Post kit | Code | **Overall (min)** |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 9 | 10 | 9 | 10 | 9 | 8 | 8 | **8** |

The repair fixed what round 6 asked for: the lede is three sentences, the ex-October figure is labelled a sensitivity with its 1-of-33 denominator, and the rule-based mint/burn-only adjustment now exists. Every number I checked is right. Three dimensions sit at 8, for the reasons below.

### Independent rerun

| Check | Result |
|---|---|
| `python -m unittest discover -s tests` (uv venv Python 3.14, venv interpreter path) | **60 tests OK**, golden rebuild ran (data/ present) |
| `python -m scripts.leave_out` | Adjusted 1 of 33 deletions off zero (2025-10); mint/burn-only +1.53 [+0.09, +2.98], 26 of 33; gross 33 of 33. Matches README, RESULTS and STATE |
| `scripts.extend fund` offline to scratch | Daily CSV byte-identical; `fund-results.json` 37,270 floats within 1e-9 relative, no key or value differences |
| `scripts.figure --kind fund/stablecoin --check` | Both pass; PNG hashes equal `posts/DRAFTS.md` |
| `scripts/mutation_probe.py` | 36/36 killed |
| 13 fresh single-line mutants of my own | 7 of 12 non-equivalent killed (bridge sign is equivalent: the bridge balance is zero on every close) |

Spot checks: NBER share 1,268.68 / 15,600 = 8.13%; mapped shares 39.4% and 78.9%; variance drop 1 − (29.3/85.2)² = 88%; ex-October −15.56 bp/$B = +1.56 per $100M; 2026 gross +5.97 [3.87, 8.07].

### Does the lede pass a 10-second read, and is it honest?

The verdict is in the first six words and it is honest: nothing is overclaimed. But the lede now explains "cannot tell" with the fragile part (a near-zero adjusted number that it immediately attributes to one transfer). The stronger reasons are elsewhere. Full-sample inflows also preceded higher yields (+7.18 bp/$B), which is the V shape that points to confounding. And the rule-based mint/burn-only adjustment gives +1.53 [+0.09, +2.98], agreeing with the ex-October figure. So both ways of removing the Anchorage artefact give a small positive outflow association with a marginal lower bound. A stranger leaves thinking "the estimate is fragile" rather than "outflows and inflows both precede higher yields, so this does not identify a price effect". Answer 8.

### Round-6 gaps

| Gap | Status |
| --- | --- |
| Answer: lede too dense; ex-October read as the corrected number | **Partly closed.** Three sentences and the 1-of-33 denominator are there. The reason it gives is the weaker one |
| Evidence: no rule-based sensitivity | **Closed.** `mint_burn_mapped_only` with limits and a deletion count |
| Post kit: Draft 2 density, missing units | **Partly closed.** Units back, alt text three numbers. The draft still has seven numeric items |
| Code: fresh survivors on printed numbers | **Mostly closed.** Golden rebuild and unit cases added. HAC df guard and the leave_out counterparty slice still survive |
| Rahil / time items | Open, not scored |

### Fresh mutants (13, all reverted)

Killed: active-pair minimum 5→4, baseline pass band forced true, snapshot SHA guard, duplicate-transfer guard, same-day subtraction, slope_range estimates, leave_out month listing. Survived: figure word limit 20→21, contrast 4.5→1.0, clipped-interval upper check, snapshot HTTP-status guard, UTC-day bisection `>`→`>=`. Re-checked round-6 survivors: HAC df guard and the leave_out slice still survive. With data/ absent (clean clone) the same-day and slope_range mutants also survive, because the golden test skips.

### What remains (loop closed)

Agent, if commissioned later:
1. **Answer.** Give the V shape and the rule-based estimate as the reason for "cannot tell"; move −0.07 and 1-of-33 to RESULTS.
2. **Post kit.** Make Draft 2 the gross 5.97 claim plus one August-dependence sentence, no intervals.
3. **Code.** Negative tests for the three figure-check guards, a non-200 snapshot receipt, the day-boundary bisection, the HAC df guard and both leave_out counterparty lines.
4. **Docs nits.** `deletion_counts` docstring (says 4-tuple, returns 3); a missing "and" in the RESULTS reproduction paragraph.

Rahil: approve or reject both cards; decide on posting; decide on a keyed multichain source. Time: the calendar-2026 rerun after December 31.

## Round 6: November 28, 2026 UTC

This independent review covers HEAD `7c0abc454ad52877ae3f21fce8c4c8954b01e420`, the round-5 repair. It scores against rubric v1. The overall score is the lowest dimension. Owner-only and date-bound work does not lower a score. Reviewer: `claude-opus-5-5` (the builder is GPT-6.2 Sol).

| Answer | Evidence | Reproducibility | Usefulness | Completeness | Documentation | Post kit | Code | **Overall (min)** |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 7 | 8 | 10 | 9 | 10 | 9 | 7 | 8 | **7** |

The round-5 overclaim is gone, and every printed number I checked is right. The score stays at 7 for two reasons. The lede is now too dense to read in 10 seconds. It also treats the October 2025 leave-out as the corrected full-sample estimate without saying that this is the one deletion out of 33 that moves the estimate. Draft 2 got denser too.

### Independent rerun

| Check | Result |
|---|---|
| `python -m unittest discover -s tests` (fresh clone, uv venv Python 3.14) | **50 tests OK** |
| `scripts.extend fund` offline from the pinned archive, outputs to scratch | Daily CSV **byte-identical**. `fund-results.json` identical after `del(.macro_input_sha256)` |
| `python -m scripts.leave_out` | Matches the README, the RESULTS month-dependence table and Draft 2. The 2025-10-12 to 10-13 closes show a gross change of +$0.0M and an Anchorage change of +$1,799.1M |
| `scripts.figure --kind fund/stablecoin --check` | Both pass. The fund PNG hash `c1074338…` equals the evidence file |
| `scripts/mutation_probe.py` (venv interpreter) | 23/23 killed |
| 14 fresh single-line mutants of my own | 7 killed. One survivor (bridge sign) is equivalent on the pinned data |

These checked out against the JSON: 2026 day-10 negative slopes −59.67 [−80.68, −38.66] gross and −48.76 [−79.03, −18.49] adjusted (5.97 and 4.88 bp per $100M); full gross +7.18 / −6.57; the pooled −1.31 and −20.17; ex-October −15.56 [−30.07, −1.05] adjusted and −9.86 [−17.67, −2.06] gross; the flow SD of 85.2 to 29.3 $M (an 88% variance drop); the mapped shares of 39.4% and 78.9%; and the NBER share of 8.13%.

Reviewer note: my first mutant pass called `realpath` on the venv interpreter. That resolved to system Python without numpy, so every mutant "died" from an ImportError. I discarded that pass and reran with the venv path. `mutation_probe.py` uses `sys.executable`, so it gives a true result only when launched with the venv interpreter.

### Is leaving out October 2025 cherry-picking?

I recomputed the systematic leave-one-month-out from `leave_one_month_out.by_month`, looking at the day-10 negative slope:

| Sample, treatment | Deletions | Interval excludes zero | Extreme deletion |
|---|---:|---:|---|
| Full, gross | 33 | 33 | 2025-10 (−9.86) |
| Full, adjusted | 33 | **1** (2025-10 only) | 2025-10 (−15.56); next is 2025-04 at +0.23 |
| 2026, gross | 11 | 11 | 2026-08 |
| 2026, adjusted | 11 | 10 | 2026-08 is the only exception |

There is a mechanism behind choosing October: a $1.8B transfer into Anchorage that minted and burned nothing, which the adjusted series books as an outflow. RESULTS also shows the full range (adjusted negative-slope range [−15.56, 1.60]). So this is not a hidden cherry-pick. Still, the lede presents the extreme of 33 deletions, with a marginal lower bound of +0.10, as the alternative estimate. It never says that the other 32 deletions keep the near-zero estimate. The honest summary: the full-sample adjusted estimate is near zero unless October 2025 is dropped, and October holds a non-redemption transfer. The rule-based fix is a mint/burn-only adjusted sensitivity, which is still not built.

### Round-5 gaps

| Gap | Status |
|---|---|
| Answer: "removes the full-sample outflow association" overclaim | **Closed.** Withdrawn everywhere. A new framing gap is logged below |
| Evidence: "driven by mapped reserve moves" | **Closed.** Deleted. Ex-October gross +0.99 [+0.21, +1.77] is reported |
| Post kit: Draft 2 repeats the claim, drops the unit and is dense | **Partly.** The claim is qualified. The draft now has eight estimates, and the last sentence drops "per $100M" again |
| Documentation: ROADMAP stale; "keeps the point estimate" | **Closed** |
| Code: 8 surviving mutants | **Closed** for those 8. A fresh probe killed 7 of 13 non-equivalent mutants |

### Remaining agent gaps

1. **Answer.** Cut the lede to three sentences. Say that the full-sample adjusted estimate is near zero in 32 of 33 single-month deletions, and that only dropping October 2025 gives +1.56 [+0.10, +3.01]. Move the gross ex-October figure to RESULTS.
2. **Post kit.** End Draft 2 after the August sentence and keep at most three numbers in its alt text.
3. **Code.** Add a golden test that runs the offline rebuild against `evidence/` when `data/` is present. Add unit cases for the trim cutoff, the NBER share denominator, ambiguous-day counting and the `slope_range` month labels. Each of these survived a fresh mutant.
4. **Evidence.** Build the mint/burn-only (reserve-transfer-netted) adjusted sensitivity so the October transfer is handled by rule, not by calendar month.

Rahil: card approval, posting, and whether to buy multichain coverage. Time: the calendar-2026 rerun after December 31.

## Round 5: November 28, 2026 UTC

This independent review covers HEAD `cc5340a9dd84f688af04b9511716c5d06edeba52`: the round-4 repair (`e2bbb13`) and the numpy/pandas pin bump (`cc5340a`). It scores against rubric v1. The overall score is the lowest dimension. Owner-only and date-bound work does not lower a score. Reviewer: `claude-opus-5-5` (Claude family). Builder: GPT-6.2 Sol. [Scores and gaps](../QUALITY.json)

| Answer | Evidence | Reproducibility | Usefulness | Completeness | Documentation | Post kit | Code | **Overall (min)** |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 7 | 7 | 10 | 9 | 10 | 8 | 7 | 8 | **7** |

Round 4 scored 8 at `3bd67cb`. The August disclosure is accurate and well placed. The score falls because the repair added a new full-sample claim to the lede, and the evidence does not support it. The round-4 review suggested that wording. This round finds the suggestion was wrong.

### Independent rerun

| Check | Result |
|---|---|
| `python -m unittest discover -s tests` (fresh clone, uv venv Python 3.14.8, `requirements-figure.txt`) | **40 tests OK** |
| `scripts.extend fund --output rerun.json --daily-output daily.csv`, offline from the pinned archive | Both files are **byte-identical** to `evidence/` (so also after `jq 'del(.macro_input_sha256)'`) |
| `scripts.figure --kind fund --check` and `--kind stablecoin --check` | Pass (20 words, 13.20:1) |

Numbers checked against the rebuilt JSON, with no mismatches:
- Leaving August 2026 out moves the adjusted negative slope to −63.45 [−188.14, 61.23] bp/$B. The next-largest upper bounds are −11.46 (October) and −11.23 (February), so "at most −11.2" holds.
- The largest gross 2026 leave-out upper bound is −25.32 (June).
- The full-sample adjusted negative slope is 0.67 [−2.00, 3.35], or −0.07 [−0.34, 0.20] per $100M.
- August outflow windows: −119.7, −119.8, −113.3 and −98.3 $M, about $100M of each from `0xf8b2…2e0c`. The next window is −31.3 $M (October 26).

### Round-4 gaps

| Gap | Status |
|---|---|
| August dependence of the +4.88 bp estimate | **Closed.** Stated next to every use, with signed leave-out rows and an outflow-window table |
| Full-sample adjusted null missing from prose | **Closed as asked, but overclaims.** See the new gap below |
| Draft 2 heading | **Closed.** Retitled around survival, with the August qualifier |
| Five surviving mutants and lag audit | **Closed.** All seven re-run mutants are killed |
| Stale round-3 language and the `check_estimates` traceback | **Closed.** ROADMAP is newly stale |

### New finding: the full-sample adjusted null is one transfer

On 2025-10-13, $1.8B of BUIDL moved from unmapped holders (mainly `0x3a52…cb8b` and `0x7492…f9ec`) through `0xa38e…3f68` into Anchorage (`0x2004…8451`). There was no mint or burn. Gross supply is unchanged that day. The adjusted series subtracts mapped balances, so it books a **−$1.8B non-reserve outflow**. That outflow makes up the three largest full-sample adjusted windows (−$1,799M, raw yield change −9 to −13 bp). In the JSON:

| Day-10 outflow slope, bp/$B | All months | October 2025 left out |
|---|---:|---:|
| Full, gross | −6.57 [−9.72, −3.43] | −9.86 [−17.67, −2.06] |
| Full, less mapped reserves | 0.67 [−2.00, 3.35] | **−15.56 [−30.07, −1.05]** |

So the README sentence "removing mapped stablecoin reserves removes the outflow association" rests on a holder-to-reserve transfer that moved no bills. Without that month the adjusted association comes back, larger than the gross one (+1.56 bp per $100M [0.10, 3.01]). The RESULTS sentence "the full-sample gross outflow association is therefore driven by mapped reserve moves, mainly Anchorage in October 2025" is also contradicted: dropping October 2025 makes the gross slope stronger. The influence table already prints the −30.07 (2025-10) bound, but the prose ignores it.

### Mutation probe

13 fresh single-line mutants, 5 killed. The survivors:
- The p-value formula, so no printed p is tested.
- The counterparty window start, which changes the printed address contributions.
- The transfer-date sensitivity (`pending["mapped"]` instead of `pending["total"]`).
- Two audit counts (`mapped_positive_closing_days`, `active_weekdays`).
- `flow_sd` ddof and the `hac_lags` label.
- A near-equivalent epsilon in `signed()`.

The evidence rebuild catches the reporting mutants, but that is a reproduction step, not a test. All mutants were reverted and the trees are clean.

### Remaining agent fixes

1. Replace or qualify the full-sample adjusted sentence in the lede, results row, RESULTS, HANDOFF and STATE (October 2025 transfer; +1.56 [0.10, 3.01] without it).
2. Delete "driven by … mainly Anchorage". Disclose next to the adjusted results that the adjusted treatment counts secondary transfers into mapped wallets as flows. Optionally add a mint/burn-only sensitivity.
3. Remove or qualify the full-sample clause in Draft 2 and the alt text.
4. Refresh ROADMAP. Correct "keeps the point estimate" to "keeps the sign".
5. Add tests for the p-value, the window start, the sensitivity and the audit fields.

Owner and time items are unchanged: card approval and posting, the keyed multichain source decision, and the post-December-31 calendar-2026 rerun.

## Round 4: November 28, 2026 UTC

This independent review covers HEAD `3bd67cb087469db90e4bff75d04903a024b3bbe9`: the settlement repair (`1df2cb8`) and its recheck (`3bd67cb`). It scores against rubric v1, and the overall score is the lowest dimension. Owner-only and date-bound work does not lower a score. Reviewer: `claude-opus-5-5` (Claude family). Builder: GPT-6.2 Sol, recorded in DECISIONS, so the families differ. [Scores and gaps](../QUALITY.json)

| Answer | Evidence | Reproducibility | Usefulness | Completeness | Documentation | Post kit | Code | **Overall (min)** |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 8 | 10 | 9 | 10 | 9 | 8 | 8 | **8** |

Round 3 scored 7 at `2cb826d`. The repair fixes the measurement artifact that capped that round. The lede no longer overclaims. The remaining cap is disclosure: the headline reserve-adjusted outflow estimate rests on one episode, and the full-sample adjusted null is missing from the prose.

### Independent rerun

| Check | Result |
|---|---|
| `python -m unittest discover -s tests` (fresh clone, Python 3.13.15 venv) | **32 tests OK** |
| `scripts.extend fund` offline from the pinned archive (the archive digest is checked) | `fund-results.json` and `buidl-ethereum-daily.csv` **byte-identical** to `evidence/` |
| `scripts.figure --kind fund --check` from the rebuild, and `--kind stablecoin --check` | Pass. The fund PNG is byte-identical |
| `scripts.check_estimates` | Fund: 1,684 fits, coefficient error 8.70×10⁻¹⁰, SE error 4.91×10⁻⁸. The stablecoin half needs the live refetch, which was not rerun this round |

Numbers checked against `evidence/fund-results.json`, with no mismatches:
- 2026 day-10 outflow slopes of −59.67 and −48.76 bp/$B, which are 5.97 and 4.88 bp per $100M.
- Adjusted difference 42.19 [9.88, 74.51], p = .0105.
- Adjusted pooled slope −20.17 [−41.28, 0.94].
- Flow SD of $85.2M → $29.3M, an 88% drop in variance.
- Mapped shares of 39.4% and 78.9%.
- Redemption audit totals of $5.169B, $3.431B, $425.0M, 11 closes and a $200M peak.

### FIFO settlement fix

The fix is correct:
- `redemption_lots` orders logs by (block, log index), rejects duplicates and overdrafts, and debits lots FIFO, keeping partial remainders at the front.
- Adjusted supply = gross − mapped direct balances − mapped-origin lots still in redemption custody. A mapped send to the redemption wallet therefore leaves adjusted supply unchanged, and the later burn lowers gross and pending together.
- Both series reconcile to the attributed flows in integer units at every close. Mapped balances bounded by mapped-first and mapped-last orderings coincide at all 999 closes.
- Mutating the adjusted definition back to same-day subtraction, or flipping the pending-lot adjustment sign, fails the delayed-burn tests.

### Causality in the lede

The lede does not overclaim causality. It opens with "The data cannot tell whether BUIDL flows move bill yields". It uses "associated" and "preceded", and Scope says the regression lacks an instrument. RESULTS calls the full-sample V consistent with confounding or reverse causality.

### Red-team findings

1. **The adjusted 2026 outflow estimate rests on one episode.** The largest adjusted 2026 outflows are five overlapping windows ending August 21–27, from about −$98M to −$120M. The next largest is −$31M. Leaving out August keeps the point estimate (−63.45 bp/$B) but gives [−188.14, 61.23], which includes zero. RESULTS reports leave-out ranges for the difference and the pooled slope only. The gross 2026 outflow slope is robust: its worst leave-out upper bound is −25.3.
2. **The full-sample adjusted outflow null is not stated.** The adjusted outflow slope is 0.67 bp/$B [−2.00, 3.35], an implied −0.07 bp per $100M outflow. So the full-sample gross outflow association is a mapped-reserve effect, mainly Anchorage in October 2025. The card shows this, but no prose does.
3. **Draft 2's heading says reserves "cut" the estimate.** The two intervals overlap almost entirely and their difference is untested. The supported point is that the association survives the adjustment.
4. **Mutation probe: 15 mutants, 10 killed by tests.** The equality-difference score, interval symmetry, FOMC window length and lead-placebo shift are untested at unit level. `check_estimates` and the evidence rebuild catch the first three. The partial-lot requeue position is also unpinned, though it is output-equivalent on observed data. All mutants were reverted.

### Round 3 gaps at this HEAD

| Round 3 gap | Status |
|---|---|
| Settlement-lag artifact in the adjusted treatment | **Closed.** FIFO pending lots are subtracted. Rebuild and tests verified |
| Lede's reserve-adjusted claims depend on the artifact | **Closed.** The lede and table were rewritten, and the adjusted pooled interval is reported as spanning zero |
| Pooled-slope leave-one-month-out missing | **Closed.** Rows were added to the influence table |
| Draft 2 and card inherit the artifact; title is a label; per-$1B extrapolation | **Closed.** The card title states the point, both card and draft use per-$100M units, and the numbers are corrected (heading framing is a new nit) |
| Mapped-reserve share unstated | **Closed.** There is a README table and a published daily ledger CSV |
| No delayed-redemption test | **Closed.** There are delayed-burn, mixed-sender and integration tests |
| SOURCES fonts contradiction; README cites round 2 | **Closed** |
| Coverage (Rahil), December data (time), card approval (Rahil) | Open, exempt |

### Dimension reasoning

- **Answer 8:** The lede is clear and honestly hedged. It leaves out the full-sample adjusted null.
- **Evidence 8:** Every number traces. The headline adjusted estimate's dependence on August is not disclosed beside it.
- **Reproducibility 10:** The offline rebuild is byte-identical.
- **Usefulness 9:** The double-counting share and the daily ledger are citable. The narrow coverage is an owner decision.
- **Completeness 10.**
- **Documentation 9:** STATE, HANDOFF, DECISIONS and both READMEs still call round 3 final.
- **Post kit 8:** Draft 2's heading framing.
- **Code 8:** 5 of 15 mutants survive the unit suite.

### Path to 9+

Disclose the August dependence and the full-sample adjusted null next to the claims. Retitle Draft 2 around survival. Add tests for the difference SE, FOMC window, placebo alignment and partial-lot order. Refresh the score trend in the docs.

### Not checked

This round did not rerun the live stablecoin refetch, the live Ethereum chain refetch or the keyless RPC checks. Round 3 ran them and the archive digest is unchanged. Card design approval is Rahil's.

## Round 3: November 27, 2026 UTC

This independent model-assisted review covers HEAD `2cb826d33aeafda632313f3437747f2f65c2bbfb`, the repair of the round 2 findings. It scores against the project rubric (v1). The overall score is the lowest dimension score. Work that waits on the project owner or on a date does not lower a score. The reviewer is `claude-opus-5-5` (Claude family). The repository does not record the builder's model, so the owner should confirm that the two model families differ. [Scores and gaps](../QUALITY.json)

| Answer | Evidence | Reproducibility | Usefulness | Completeness | Documentation | Post kit | Code | **Overall (min)** |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 7 | 7 | 10 | 8 | 10 | 9 | 7 | 8 | **7** |

Round 2 scored 6 at `e4aefd1`. The repair closed nearly every round 2 gap. The README now describes the full-sample V-shape correctly, leads with a fund card and states the sign economics. RESULTS reports the placebos, leave-one-month-out, fixed-b and FOMC checks, the holder decomposition and the stablecoin reduced-form direction. The figure build is pinned and reproduces byte for byte, the USTB and USYC item is closed by a recorded decision, and the fund failure paths are tested. The new cap comes from one measurement artifact in the reserve-adjusted treatment. It drives the two 2026 reserve-adjusted claims in the lede, one draft and one row of the fund card.

### Independent rerun

The reviewer made a fresh clone of the reviewed SHA in an isolated scratch directory with no provider archive. The setup was Python 3.13.15, `pip install --only-binary=:all: -r requirements-figure.txt`, then every README command in order. Heavy steps ran under the shared workload budget.

| Check | Result |
|---|---|
| `python -m unittest discover -s tests -v` | **30 tests, OK** (4.3 s) |
| `scripts.snapshot refetch` | Exit 0 in 10 s. 18 `EXACT_BYTES`, 39 `SAME_OBSERVATIONS` of 57. Treasury Fiscal Data answered this time, so no fallback ran. Round 2 exercised the fallbacks live |
| `scripts.replicate --live …`, then `cmp` | **Byte-identical** to `evidence/stablecoin-results.json` |
| `scripts.extend stablecoin --live …`, then the documented `jq` diff | **Match.** Only `mode` and `source_comparison` differ |
| `scripts.fund_snapshot chain` | 19,408 transfers. Fingerprint `95c9048a…` matches the receipt (5 min 33 s) |
| `scripts.fund_snapshot macro`, `scripts.extend fund`, then the documented `jq` diff | **Estimates match.** Only `macro_input_sha256` differs. The normalized macro panel hash `a6606e5a…` matches |
| Both `scripts.figure … --check` | Pass, with 19 and 20 words and 13.20:1 contrast. **Both PNGs byte-identical** to `evidence/` (`cf1addee…`, `0cd3bfb5…`) |
| `scripts.check_estimates` | 1,356 fund fits: max coefficient error 8.70×10⁻¹⁰, max SE error 4.09×10⁻⁸. 41 stablecoin fits: 3.09×10⁻¹¹ and 9.83×10⁻¹² |
| Keyless RPC at block 26,488,468 | Block hash `0x7b7a7a32…` and timestamp 2026-11-24 23:59:59 UTC match the receipt. `totalSupply` is $166.96M + $239.42M = **$406.38M**. `balanceOf(0x68a9…dff1)` on BUIDL-I is **$113.55M** |

### Number and source checks

- Every fund number in the README, RESULTS, drafts and alt text was checked against `evidence/fund-results.json`, and every stablecoin number against `evidence/stablecoin-extension.json`. No mismatches were found. Examples: +7.18 and −6.57 bp/$B; pooled −1.31 [−5.38, 2.76], −23.19 [−42.10, −4.28] and −17.47 [−29.87, −5.07], with simultaneous [−51.74, 5.35] and [−36.97, 2.03]; MDEs 6.57, 22.84, 7.80 / 4.50 / 9.93 and 16.87 / 30.03 / 32.38; covariance shares 85.8% and 34.6%; fixed-b critical values 2.02 and 2.15.
- Coverage ratios were recomputed: $1.2687B / $15.6B = 8.1%, against NBER's $2.823B BUIDL figure = 44.9%, and $496.1M / 1.175 = €422M, which is 6.0% of €7B and 28.5% of €1.481B. The FOMC dates in `fund_diagnostics.py` match the Fed's 2024–2026 schedule.
- DeFiLlama's keyless `/protocol/blackrock-buidl` still serves a `dummy.js` module with an empty TVL array. That confirms the coverage limit is a provider barrier, not an agent omission.

### Red-team findings

**1. The 2026 reserve-adjusted treatment contains a settlement-lag artifact (material).** `read_funds` builds `net_mapped_reserve` as gross supply minus same-day mapped wallet balances. When a mapped wallet redeems through the issuer redemption wallet, its balance falls on the transfer day but supply falls on the burn day. The balance histories in `evidence/fund-results.json` show the case that matters. On 2026-09-16, Grove's BUIDL-I balance fell by $250M and the redemption wallet went from $0 to $200M. On 2026-09-17 the redemption wallet returned to $0 as the lot was burned. The adjusted series therefore records a spurious **+$200M** non-reserve inflow in the window ending September 16 and a **−$200M** outflow in the window ending September 23. Those are two of the three largest adjusted 2026 windows (RESULTS lines 169–170), about 5.5 times the $36.5M adjusted SD, and both straddle the September 16 FOMC. RESULTS line 177 describes the mechanism in general terms but does not correct it.

Reviewer probe: the project's own functions on the reproduced panel. It first reproduces the project's gross and adjusted estimates exactly. The correction then keeps redemption-wallet lots sent by mapped wallets, tracked in FIFO order, in the mapped bucket until they are burned. Day 10, bp/$B, pointwise 95%:

| 2026, day 10 | Project adjusted | Corrected: mapped lots stay mapped | Corrected: all lots at request date |
|---|---:|---:|---:|
| Flow SD | $36.5M | $29.3M | $29.2M |
| Negative (outflow) slope | −28.42 [−57.73, 0.88] | **−48.76 [−79.03, −18.49]** | −49.90 [−80.75, −19.06] |
| Signed-slope difference | 17.84 [−20.28, 55.96] | **42.19 [9.88, 74.51]**, p=.011 | 43.33 [10.37, 76.29] |
| Difference, FOMC treatment windows excluded | 50.81 [14.92, 86.69] | 48.73 [12.54, 84.92] | 50.62 [12.09, 89.14] |
| Pooled slope | −17.47 [−29.87, −5.07] | **−20.17 [−41.28, 0.94]** | −20.66 [−42.20, 0.87] |
| Pooled, leave-one-month-out range | [−22.11, −3.76] | [−37.33, −6.59] | [−38.97, −7.32] |
| Day-13 difference | 92.94 [47.61, 138.28] | 101.47 [59.28, 143.66] | 101.89 [60.11, 143.67] |

After the correction, the adjusted 2026 outflow association and the equality rejection hold at days 10 and 13 and survive the FOMC exclusion. The adjusted pooled interval now reaches zero pointwise. In the full sample nothing material moves: the difference goes from 4.96 to 5.12 and the pooled slope from 2.28 to 2.40. The README statements that "the pooled day-10 slope stayed negative after subtracting mapped reserves" with both intervals excluding zero, and that "the adjusted equality result is sensitive to horizon and FOMC timing", are largely artifacts of this one-day lag. So are draft 2's +2.84 bp [−0.09, 5.77] per $100M (corrected +4.88 [+1.85, +7.90]), the 2026 "Less reserves" outflow row on the card and the 34.6% "mapped reserve" share of the adjusted flow. The tokenization-teams figure changes from an SD of $85M → $36M (82% of variance) to $85M → $29M (88%). The direction of the main 2026 story is unchanged and becomes stronger.

**2. The pooled-slope influence is unreported.** RESULTS gives leave-one-month-out ranges only for the signed difference. At HEAD, leaving out September 2026 takes the adjusted 2026 pooled slope to −3.76 [−32.9, 25.4]. The gross 2026 pooled slope is robust: its range is [−35.97, −14.11], and it survives the FOMC exclusion (−22.07 [−43.49, −0.65]), the day dummy and fixed-b ([−43.95, −2.43]).

**3. Signed and linear interpretation is now correct.** RESULTS line 97 and METHOD state that under price pressure both signed slopes are negative. They describe the full-sample +7.18 / −6.57 pattern as a V consistent with confounding or reverse causality, and they treat the equality rejection as rejecting linearity, not as showing that outflows are larger. The card plots −β⁻ as the implied response to an outflow, and a test checks that reversal. The stablecoin reduced form is described with the right direction. Two wording issues remain in the lede. It says "large" inflows and outflows, although each side is a linear slope. It says flows "lined up with higher 3-month yields" without "after market controls". The largest full-sample outflow windows (Anchorage, October 2025) had raw day-10 yield changes of −3 bp, so the sign is conditional.

**4. Identification and uncertainty are handled honestly elsewhere.** Every regression is called a conditional association. No fund IV is fitted because the pre-registered screen fails. The weak outflow-side stablecoin IV is reported through an unbounded AR set, not a point estimate. Ex ante and realized MDEs are given. Pointwise and simultaneous intervals are labelled throughout. The forward EFFR, 6-month and 1-year controls make the outcome partly a bill-curve residual. The omit-forward sensitivity keeps the sign pattern (2026 difference 85.12 [39.77, 130.48]).

**5. Receipts and code.** Contract addresses, blocks, transfer fingerprints, macro URLs and hashes, and the issuer feed hash are pinned. The independent full-design OLS with direct-lag HAC matches every stored fit. The 30 tests exercise behaviour: hand-checked HAC, a known-asymmetry DGP, sup-t against Šidák, the AR profile against brute force, ledger failure paths, FIFO attribution and an end-to-end synthetic fund archive. They do not cover a mapped-wallet redemption that settles on a later day, which is how finding 1 passes.

### Round 2 gaps at this HEAD

| Round 2 gap | Status |
|---|---|
| "Asymmetric" headline and V-shape | Fixed |
| Hero chart did not show the fund finding | Fixed. The fund card is the README hero |
| Sign economics missing | Fixed (RESULTS line 97, METHOD) |
| Fragile 2026 adjusted null | Disclosed, but the root cause is finding 1 |
| Placebo, influence, fixed-b and FOMC checks | Fixed |
| Unmapped concentrated holders | Fixed. Disclosed and checked against `balanceOf`, beneficial owners unidentified |
| Stablecoin reduced-form direction | Fixed |
| Figure environment | Fixed. Pinned requirements and bundled OFL fonts, byte-identical rebuild |
| Decision-relevant reading for tokenization teams | Fixed. A stock-overlap gap remains (below) |
| USTB and USYC comparison | Closed by a recorded decision with archive checkpoints |
| Stale docs and METHOD markup | Fixed. One new contradiction in SOURCES (below) |
| Fund exhibit and draft 2 interval | Fixed. Draft 2 now inherits finding 1 |
| Fund pipeline failure paths | Fixed (14 new tests) |
| Coverage, calendar 2026, card approval and posting | Exempt (owner or date) |

### Dimension reasoning

- **Answer (7).** A stranger reads the question and the first sentence ("The data cannot tell whether BUIDL flows move bill yields") within seconds. The full-sample V-shape is now described correctly, and nothing overclaims causality. But two of the five supporting sentences rest on the settlement-lag artifact. The corrected 2026 story is stronger on the outflow side and weaker on the pooled slope. The remaining sentences are dense test jargon.
- **Evidence (7).** Every checked number traces to the JSON or a primary source. The five layers stay separate, and the limits sit next to their claims. The diagnostics the round 2 review asked for are reported. Points are lost because the reserve-adjusted treatment, an explicit sensitivity behind headline claims, is mismeasured in a way the project's own FIFO code could fix, and because the pooled-slope leave-out results are unreported.
- **Reproducibility (10).** A clean clone with no archive reproduced every estimate under the documented comparisons. It also reproduced the stablecoin diagnostic and both PNGs byte for byte, the transfer fingerprint and the macro panel hash, and all 1,356 + 41 fits in the independent check. Inputs are pinned by block, date and hash, and live-source changes are detected and reported.
- **Usefulness (8).** The work goes beyond the named prior art (NBER w35412, Georgetown, ECB, BIS) with an onchain, reserve-decomposed flow measure and path-wide inference, and with a weak-IV diagnosis of the outflow side that the June paper dropped. The double-counting warning for sector flow measures is the right takeaway. The most citable figure is computed but not stated: on the NBER benchmark date, 78.9% of Ethereum BUIDL ($1.000B of $1.269B) sat in mapped stablecoin-reserve wallets, and 39.4% on the ECB date. No reusable daily series is published. Coverage beyond Ethereum is owner-gated and does not count against this score.
- **Completeness (10).** The brief is delivered. It has a closed baseline gate, the stablecoin LP baseline and sign tests with weak-IV inference, an approximate fund design with a pre-registered MDE and coverage, a 2026 subsample, formal equality tests, uncertainty and explicit nulls. The narrowing to Ethereum BUIDL and the USTB/USYC closure are recorded decisions. The calendar-2026 rerun is time-gated.
- **Documentation (9).** The seven core records agree with each other and with the code, and they read without the chat history. One factual contradiction remains: the SOURCES archive table says third-party fonts are not bundled, while `assets/fonts` bundles them. The pointers to the "round 2" review will need updating with the repair.
- **Post kit (7).** There are four single-claim drafts. Every number links to RESULTS, both cards pass automated checks and are at most 20 words, and the alt text is accurate. Draft 2 and the card's 2026 "Less reserves" row carry the artifact, and the corrected draft-2 message reverses. The fund card's title is a label, not the point. The card's per-$1B scale extrapolates beyond 2026's largest $384M outflow and does not match the draft's per-$100M scale. Visual approval is the owner's and is exempt.
- **Code (8).** The tests are behavioural and cover failure paths. The independent estimate check is strong, and no dead or faked code was found. The treatment builder ignores redemption-wallet settlement timing, and no test exercises a lagged mapped redemption.

### Path to 9+

Repair the adjusted treatment with FIFO mapped redemption lots, and keep the old definition as a labelled sensitivity. Rerun and propagate the corrected numbers through RESULTS, the README lede, the card and draft 2. Add the pooled-slope leave-out rows. Report the reserve stock overlap on the NBER and ECB dates and publish the daily series. Add the lagged-redemption test. Fix the SOURCES font row. Every gap in [QUALITY.json](../QUALITY.json) has an owner and a concrete fix.

### Not checked

Fresh `discover` archive reads at all five anchor blocks: only the cutoff block was rechecked. Historical beneficial ownership of the unmapped holders. Full texts of the SSRN items. HAC kernels other than Bartlett with fixed-b. Whether other mapped wallets used routes besides the redemption wallet: only that wallet's FIFO lots were tested.

---

## Round 2 record (preserved, reviewed `e4aefd1`)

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
