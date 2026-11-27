# Can tokenized fund flows move T-bill yields?

Use Ahmed and Aldasoro’s BIS Working Paper 1270 as a starting point. First evaluate the published stablecoin baseline with its granular instrument and local projections. Then use an explicitly approximate public-data design to study daily tokenized Treasury and money market fund flows against 3-month Treasury yields, including a 2026 subsample and a formal outflow-asymmetry test. Report estimates, uncertainty, weak identification and null findings.

## Scope and authority

- The published-baseline gate stays closed. The author inputs and actual impact coding remain unverified. The approved approximate extension is a separate analysis of conditional associations. See [Decisions](docs/DECISIONS.md).
- The project owner authorized publication of the sanitized project on GitHub after the pre-publication checks. Repository preparation and external publication are separate steps.
- Use public sources and authorized, keyless, read-only chain queries. Any separately supplied research data remains read-only. Keep credentials, raw source responses and local workflow details outside the public tree.
- Outreach, social posting or scheduling, onchain transactions, paid services or credentials, and recurring jobs require separate authorization. This research scope grants none of those permissions.

## Research and review

1. Fix the sample, normalization and passing rule before the baseline run. Document a closed gate in [Results](docs/RESULTS.md).
2. Specify the approximate asymmetry and fund-flow tests before estimation. Pin source URLs, response hashes, dates and any contract blocks. Report coverage and power, including what the intervals can support.
3. Distinguish issuer statements, offering terms, arithmetic, onchain observations and interpretation. Verify source claims against primary material.
4. Independently rerun the final estimates and obtain a review from a different model family. Allow one repair round per review of the finished result.

## Project records

The [README](README.md) gives the answer and reproduction commands. The [documentation index](docs/README.md) links to the source, method, result, decision and review records. [State](STATE.md) records the next action, [handoff](HANDOFF.md) records what was verified, and [drafts](posts/DRAFTS.md) preserve text for owner review.
