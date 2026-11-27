# Handoff

The implementation is in the working tree. [Results](docs/RESULTS.md) collects the numerical findings and links to all paths. [Decisions](docs/DECISIONS.md) records the specification and MDE chosen before estimating. [Round 1 review](docs/QUALITY.md) covers the earlier diagnostic and remains a separate record.

## What was implemented

- A prespecified public stablecoin extension with OLS, signed GIV reduced form, descriptive May-style interaction, signed IV relevance checks and joint Anderson–Rubin inference. The negative first-stage F is 2.64 at day 10 and the joint AR region is unbounded in that direction.
- A two-contract Ethereum BUIDL ledger through November 24, 2026, with day-10 gross asymmetry in both samples and weaker day-10 differences after mapped reserve subtraction. The 2026 reserve-adjusted day-13 difference still excludes zero in the simultaneous test.
- Full response paths, weekday-calendar Bartlett HAC, simulated sup-t bands and controls, class, reserve, bridge and trimming sensitivities. The original stablecoin HAC output remains available for comparison.
- A refetch pipeline that checks parsed observations and uses an explicitly redistributable federal closing-balance extract. The commercial inputs, papers and raw chain responses remain in local ignored captures. [Method](docs/METHOD.md) · [Source terms](docs/SOURCES.md#archive-and-redistribution)

## Verification for the coordinating agent

The implementation check used the public file tree in an isolated checkout with no original provider archives. The documented fetch commands matched 19,408 Ethereum transfers and independently fetched the macro panel. All 16 tests passed. The clean-checkout stablecoin diagnostic and fund JSON were byte-identical. Stablecoin extension estimates, intervals and tests matched exactly after excluding fetch metadata. Review the exact commands and comparator fields in [Reproduction](docs/RESULTS.md#reproduction). A new independent assessment of this extension is pending.

The project uses the [MIT License](LICENSE) for code. The federal extract follows [Treasury's redistribution terms](https://fiscaldata.treasury.gov/api-documentation/#license-and-authorization). The repository's proposed short description is “Ethereum BUIDL flows and Treasury yields, with reserve sensitivities and a stablecoin IV benchmark.” Suggested topics are `treasury-bills`, `tokenized-funds`, `stablecoins`, `econometrics` and `reproducible-research`.

## Remaining boundaries

- The author-baseline gate remains closed. The mixed-source vintage, proprietary controls and impact implementation remain unavailable.
- The Ethereum inference represents two BUIDL share classes. Additional chain, issuer NAV and omnibus custody histories would be required for sector-wide or fully reserve-adjusted inference. The measured data fail the fund IV active-pair screen.
- A calendar-2026 rerun needs the remaining yield, macro and onchain observations. Update the pinned cutoff and source receipts after year-end releases, then rerun the published fund commands.
- The coordinating agent reran all 16 tests, verified the 57 archived inputs and matched all three estimation outputs using the documented comparisons. The second independent quality review is pending. Exact visual approval stays pending with the project owner. [Drafts and chart](posts/DRAFTS.md)

[Public repository](https://github.com/RahilBhavan/tokenized-fund-bill-yields)
