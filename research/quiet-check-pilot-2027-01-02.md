# Quiet-check LMR credit: exploratory Pi screen

**Decision: retain Riposte.** A small, single-thread clock screen did not establish a benefit from giving late quiet checks one ply less reduction. The experimental option remains off by default and has not been promoted or deployed. Eight opening groups are too few for a playing-strength conclusion.

## Mechanism

Released Machete 0.7.4 Riposte identifies a quiet checking move as tactical for shallow move pruning, but its late-move reduction (LMR) definition of a quiet move excludes captures and promotions without excluding checks. Eligible late quiet checks can therefore be searched at reduced depth. A reduced null-window fail-low does not trigger the full-depth retry. This is a search behavior, not evidence by itself of a missed tactic.

The candidate returns **one ply after both existing LMR clamps** when the clamped reduction is positive, the move gives check, the node has a non-PV window, and the current depth is 4 through 8. It operates inside the existing LMR gate: the parent is not in check, the move is a legal non-capture and non-promotion, and more than three legal moves have been searched. The checking child already receives the release engine's check extension, so the credit can add substantial work. When a reduction changes from one to zero, the search follows a different re-search path; the change cannot be described as depth allocation alone.

The tagged release's source comments describe an earlier **combined, blanket exemption for checks and killers**: it cost approximately 41% more nodes and scored −43 ± 40 Elo over 300 games in that historical test. That test does not isolate this narrower credit, and it is a reason for caution rather than a forecast. [Released search source](https://github.com/NickDrohan/machete/blob/efd4ca8bb96729cabb3c1d0f65bb42cb123bf80b/src/search.mach).

## Tests and results

The release-derived candidate passed fixed-node baseline/off/trace parity checks on 12 cold and warm selected positions, frozen D70 load and direct-evaluation checks, and a 20-case one-/four-thread option-toggle and stop protocol smoke. Separate tests covered direct and discovered checks, castling checks, captures, underpromotions and counter-check evasions. Those tests validate selected behavior, not race freedom or every possible search tree.

In a predeclared fixed-depth-8 cost screen on 12 selected fixtures, including synthetic positions, candidate-on used **6.25% more nodes geometrically** than candidate-off. Both arms had the candidate's telemetry enabled, and each fixture was measured once; the fixtures are not independent games. Individual node ratios ranged from about 0.775 to 1.910. This is a small fixed-depth work screen, not an equal-time speed or strength measurement.

The clock pilot used Raspberry Pi 2, one thread, 32 MiB hash, frozen D70, and 20+0.20. The experimental binary with the option on and the **same binary with it off** each played frozen Riposte with both colors from the same eight full-history opening groups. Ponder, repertoire, variety, contempt and tablebases were off. All 32 scheduled games finished; there were no flags or capped games.

| Arm vs frozen Riposte | Wins | Draws | Losses | Score |
| --- | ---: | ---: | ---: | ---: |
| Credit on | 5 | 7 | 4 | 8.5/16 |
| Identical-code credit off | 6 | 7 | 3 | 9.5/16 |

Across the eight groups, color-pair scores for credit on were `[0.50, 0.25, 0.75, 0.75, 0.50, 0.50, 0.50, 0.50]`; for credit off they were `[0.50, 0.50, 0.50, 0.75, 0.75, 0.50, 0.75, 0.50]`. The paired mean difference was **−6.25 percentage points**. This descriptive difference is not an Elo estimate or proof of regression.

Both arms used a symmetric **always-claim** controller: before search, it exercised any available threefold or fifty-move claim, including one by an intended legal move; mandatory outcomes took precedence. This artificial policy may preempt a winning continuation and does not represent the engines' own decisions or Lichess adjudication. Fourteen games ended in intended-move threefold claims. An independent full-history replay verified a legal claiming move for each, every earlier claim/outcome boundary, move legality, the schedule and completed-move clocks.

Completed-move go-to-bestmove wall time averaged approximately 0.537 seconds for both experimental and reference engines in credit-on games. In credit-off games it averaged approximately 0.499 seconds for the experimental binary and 0.502 seconds for the reference. They searched different positions, so these figures are not a controlled throughput comparison. The Pi's historical soft-temperature flag was set, but spot checks did not report an active low-bit throttle. Its wall clock ran about 53 seconds ahead of the coordinating host in a prelaunch check; the match's elapsed duration used a monotonic clock.

The eight opening groups and their first-16-ply four-field FENs were excluded from the Mac, laptop and three previous queen-regime pilots; groups were also excluded from the LazySEE speed sample. Wider historical match and training overlap was not excluded. The match used the same research corpus and frozen engine/network as earlier work. One-thread ARM results do not establish behavior on target hardware, at longer clocks or against independent opponents.

Completed records were copied off Pi during play, with transfer windows logged. Because individual game-completion timestamps were not recorded, the exact games that overlapped copying cannot be determined; contention is an unresolved confound. No inference is made from the point estimate, and no candidate is promoted.

## Reproducibility identifiers

- Released source revision: `efd4ca8bb96729cabb3c1d0f65bb42cb123bf80b`; tagged search-file Git blob `48a49e9fc4e10a93c3dded908a548c386ca1862e`.
- Frozen D70 network SHA-256: `a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63`.
- Pi release binary SHA-256: `ce965c43c0babf5e1219eea0109881ed87a90fc8286016bd6b582ccf8030ed44`; experimental binary: `5cdf1104eb84cbc116d15b88804e2f04086322c046ffb557f87e9acfb514bb49`.
- Frozen match plan: `8bc6f0fa5225e1e3d8c55507b88c341b65158c1d8912e00eaa55931bbb675832`; completed PGN: `14c5c45b7e76fe5bfd6223d0659ee8e913637f560ae2b933061c640666687f7d`; completed JSONL: `9a5d7d0d976c6e3903eae5a75bc800f32565d1133d19efff3f7017bc907a4ce5`.
- Independent replay report: `6e93eaf3b22cceead530d2537e59aef2cf0198e5dc841ccc9750ae206e45e760`; prelaunch build evidence archive: `257eeff9aa3bbbc916a8241e41feef74d80678b5498eec4b4b62d18059a37460`.

The underlying artifacts are retained privately; hashes identify them and do not imply public availability.

