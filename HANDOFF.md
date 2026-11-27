# Handoff

This implementation slice addresses the agent-owned round 2 findings. The [independent assessment](docs/QUALITY.md) and [gap record](QUALITY.json) describe the pre-repair state. The new [Results](docs/RESULTS.md) and [Decisions](docs/DECISIONS.md) identify the exploratory additions alongside the prespecified estimates.

## Verified

- The full-sample gross day-10 split is V-shaped and the pooled slope is inconclusive. The pooled 2026 association remains negative pointwise after subtracting mapped reserve holdings. The path-wide day-10 pooled intervals span zero. The adjusted 2026 equality test varies with horizon and FOMC timing.
- The independent full-design OLS and direct-lag HAC calculation matched 1,356 fund fits and 41 stablecoin reduced-form fits. The [fund results](evidence/fund-results.json) retain all paths, FOMC and timing fits, month deletions, fixed-b intervals, five-window tables, variance decompositions and wallet histories.
- Keyless RPC reads reconfirmed five block hashes, ten BUIDL contract supply readings, and 44 cutoff wallet balances. The same [archive receipt](evidence/fund-followup-checks.json) checks six Ethereum unit and oracle checkpoints for USTB and USYC. The USTB early NAV gap and unreconciled cross-chain histories close the comparison work for this panel. [Decision](docs/DECISIONS.md#round-2-follow-up-diagnostics)
- The [README commands](README.md#run-it) ran with Python 3.13 in an isolated checkout, starting without provider archives. The live stablecoin diagnostic matched by bytes. The stablecoin extension matched after excluding fetch metadata. Fund results matched after excluding response-byte hashes, with identical normalized macro hash and estimates. Prespecified fund paths match the pre-repair output. The chain pull matched 19,408 transfers. The original archive also verified all 57 stablecoin source inputs. [Exact output comparisons](docs/RESULTS.md#reproduction)
- All 30 tests passed. Both figure commands validated plotted arrays, interval order, zero lines, copy length, contrast and text bounds. The [drafts](posts/DRAFTS.md#chart-review) include both exact export hashes and review sizes. The MIT license covers project code. The bundled fonts use OFL 1.1 and the federal extract follows Treasury’s terms. [Use and redistribution](docs/SOURCES.md#archive-and-redistribution)

## Pending owner decisions and source dates

- Review the exact [fund and stablecoin cards](posts/DRAFTS.md#chart-review). Visual approval and post publication are separate owner decisions.
- The keyless analysis covers two Ethereum classes. Extending it requires a decision on an authorized historical multichain provider and a new coverage assessment. [Provider probes](evidence/fund-coverage-probes.json)
- After DGS3MO, TreasuryDirect and the other macro sources publish through December 31, 2026, update `END` in `scripts/fund_snapshot.py` and pin any new FOMC decision dates. Use a fresh ignored directory and run `python -m scripts.fund_snapshot discover`, `python -m scripts.fund_snapshot macro`, and `python -m scripts.extend fund` with the corresponding directory and receipt. Refresh the follow-up receipt, fund card and reported results against the new cutoff.
- The author-baseline gate needs original instrument inputs and a verified impact implementation. The approximations and feasibility checks do not change that gate.

[Online project](https://github.com/RahilBhavan/tokenized-fund-bill-yields)
