# Machete overnight research, 2 January 2027

Status on 2 January 2027, with experiments in progress. Read the current project brief and decisions before continuing. This handoff records an experiment in progress, not a release recommendation.

## Objective and boundaries

Find a stronger original Mach engine, with Blitz as the immediate target. Keep RabbitPC to administration and copying. Preserve the live bot and existing jobs. The released control is Riposte 0.7.4 at efd4ca8bb96729cabb3c1d0f65bb42cb123bf80b with D70 SHA-256 a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63. Follow the verified context packet and protect full game histories, unseen opening groups and an independent clock.

## Research queue

AGY and three Helium workers mapped all 94 indexed research IDs to the evidence in dev 9a3cc190. This is triage based on the index and brief. A report whose complete evidence was not inspected remains unknown. The historical index-only [94-report triage inventory](overnight-2027-01-02-inventory.md), [prioritized experiment queue](night-2027-01-02-queue.md) and [primary-source checks](night-2027-01-02-sources.md) are included on this branch. The 94 full-text worker outputs are archived locally and have not been published. Do not equate research claims with Machete results.

## Repetition diagnosis

On 240 archived positions selected for alternative-move claim opportunities, 212 paired searches reached at least 150,000 nodes in their last completed iterations. Full-history Riposte chose moves that enabled an opponent draw claim in two, and identical FEN-only searches did so in 70. These were selected cases. A draw claim can be beneficial for the opponent and can also save an inferior position.

A second exploratory sample drew one post-book Torch decision per group across 1,000 archived opening groups. The same archive was previously used, and six selected decisions overlap the first test. Of 887 pairs meeting the completed-node floor, moves differed 17 times. Full-history moves permitted a claim in three cases and FEN-only moves in five. Among 243 qualifying positions with a zero halfmove clock and no en passant square, there were no move differences. Both tests used a single thread, 32 MiB hash, 300,000 requested nodes and zero variety, repertoire and contempt. These results diagnose history sensitivity and do not prove strength or a defect. The full local evidence is in the private experiment archive.

## Running node-share pilot

A Mac trial started at 02:01:27 UTC. The three candidate arms adjust soft time based on completed-iteration main-thread node share, use the opposite adjustment, or provide instrumented no-op control. All face the frozen released reference with one thread, 32 MiB, no pondering and 3+2 clocks. Thirty opening groups are shared and interleaved; first six pairs per arm test plumbing. The process-specific guard stops at the recorded deadline or sustained competing load. Results are copied to the private experiment archive. Complete games only count.

Instrumentation passed 108 Mach tests and 24 fixed-node comparisons. Its binary SHA-256 is 0704f9516ed794d7b62040776c62937d93ff343c7e62245456c89cd312ad5eb7. Only main-thread nodes are attributed. Aborted iterations and helpers are excluded. Aspiration-pass totals attribute work to the final completed iteration's best move. Overflow invalidates the measurement. Trace telemetry and a no-op placebo must be evaluated before drawing strength or performance conclusions.

Claude proposed preserving candidates from an interrupted root iteration. Claude and AGY identified unsafe assumptions about reduced searches, scout bounds and aspiration retries. Keep it trace-only until those cases are measured. A separate quiescence TT-bound proposal also needs semantic and concurrency review before play tests.


## Additional work in progress

A trace-only interrupted-iteration build passed 16 fixed-node comparisons across eight full histories on the laptop. Trace output is too heavy for a fair clock test. On 80 selected positions at 150k and 300k requested nodes, different completed alpha-raising candidates appeared in 2 and 1 cases respectively. All three had a previous-best result in the same aspiration attempt, but reductions, bounds and an intervening alpha raise limit interpretation. Frozen Riposte's challenger-minus-previous evaluations were +27/+43/−16 centipawns at 1M requested nodes and +13/−4/−12 at 4M requested nodes. Completed-depth nodes varied, and the same-engine checks do not establish a playing gain.

The Mac trial completed and independently replayed its first placebo game. One game has no strength interpretation. The runner continues after the 36-game pilot boundary without waiting for its ten-minute audit; report pilot and continuation separately. The first game's completed-iteration main-thread winner share averaged 83.7%, above the trial's fixed 60% pivot, so time usage may differ systematically by arm. Analyze actual clock use and flags alongside results.

Windows node-share variants passed initial fixed-node parity and protocol smokes against frozen Riposte and are in a separate laptop match block. Thirty groups have been reserved disjoint by group ID and four-field FEN from the Mac block and two earlier lists. Other historical overlap remains possible. The model-assisted full-text review is complete, with citations and source-fragment hashes recorded separately. Primary-source verification remains incomplete. Model-generated research suggestions remain hypotheses until their sources and implementation are checked.


## Laptop block and search follow-up

The separate laptop 3+2 block has a process-specific hard stop. Its watchdog checks Steam and AC power and its copier saves completed artifacts to E. It uses the same three arms, 30 different reserved opening groups and a six-pair-per-arm pilot gate. Report laptop and Mac results separately. Windows builds passed 16 fixed-node parity cases per arm and basic ponder/short-clock protocol smokes. The first complete color-swapped placebo pair finished as two draws. Both PGNs and recovered checksums were verified. No playing-strength conclusion follows.

AGY and Helium are examining a separate default-off idea to defer non-promotion capture SEE after a dominant, eligible TT move, while retaining all original quiet scores and the first selection swap. Verify exact rank dominance, restored board state, excluded/root-filtered/illegal move handling, ties and special moves before any strength or speed claim. The previously rejected staged-generation prototype was not equivalent because it rescored siblings after search changed history. The isolated Pi 2 variants completed D70 parity and two clean speed screens. Neither screen improved over baseline. See [the result](lazy-see-2027-01-02.md); the x86 effect remains unmeasured. Preserve the existing auditor and do not run throughput measurements alongside it.

## Current operational notes

The Mac's four completed games, one placebo pair and one minus pair, were recovered and replayed. The second minus game overlapped a 20-second FSEvents CPU spike and may be timing-contaminated. A plus-arm swapped-color game also overlapped a short UserEventAgent spike around 03:06:50 UTC. Flag both in sensitivity analysis. The Mac runner begins the continuation automatically after the 36-game pilot rather than waiting for its audit. Its orphan watcher only acts on children whose PID, process birth time, executable, full command and parent match; a child spawned and orphaned entirely between watcher polls could be missed. A separate model-assisted full-text pass covers all 94 research reports. The reviewed queue and primary-source checks are linked above, while raw outputs remain in the local E archive.

## Subsequent validation

The Mac node-share trial stopped after 31 completed games under its load guard. The interrupted game was excluded. Independent replay checked the schedule, opening histories, moves, completed-move clocks and automatic outcomes. Eighteen games contained optional draw-claim opportunities and all five complete opening groups had observed or conservatively mapped load interference. No clean sensitivity group remained. The laptop lost AC after 19 complete games. The original cutoff and fail-closed recovery watcher remain in force; check live state rather than assuming a restart.

The release-based [K+P fix](https://github.com/NickDrohan/machete/tree/candidate/kpk-root-20270102) passed D70, UCI and tablebase functional checks on ARM and macOS x86-64. Linux x86-64 was cross-built but has not been executed. No speed or Elo claim follows. The native Syzygy loader enumerates at most five pieces.
