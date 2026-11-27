# Partly done — stablecoin diagnostic complete

The published stablecoin baseline remains unverified. The project owner authorized publication of a sanitized GitHub repository and separately approved a noncausal approximation for tokenized funds and a formal asymmetry analysis. The original baseline gate remains closed. The project code uses the [MIT License](LICENSE).

## Verified

- The June 2026 BIS paper reports −0.71 bp on impact per $3.5 billion in five-trading-day stablecoin inflows. Public flow and yield summary statistics match the published precision. [Results](docs/RESULTS.md)
- The literal printed impact controls determine the outcome. The modified public fit is −0.53 bp, with a pointwise 95% interval of −1.24 to +0.18 bp. The stored output covers all horizons and includes the full pointwise evidence. [Method](docs/METHOD.md) · [Numerical output](evidence/stablecoin-results.json)
- Independent verification reran seven tests, matched 57 analysis-file checksums and reproduced the stored results byte for byte. Another review independently checked the IV estimates and HAC errors. The latest independent assessment recorded evidence and reproducibility gaps for the empirical slice. [Reproduction](README.md#run-it) · [Quality review](docs/QUALITY.md)
- The pre-publication rerun installed the pinned dependencies, passed all seven tests in a clean working copy and reproduced the stored JSON byte for byte using the archive. All 79 archived input and probe hashes matched their receipts. The live refetch did not complete verification. [Archive and redistribution](docs/SOURCES.md#archive-and-redistribution)
- Four source-linked text drafts were prepared. Social publication and outreach require separate authorization. [Drafts](posts/DRAFTS.md)

## Pending

- Verify the sanitized history before GitHub publication. Keep the original archive private. A fresh checkout supports tests and evidence inspection. Exact reproduction requires the frozen inputs. [Archive and redistribution](docs/SOURCES.md#archive-and-redistribution)
- Pre-specify the sign-split stablecoin tests, then pin the fund panel and compute power before fitting the fund model. Report response paths, uncertainty, weak identification and null findings. The 2026 subsample must end at an observed, pinned date. [Decisions](docs/DECISIONS.md)
- Prior review applies to the recorded stablecoin diagnostic. The empirical extension and README figure remain subject to review. [Quality review](docs/QUALITY.md)

Public repository: [tokenized-fund-bill-yields](https://github.com/RahilBhavan/tokenized-fund-bill-yields).
