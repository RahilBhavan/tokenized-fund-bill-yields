# X drafts

**Correction pending.** A mapped reserve sent shares for redemption one day before the issuer burned them. Same-day wallet subtraction misclassified the intervening balance. The 2026 reserve-adjusted estimates, chart and draft are under correction. [Final review](../docs/QUALITY.md).

Prepared for owner review. Each draft stands on its own and links to the matching evidence.

## The stablecoin benchmark

The public stablecoin IV puts the 3-month yield dip at 3.5 bp after 10 weekdays for a $3.5B inflow. The BIS benchmark is about 4 bp. The public simultaneous band spans zero across the path.

[Results and chart](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#stablecoin-paths-and-asymmetry)

Attach [The yield dip is uncertain](../evidence/stablecoin-yield-response.png).

**Alt text**

The 3-month yield estimate per $3.5B of stablecoin flow is about −3.5 bp at day 10. The simultaneous 95% interval spans zero at every horizon from impact through day 40. The diamond marks the modified impact controls.

## What reserve adjustment changes

In 2026 through Nov. 24, the day-10 yield estimate per $100M Ethereum BUIDL net burn was +5.97 bp [3.87, 8.07] gross and +2.84 bp [−0.09, 5.77] after subtracting mapped reserves. Both intervals are pointwise 95%.

[2026 estimates](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#sign-asymmetry-test)

Attach [Yields after BUIDL flows](../evidence/fund-yield-response.png).

**Alt text**

Day-10 3-month yield estimates per $1B of Ethereum BUIDL flow, with pointwise 95% intervals. In the full sample, gross inflows and outflows correspond to +7.18 and +6.57 bp. In the 2026 sample through November, gross outflows correspond to +59.67 bp [38.66, 80.68] and reserve-adjusted outflows to +28.42 bp [−0.88, 57.73]. These are conditional associations expressed per $1B.

## What the stablecoin instrument identifies

The outflow side of the public stablecoin IV is weak. Its day-10 first-stage F is 2.64, and the weak-IV confidence region is unbounded in that direction. The data leave the structural outflow response unresolved.

[Stablecoin asymmetry](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#approximate-stablecoin-sign-test)

## How much of the market is visible

The two observed Ethereum BUIDL contracts held $1.27B on May 4, 2026. That's about 8% of the $15.6B universe measured in NBER WP 35412. The yield estimates cover that Ethereum slice.

[Coverage and denominators](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#coverage)

## Chart review

Both 1200 × 675 cards use Proofline 1.0.0. The fund card has 19 words and the stablecoin card has 20, excluding numeric axis ticks. Each exact export was checked at full size, 400 px in color and 342 px in grayscale. The script verifies chart coordinates against JSON, interval order, zero line, layout, font hashes and 13.20:1 text contrast. The render check uses the mark shapes and line styles as well as tone. Exact visual approval belongs to the owner.

| Card | SHA-256 |
| --- | --- |
| [Fund](../evidence/fund-yield-response.png) | `cf1addeed76a1ac1ae908faf8f525a5c316e679cf672ad2e583856ee37791c65` |
| [Stablecoin](../evidence/stablecoin-yield-response.png) | `0cd3bfb5c2de017c110265e56feebb3ead3d990a0aed1f8b7c0165921e0bd3a4` |
