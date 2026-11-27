# X drafts

Text drafts for owner review. The approximate extension and formal asymmetry tests are pending.

## The open question

Whether tokenized Treasury fund flows move T-bill yields is still open. The stablecoin replication gate closed because we couldn’t reconstruct the published instrument and full controls. Fund-flow estimates and outflow-asymmetry tests are pending.

Source notes. Missing baseline inputs and the scope of the test that stopped. [Results](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#stablecoin-replication-kill-test)

## What matched

The stablecoin replication gate remains closed. Public data matched the paper’s five-day stablecoin flow mean ($0.88B) and standard deviation ($1.74B) at reported precision. The published instrument and some controls remained unavailable.

Source notes. The five-day window, mean and standard deviation refer to the stablecoin flow series. The matches are rounded to the published precision. [Public inputs](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#what-the-public-inputs-reproduce) · [Gate outcome](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#stablecoin-replication-kill-test)

## The impact estimate

Tokenized Treasury fund effects remain unestimated. In a modified stablecoin model, a $3.5B five-day inflow implied a −0.53 bp move in the 3-month yield. The 95% interval spanned −1.24 to +0.18 bp. The published instrument and full controls remain unavailable.

Source notes. The tenor, impact response and inflow size refer to the public sensitivity that omits the contemporaneous yield change. The inflow is measured over five trading days in the published benchmark and the public reconstruction uses weekdays. [Impact sensitivity](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#impact-identity-and-public-estimates) · [Gate outcome and benchmark](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#stablecoin-replication-kill-test)

## The impact controls

The stablecoin replication gate closed, leaving the tokenized-fund question open. Taken literally, the paper’s impact controls already pin down the yield change the model uses as its outcome. How the authors coded those controls remains unknown.

Source notes. The identity applies to the printed timing at impact. The study’s actual control coding remains unknown. [Impact identity](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#impact-identity-and-public-estimates) · [Gate outcome](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#stablecoin-replication-kill-test)
