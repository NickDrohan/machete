# Machete overnight research, 2 January 2027

Read the current [brief](../MACHETE.md) and [decisions](../DECISIONS.md). The released reference remains Riposte 0.7.4 at `efd4ca8bb96729cabb3c1d0f65bb42cb123bf80b` with D70 SHA-256 `a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63`. Do not infer promotion or live state from this handoff.

## Research

All 94 indexed report sections were supplied in full to model-assisted reviews; primary-source claims were not comprehensively checked. The [historical index triage](overnight-2027-01-02-inventory.md), [prioritized queue](night-2027-01-02-queue.md) and [primary-source checks](night-2027-01-02-sources.md) distinguish verified facts from hypotheses. The full-text worker outputs remain in the private archive. Their source claims and implementation suggestions require independent verification.

Riposte's full-history and FEN-only searches were compared on selected draw-claim positions and an exploratory 1,000-group sample from previously used games. In 212 selected pairs meeting the completed-node floor, two full-history choices and 70 FEN-only choices enabled an opponent claim. In 887 qualifying pairs from the broader sample, the best move differed 17 times. These are claim opportunities, not proven mistakes or Elo results.

A trace-only interrupted-iteration build passed 16 fixed-node comparisons on eight histories. Across 80 selected positions at 150k and 300k requested nodes, different alpha-raising candidates appeared in two and one cases respectively. Reduced searches, bounds and intermediate alpha changes limit interpretation. Three deeper checks with Riposte and Stockfish gave mixed results. No move-substitution rule is justified by this screen.

[Deferred capture SEE](lazy-see-2027-01-02.md) passed sampled parity but did not improve Pi 2 speed in two fixed-node screens. The separate [queen-regime correction-history experiment](queen-correction-2027-01-02.md) did not establish a gain in three small screens; its longer four-pair screen and placebo both scored 0/6/2 under an always-claim policy. Retain the baseline. Confirm current host state.

## Node-share clock trials

The Mac 3+2 node-share trial compared plus, minus and instrumented placebo arms against frozen Riposte on shared swapped-color openings. It stopped under the load guard after 31 completed games; the interrupted game was excluded. Independent replay checked schedule, opening histories, moves, completed-move clocks and automatic outcomes. All five complete opening groups had observed or conservatively mapped load interference. Eighteen games had an optional draw-claim opportunity, which the harness did not exercise. There is no clean sensitivity group and no strength conclusion.

The laptop block used disjoint opening groups, the same arms and clocks. It lost AC after 19 completed games; the unfinished game was excluded. The completed snapshot was independently checked. A fail-closed recovery watcher retains the original deadline. If a new run starts, its active watchdog treats an unavailable battery sensor as permissible, so sensor loss needs separate attention. Confirm live status rather than assuming restart. Raw games and harness artifacts remain in the private archive.

## Endgames

Riposte's native Syzygy loader enumerates at most five pieces. Loading unrelated DTZ tables can suppress its K+P fallback when the actual root probe fails. A [release-based K+P fix](https://github.com/NickDrohan/machete/tree/candidate/kpk-root-20270102) passed D70, UCI and tablebase functional checks on ARM and macOS x86-64. Its separately cross-built Linux x86-64 binary has not run on Linux. No speed or Elo gain is established.

Keep RabbitPC for light administration and copying. Do not change the live bot or existing jobs. Any candidate still needs appropriate target-host validation and on-clock comparison before deployment.
