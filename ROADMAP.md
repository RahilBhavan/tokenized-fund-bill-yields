# Roadmap: Can tokenized Treasury flows move T-bill yields?

Updated 2026-11-28 after the round-6 repair. Planning only. Effort: S up to 3 days, M 1–2 weeks, L 3+ weeks.

**Current state.** The honest answer is "the data cannot tell". In the full sample, Ethereum BUIDL inflows and outflows both preceded higher 3-month yields at day 10. The full-sample reserve-adjusted outflow estimate is near zero (−0.07 bp per $100M), but only because one $1.8B transfer into Anchorage on 2025-10-13 minted and burned nothing and the adjustment books it as an outflow. Leaving October 2025 out gives +1.56 bp [+0.10, +3.01], the only one of 33 single-month deletions that moves the estimate off zero, so it is a sensitivity. A rule-based mint/burn-only adjustment gives +1.53 [+0.09, +2.98]. In 2026, a $100M outflow corresponds to +5.97 bp gross and +4.88 bp reserve-adjusted, and the adjusted estimate depends on one late-August episode (+6.35 bp [−6.12, +18.81] without it). The public stablecoin reconstruction matches the paper's moments (about −3.49 bp against the paper's −4 bp). Independent scores run 5, 6, 7, 8, 7, then 7 in round 6 (`7c0abc4`). The round-6 repair is done; the review loop closes after round 7. Open items for Rahil: card approval and posting, the multichain-source decision. The calendar-2026 rerun waits for year-end data.

**The bar.** Published work links stablecoin flows to T-bill yields: the repo reconstructs one such paper's instrument. RWA.xyz reports tokenized Treasury AUM (about $15.7B on September 14, 2026, per a search summary) through an API ([platform overview](https://app.rwa.xyz/platform-overview), accessed 2026-11-28). It does not publish **reserve-mapped daily net flows**, which separate stablecoin-reserve movements from investor flows. Even if no causal claim is possible, that dataset is reusable.

## Single change that most raises the ceiling

Stop trying to extract a causal answer the data can't give. Publish a **daily, reserve-mapped tokenized-Treasury flow panel** across funds and chains (gross flow, mapped-reserve flow, issuer-redemption settlement state), with a pre-registered test that runs only once the panel reaches a stated power threshold. A dataset others cite outlives a null regression.

## Ranked features

| # | Feature | Impact | Effort | Needs |
|---|---|---|---|---|
| 1 | Round-7 independent review of the round-6 repair (last round) | 4 | S | An independent reviewer (model or person) |
| 2 | Cross-fund flow panel (BUIDL on other chains, USTB, OUSG, BENJI, USYC) | 5 | L | Some chains may need a paid archive RPC: flag |
| 3 | Reserve-wallet mapping registry with evidence per wallet | 4 | M | No |
| 4 | Daily refresh and versioned CSV | 4 | M | Rahil approves any scheduled run |
| 5 | Power analysis and pre-registered next test | 4 | S | No |
| 6 | Benchmark against money-market fund flows (ICI weekly, free) | 3 | S–M | Check ICI data terms |

1. **Re-review.** *Proof:* a fresh review record on the repaired head. `python -m scripts.leave_out` output matches the lede, RESULTS and Draft 2, and `python scripts/mutation_probe.py` reports no survivors. The mint/burn-only sensitivity (built in round 6) separates the Anchorage transfer from true redemptions by rule.
2. **Panel.** *Proof:* per fund and chain, daily supply change reconciles to mint and burn events exactly, and mapped-reserve flows are separated with the settlement-lag rule applied.
3. **Reserve registry.** Each mapped wallet has a cited source (attestation, issuer page or onchain link). Unmapped large holders are listed, not assumed.
4. **Refresh.** *Proof:* re-running a past date from pins reproduces the stored row byte-for-byte.
5. **Power.** State the minimum detectable effect at day 10 for the current sample and the sample size needed. The next test is frozen before more data is collected.
6. **MMF benchmark.** Scale tokenized flows against traditional MMF weekly flows, so readers see relative size.

## Non-goals

No claim that tokenized funds move yields until the pre-registered test supports it. No yield forecasting and no trading signal.
