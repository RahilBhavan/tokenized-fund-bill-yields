# Roadmap: Can tokenized Treasury flows move T-bill yields?

Draft, 2026-11-28. Planning only; no repo edits. Effort: S up to 3 days, M 1–2 weeks, L 3+ weeks.

**Current state.** The honest answer is "the data cannot tell". In the full sample, Ethereum BUIDL inflows and outflows both preceded higher 3-month yields at day 10. In 2026, a $100M outflow corresponds to +5.97 bp gross and +4.88 bp reserve-adjusted, but the adjusted pooled interval includes zero. The public stablecoin reconstruction matches the paper's moments (about −3.49 bp against the paper's −4 bp). A November 27 settlement correction reversed the meaning of one draft. Independent review round 3 scored 7/10, the latest score. The reviewed gaps include the settlement artifact, now repaired and awaiting re-review, leave-one-month-out ranges missing from RESULTS, and a post kit that inherited the artifact.

**The bar.** Published work links stablecoin flows to T-bill yields: the repo reconstructs one such paper's instrument. RWA.xyz reports tokenized Treasury AUM (about $15.7B on September 14, 2026, per a search summary) through an API ([platform overview](https://app.rwa.xyz/platform-overview), accessed 2026-11-28). It does not publish **reserve-mapped daily net flows**, which separate stablecoin-reserve movements from investor flows. Even if no causal claim is possible, that dataset is reusable.

## Single change that most raises the ceiling

Stop trying to extract a causal answer the data can't give. Publish a **daily, reserve-mapped tokenized-Treasury flow panel** across funds and chains (gross flow, mapped-reserve flow, issuer-redemption settlement state), with a pre-registered test that runs only once the panel reaches a stated power threshold. A dataset others cite outlives a null regression.

## Ranked features

| # | Feature | Impact | Effort | Needs |
|---|---|---|---|---|
| 1 | Independent re-review of the settlement repair; add the leave-out ranges; fix the drafts | 4 | S | An independent reviewer (model or person) |
| 2 | Cross-fund flow panel (BUIDL on other chains, USTB, OUSG, BENJI, USYC) | 5 | L | Some chains may need a paid archive RPC: flag |
| 3 | Reserve-wallet mapping registry with evidence per wallet | 4 | M | No |
| 4 | Daily refresh and versioned CSV | 4 | M | Rahil approves any scheduled run |
| 5 | Power analysis and pre-registered next test | 4 | S | No |
| 6 | Benchmark against money-market fund flows (ICI weekly, free) | 3 | S–M | Check ICI data terms |

1. **Re-review.** *Proof:* a fresh review record on the repaired head, with the leave-one-month-out pooled ranges in RESULTS and Draft 2 matching +4.88 [+1.85, +7.90].
2. **Panel.** *Proof:* per fund and chain, daily supply change reconciles to mint and burn events exactly, and mapped-reserve flows are separated with the settlement-lag rule applied.
3. **Reserve registry.** Each mapped wallet has a cited source (attestation, issuer page or onchain link). Unmapped large holders are listed, not assumed.
4. **Refresh.** *Proof:* re-running a past date from pins reproduces the stored row byte-for-byte.
5. **Power.** State the minimum detectable effect at day 10 for the current sample and the sample size needed. The next test is frozen before more data is collected.
6. **MMF benchmark.** Scale tokenized flows against traditional MMF weekly flows, so readers see relative size.

## Non-goals

No claim that tokenized funds move yields until the pre-registered test supports it. No yield forecasting and no trading signal.
