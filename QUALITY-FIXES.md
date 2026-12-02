# Quality round 8 fixes

Addressed all agent-owned gaps from the round-7 `QUALITY.json` review (`reviewed_head`: `8509ee05cec423e43c94aac6f9b3a716e72c173a`). No published numbers or `QUALITY.json` scores were changed.

| Gap | Dimension | Owner | Commit | Summary |
| --- | --- | --- | --- | --- |
| 1 | answer | agent | `5b85f97` | Rewrote sentences 2–3 of the README lede to foreground why the data cannot tell (outflows precede ~+1.5 bp per $100M under the rule-based reserve adjustment, but inflows preceded higher yields too), leaving the -0.07 bp Anchorage artefact and 1-of-33 count in Results and `docs/RESULTS.md`. |
| 2 | post_kit | agent | `5b85f97` | Simplified Draft 2 in `posts/DRAFTS.md` to match the card title and carry the gross 5.97 bp per $100M claim (survives every single-month deletion) plus one sentence noting that the reserve-adjusted estimate depends on late August, dropping the 95% intervals (kept in `docs/RESULTS.md`). |
| 3 | code | agent | `5b85f97` | Added `tests/test_round7.py` covering `figure.py` word limit (21 words), low contrast (< 4.5), clipped fund interval bounds; `snapshot.py` HTTP status != 200; `fund_snapshot.py` exact UTC-day cutoff boundary; `projections.py` HAC df boundary; `leave_out.py` both top counterparty lines; and clean-clone `same_day_wallet_subtraction`. Added all 8 as group `r7` in `scripts/mutation_probe.py` (44/44 killed). |
| 4 | documentation | agent | `5b85f97` | Fixed `leave_out.deletion_counts` docstring to match its 3-tuple return value, and added the missing "and" in `docs/RESULTS.md` ("the fixed-b width and the October 2025 leave-out summary"). |

Non-agent gaps skipped:
- `usefulness` (owner: `rahil`): deciding whether to authorize a keyed multichain historical source or accept Ethereum BUIDL scope as final.
- `completeness` (owner: `time`): full calendar-2026 subsample awaits post-December 31, 2026 data finalization.
- `post_kit` (owner: `rahil`): visual approval of both cards (`c1074338...`, `0cd3bfb5...`) and publishing authorization belong to Rahil.
