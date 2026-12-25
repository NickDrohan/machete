# Titan II first offline collection

December 24–25, 2026. Isolated research branch from e173527. No bot changes.

| Worker | Starts | Games | Checkmates | Draws | Reviewed decisions | Accepted pairs | Reserved |
|---|---|---:|---:|---:|---:|---:|---:|
| Intel Mac | 37200–37799 | 600 | 250 | 350 | 1250 | 10 | 1 |
| Windows laptop | 37800–38399 | 600 | 233 | 367 | 1165 | 10 | 1 |

Official 0.7.1 played both colors at 16k nodes. The totals were 283 White wins, 200 Black wins and 717 draws. Across the new sample, prior 384-game sample and its 80 match starts, all 1664 normalized starting positions were distinct. This audit does not exclude all historical training transpositions.

Deeper search repeated the move in 1043 of 2415 trials. Of the 20 accepted pairs, 18 are for training. In game 37213 at zero-based ply 19, Black played e7b4. Fresh 128k child searches scored it −309 cp and g5g6 +55 cp from Black's perspective. These estimates require further independent testing. The trial selector can miss earlier mistakes when larger score changes occur after the position is already lost.

Mach 8.24.3 on the Intel Mac passed 107 tests. At 20k nodes the widened initialization matched the parent on best move, reported nodes, depth and score in 36 searches. The checks did not compare every internal node. The laptop tested an optimizer restart at width 128 and the full 4096-wide export in streaming chunks. There is no strength claim for the expanded network.

| Artifact | SHA256 |
|---|---|
| Parent | dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328 |
| Expanded 1,610,752,064-byte initialization | eb4b54e790b05a06bb9df704010cab71f0c51614f9cdf759f798e32177ceef27 |
| Intel Mac research executable | 7f99af86ccde1532bcd4f779cb8615f3b58817bce0086f60102e1a7ab3dc6243 |
