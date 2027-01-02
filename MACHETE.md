# Machete · championship brief

Reviewed 2 January 2027. Build an original chess engine in Mach that can compete with Torch and Stockfish in the 2027 Computer Chess Championship. The online goal is 2900+ in each competitive Lichess format, with blitz first. The project grew out of Arena tournaments. Years of generated games taught us to test the quality and relevance of supervision before scaling a corpus.

## Current reference

The latest release is [0.7.4 · Titan II Riposte](https://github.com/NickDrohan/machete/releases/tag/v0.7.4). Start new work from [the exact tagged source](https://github.com/NickDrohan/machete/tree/efd4ca8bb96729cabb3c1d0f65bb42cb123bf80b) with the [D70 network](https://github.com/NickDrohan/machete/releases/download/v0.7.4/machete.nnue). The development branch can contain older engine code. Check the actual revision, binary and network before attributing results to a build. Confirm live state from current evidence.

**Decision** — the owner chose Riposte for release and rated blitz. Keep [RC3 with compact Direct16B](https://github.com/NickDrohan/machete/tree/33c6991d6bd08d9ffb21a2dd0fe8f2a71b71978e) as the independent control. The networks use the same search defaults. D70 scored 32 wins, 99 draws and 21 losses at 3+2 against RC3. The paired interval reaches equality. Replicate before claiming a strength gain. See [the decision record](DECISIONS.md).

**Search research · 1 January 2027.** Keep one live search. The blanket second-candidate split and a quiet-rook ray rule failed to generalize. Can inherited search state change a close decision often enough to matter at equal time? Read the [matched replays](DECISIONS.md#search-and-learning) and [94 indexed research reports](https://github.com/NickDrohan/machete/blob/dev/research/README.md) before choosing an experiment. Preserve full histories, reserve unseen opening groups and a second clock, and record actual controller, book, tablebase and thread settings.

**Research update · 2 January 2027.** All 94 indexed report sections were supplied in full to model-assisted reviews; primary-source claims were not comprehensively checked. The [research queue](research/night-2027-01-02-queue.md) and [source checks](research/night-2027-01-02-sources.md) distinguish verified facts from proposals. History-aware replays are diagnostic and do not establish an Elo effect. The Mac node-share trial stopped after 31 games with possible interference and no clean conclusion; the laptop block paused after losing AC. [Deferred SEE](research/lazy-see-2027-01-02.md) matched sampled traces but did not improve speed in two ARM screens. Confirm live status in the [overnight handoff](research/overnight-2027-01-02.md). Riposte remains the reference.

**Endgame correction · 2 January 2027.** Riposte's native Syzygy loader supports up to five pieces. A partial-DTZ fallback defect has an isolated [release-based candidate](https://github.com/NickDrohan/machete/tree/candidate/kpk-root-20270102), functionally tested on ARM and macOS x86-64. Its Linux x86-64 cross-build has not run on compatible hardware. It is not promoted; verify table paths, x86 behavior and clock results before deployment.

**Search correctness · 2 January 2027.** Isolated release-derived D70 tests reproduced a [quiescence stalemate defect](research/qsearch-stalemate-2027-01-02.md) and a separate [narrow-window full-search stalemate defect](research/full-search-stalemate-2027-01-02.md). The latter was independently reproduced with the transposition-table probe bypassed. Targeted fixes are under investigation; their general correctness, cost and playing impact are not established. The [quiet-check reduction pilot](research/quiet-check-pilot-2027-01-02.md) was inconclusive. Keep Riposte as the reference until a candidate is validated.

## Working agreement

Check [prior decisions](DECISIONS.md) and work already in flight. Name the research idea, its source, the closest previous test and what remains unresolved. State the control, the changed mechanism, the budget and the result that would change our mind. Keep the engine original. Use rival games to find questions and judge alternatives independently. Test the exported network on a clock.

For new position scoring, require at least 150,000 actual nodes per accepted search. Record completed depth in plies separately. Avoid adjacent training positions. Track how often features recur as well as how many appear. Wider spacing increased coverage in a small readout experiment without showing a playing gain. Compare judge panels with a single deeper search at comparable cost.

**RabbitPC is reserved until the owner releases it.** Use it only for light administration and copying artifacts. Keep matches, benchmarks, engine searches, data preparation and training off it even when the bot is idle or offline. Leave the bot, automation holds and existing work alone. Include these limits and the assigned host in every agent handoff. Verify the execution host before starting a job. A local shell can still be on RabbitPC.

Respect active jobs and current resource limits. This document grants no permission to spend, deploy or interrupt work. Replace outdated facts here and update the relevant decision when evidence changes. Keep raw logs and private artifacts in the experiment archive. Update these two files through Git on `dev`.
