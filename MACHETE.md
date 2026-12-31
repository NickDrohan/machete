# Machete · championship brief

Reviewed 31 December 2026. Build an original chess engine in Mach that can compete with Torch and Stockfish in the 2027 Computer Chess Championship. The online goal is 2900+ in each competitive Lichess format, with blitz first. The project grew out of Arena tournaments. Years of generated games taught us to test the quality and relevance of supervision before scaling a corpus.

## Current reference

The published release verified for this review is [v0.7.3](https://github.com/NickDrohan/machete/tree/v0.7.3). The offline research baseline is **[0.7.4 RC3](https://github.com/NickDrohan/machete/tree/33c6991d6bd08d9ffb21a2dd0fe8f2a71b71978e)**, with RC1 search and compact Titan II Direct16B. Use branch `release/0.7.4-rc.3` for the [playable ZIP, hashes and build instructions](https://github.com/NickDrohan/machete/tree/33c6991d6bd08d9ffb21a2dd0fe8f2a71b71978e/release/0.7.4-rc.3). The development branch may contain older engine code. Check the actual revision, binary and network before attributing a result to a build. A research label does not identify the running bot.

**Decision** — retain RC3 as the reference. D70 led the 31 December network sweep. In fresh 3+2 games against RC3 it scored 32 wins, 99 draws and 21 losses. The paired 95% interval reaches equality. Replicate on unseen openings before promotion. Keep the release, controller and search defaults unchanged. See [the decision record](DECISIONS.md).

**Next question** — can Machete recognize when a promising alternative needs a wider search after a change of principal move? Use new games, preserve full history and compare the alternatives at equal total time. The archived cases are for diagnosis. Reserve an independent clock test before tuning. Record which book, tablebases, thread count and controller were actually used.

## Working agreement

Check [prior decisions](DECISIONS.md) and work already in flight. Name the control, what changed, the budget and the result that would change our mind. Keep the engine original. Use rival games to find questions and judge alternatives independently. Test the exported network on a clock.

**RabbitPC is reserved until the owner releases it.** Use it only for light administration and copying artifacts. Keep matches, benchmarks, engine searches, data preparation and training off it even when the bot is idle or offline. Leave the bot, automation holds and existing work alone. Include these limits and the assigned host in every agent handoff. Verify the execution host before starting a job. A local shell can still be on RabbitPC.

Respect active jobs and current resource limits. This document grants no permission to spend, deploy or interrupt work. Replace outdated facts here and update the relevant decision when evidence changes. Keep raw logs and private artifacts in the experiment archive. Update these two files through Git on `dev`.
