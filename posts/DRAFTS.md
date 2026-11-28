# X drafts

**November 27, 2026 correction.** The revised BUIDL draft and card include reserve shares held in redemption custody until burn. [Correction details](../docs/RESULTS.md#november-27-2026-settlement-correction)

Prepared for owner review. Each draft stands on its own and links to the matching evidence.

## The stablecoin benchmark

The public stablecoin IV puts the 3-month yield dip at 3.5 bp after 10 weekdays for a $3.5B inflow. The BIS benchmark is about 4 bp. The public simultaneous band spans zero across the path.

[Results and chart](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#stablecoin-paths-and-asymmetry)

Attach [The yield dip is uncertain](../evidence/stablecoin-yield-response.png).

**Alt text**

The 3-month yield estimate per $3.5B of stablecoin flow is about −3.5 bp at day 10. The simultaneous 95% interval spans zero at every horizon from impact through day 40. The diamond marks the modified impact controls.

## 2026 BUIDL outflows still preceded higher bill yields after removing mapped reserves

Through Nov. 24, 2026, a $100M Ethereum BUIDL outflow was associated with 5.97 bp higher 3-month yields after 10 weekdays [3.87, 8.07]. After removing mapped stablecoin reserves, it was still 4.88 bp [1.85, 7.90]. Both intervals are pointwise 95%. The adjusted estimate rests on one late-August episode of about $100M–$120M in outflows: leaving August out gives 6.35 bp [−6.12, 18.81], which includes zero. In the full sample the adjusted estimate is −0.07 bp [−0.34, 0.20], but only because one $1.8B transfer into Anchorage in October 2025 counts as an outflow; without that month it is +1.56 bp [0.10, 3.01].

[2026 estimates](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#sign-asymmetry-test)

Attach [2026 BUIDL outflows preceded higher bill yields](../evidence/fund-yield-response.png).

**Alt text**

Day-10 conditional 3-month yield estimates per $100M of Ethereum BUIDL flow. In the full sample, gross inflows and outflows correspond to +0.72 and +0.66 bp, and reserve-adjusted outflows to −0.07 bp. That adjusted value depends on one October 2025 transfer into Anchorage, and without that month it is +1.56 bp. In 2026 through November 24, gross outflows correspond to +5.97 bp [3.87, 8.07] and reserve-adjusted outflows to +4.88 bp [1.85, 7.90]. Whiskers show pointwise 95% intervals.

## What the stablecoin instrument identifies

The outflow side of the public stablecoin IV is weak. Its day-10 first-stage F is 2.64, and the weak-IV confidence region is unbounded in that direction. The data leave the structural outflow response unresolved.

[Stablecoin asymmetry](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#approximate-stablecoin-sign-test)

## How much of the market is visible

The two observed Ethereum BUIDL contracts held $1.27B on May 4, 2026. That's about 8% of the $15.6B universe measured in NBER WP 35412. The yield estimates cover that Ethereum slice.

[Coverage and denominators](https://github.com/RahilBhavan/tokenized-fund-bill-yields/blob/main/docs/RESULTS.md#coverage)

## Chart review

Both 1200 × 675 cards use Proofline 1.0.0. Each card has 20 words, excluding numeric axis ticks. Each exact export was checked at full size, 400 px in color and 342 px in grayscale. The script verifies chart coordinates against JSON, interval order, zero line, layout, font hashes and 13.20:1 text contrast. The render check uses the mark shapes and line styles as well as tone. Exact visual approval belongs to the owner.

| Card | SHA-256 |
| --- | --- |
| [Fund](../evidence/fund-yield-response.png) | `c1074338576d7b3d8a5be2c8873d3e568017a63d8a69d46f6e18e778454e479f` |
| [Stablecoin](../evidence/stablecoin-yield-response.png) | `0cd3bfb5c2de017c110265e56feebb3ead3d990a0aed1f8b7c0165921e0bd3a4` |
