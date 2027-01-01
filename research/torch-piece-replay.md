# What fitting every Torch move taught us

1 January 2027 · Offline study of physical piece values · Astra

The owner proposed that every piece report a value and that White maximize the sum of White reports minus the sum of Black reports. Black minimizes that difference. We used the [per-piece evaluation](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-piece-agents) and [geometric ray](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-geometric-rays) reports as starting points. The earlier quiet-rook extension changed one search decision rule. Here we compared the scores of all legal successors.

## What counts as success

We replayed 3,290 archived standard Torch–Stockfish games from seven CCC 25 and 26 events. After excluding 26,320 prescribed Torch book moves, 268,843 Torch decisions produced 7,433,312 legal candidates. This includes 2,794 forced decisions. Only the index of Torch’s played move supplied the target. We did not train on annotations or game results. Matching a choice does not determine a centipawn score or the true value of any one piece.

Each starting square has a separate parameter bank. A piece keeps its identity through castling and promotion. A promoted pawn takes its new role. Captured pieces contribute zero. The formula sees the successor board, physical origins, side, castling rights, legal en passant square and halfmove clock. It does not see the game ID, round, remaining thinking time or candidate order.

## How close can a deterministic score get?

In one identical move history, Torch played 13...Qd7 in CCC 25 Rapid Finals round 68 and 13...e6 in CCC 26 Rapid Finals round 2. The conflict persists with all 32 identities. Other conflicts arise when different roots reach the same pair of successor states.

We represented each preference as an inequality between successor scores. The graph contains 36 cycles of two states each. Opposite inequalities force equal scores if Torch must always be maximal. Those cycles affect 74 decisions. A separate solver verified both limits for this state definition.

| Objective | Unique first with alternatives | Tied first | Misses | Forced |
|---|---:|---:|---:|---:|
| Maximize the number of unique firsts | 266,013 | 0 | 36 | 2,794 |
| Put every played move at the maximum | 265,975 | 74 | 0 | 2,794 |

## Fitting the archive

The first exact replay used explicit board corrections. A second approach learned integer coefficients directly. Each piece reads a fixed 32-square subset for its origin and current square, plus both kings. It encodes the roles and origins of visible occupants and the rule state into one of 2²⁰ parameters in its own bank. We raised the played move over the highest-scoring rival and enforced equality on the known cycles. After reloading, this model independently reproduced the second row with 20,573,672 nonzero coefficients. Adding geometry and tactical reply features before fitting the residual also reproduced it, with 6,760,503 active residual coefficients.

These large tables can memorize the corpus through local patterns. Perfect replay establishes that the constraints can be satisfied. It gives no evidence of a playing gain.

## Does it transfer?

We separated 2,322 training games, 468 development games and the 500-game CCC 26 Rapid final. We excluded overlapping opening groups, book sequences and normalized root positions from the final comparison. After removing forced choices, 37,559 decisions in 242 groups remained. These results are exploratory because we had seen aggregate Rapid results before trying the later variants.

| Frozen variant | Unique first | Share |
|---|---:|---:|
| Physical piece geometry | 11,223 | 29.88% |
| Geometry plus tactical replies | 11,653 | 31.03% |
| Tactical replies plus fitted local terms | 11,551 | 30.75% |

Tactical features count reply checks, captures, forks, promotions and escapes. They gained 1,045 matches and lost 615 relative to geometry. The net gain was 1.14 percentage points, with a 95% paired bootstrap interval of +0.92 to +1.38 across opening groups. The added integer fit lost 0.27 points against the tactical model, with an interval of −0.44 to −0.10. On the original 38,883 nonforced Rapid decisions the local-only fit trained on the training split ranked just 1,996 uniquely first.

**Decision.** Keep the exact fit as a diagnostic. The tactical reply features merit independent testing. A new result would need fresh games, a comparison with the search’s existing tactical work, a measured cost and paired clock tests before any change to play. No engine, live bot or released network changed.
