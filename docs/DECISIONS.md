# Decisions

This log records the baseline passing rule, reconstruction choices and publication scope.

## 2026-11-26

- Evaluate the published baseline in its original sample before collecting extension data. A failure to reconstruct the instrument leaves the gate closed.
- Select the paper version, horizon, normalization and numerical tolerance before estimating. Require the same response sign and a magnitude within a factor of two of the specified nonzero headline estimate. This operational definition of “close” is a project judgment.
- Sequence the baseline, conditional fund panel, extension and write-up. Require an independent rerun and a review from a different model family.
- Before estimating, pinned the canonical BIS June 2026 revision (PDF SHA-256 `f98543e21976dace3fc50c02e872cd0a41cd0ae5af8c6b52d42f5c7ff524506a`), Figure 7 right panel, Equation (4), January 4, 2021–March 31, 2026. The single gate is horizon zero, where Section 3.4 gives a point estimate of −0.71 bp per +$3.5 billion in five-trading-day stablecoin inflows. The inclusive passing interval is [−1.42, −0.355] bp. Horizons 10 and 13 are descriptive cross-checks. The canonical release matches the brief’s granular IV. A proxy estimate cannot pass the gate.
- The public diagnostic uses keyless CoinMarketCap end-of-day market caps from the public chart service, in the current vintage, and the DeFiLlama-only GIV, with simple calendar-day growth, pooled median-centered MAD clipping, and rolling five weekday observations of the daily GIV. It preserves weekday positions, keeps missing market data missing, and uses complete cases at each horizon. These are explicit reconstruction choices where the paper does not publish a data build. The public LP uses the available controls and a Bartlett HAC bandwidth of max(1, h+1).
- The first run exposed an exact linear dependence in the literal Equation (4) at h = 0. Mark that regression degenerate and preserve its first-stage diagnostic. Report a separate impact sensitivity that drops the contemporaneous five-day change in 3-month yields on the same rows. The pinned gate and its tolerance are unchanged.
- Stopped before the fund panel and asymmetry test because the published baseline could not be reconstructed. The public sensitivity cannot decide that gate.
- An independent reviewer recomputed the IV estimates and HAC errors. In one documentation repair round, added pointwise uncertainty to the results and impact draft, corrected five-day IV coverage, and clarified the archived-input requirement. A separate rerun checked the intervals against the unrounded results. No model or data changes were needed.
- The project owner authorized GitHub publication after the repository and publication history are sanitized. The original archive stays private. The public tree includes source URLs, access dates, hashes, retrieval code and aggregate research outputs.
- The project owner reopened the research scope for an approximate public-data extension. Keep the published-baseline gate closed. Pre-specify sign-split stablecoin tests and a noncausal fund-flow analysis, including the 2026 subsample. Report impulse responses, uncertainty and formal equality tests. Record power and coverage before fitting the fund model. Treat nulls and weak identification explicitly. These are approved research tasks and remain unestimated.
- The latest independent quality assessment covers the stablecoin diagnostic and assesses the open work under the reopened scope. Its suggested specifications and feasibility estimates are review findings. The empirical analysis will record its selected designs before estimation. [Quality review](QUALITY.md)

## 2026-11-27

- The project owner selected the [MIT License](../LICENSE) for the project code. Third-party filings, papers and data retain their own terms.
