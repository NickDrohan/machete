# Machete · championship brief

Reviewed 31 December 2026. Build an original chess engine in Mach that can compete with Torch and Stockfish in the 2027 Computer Chess Championship. The online goal is 2900+ in each competitive Lichess format, with blitz first. The project grew out of Arena tournaments. Years of generated games taught us to test the quality and relevance of supervision before scaling a corpus.

## Current reference

The published release verified for this review is [v0.7.3](https://github.com/NickDrohan/machete/tree/v0.7.3). The offline research baseline is **[0.7.4 RC3](https://github.com/NickDrohan/machete/tree/33c6991d6bd08d9ffb21a2dd0fe8f2a71b71978e)**, with RC1 search and compact Titan II Direct16B. Use branch `release/0.7.4-rc.3` for the [playable ZIP, hashes and build instructions](https://github.com/NickDrohan/machete/tree/33c6991d6bd08d9ffb21a2dd0fe8f2a71b71978e/release/0.7.4-rc.3). The development branch may contain older engine code. Check the actual revision, binary and network before attributing a result to a build. A research label does not identify the running bot. The configured bot deployment, its hold state and how to verify it are recorded under Live bot in [the decisions](DECISIONS.md), with the open January head-to-head question and earlier December results.

**Decision** — retain RC3 for offline comparisons. Neither Mid31 nor Mid31B established a gain in paired timed games. Rival move agreement and replay of alternatives originally nominated by our own engine are diagnostics.

**Next question** — did search discard a good move too early, or did evaluation misjudge the continuation? Start with the existing paired games against Velvet 8.1.1. Use full histories, both colors and equal budgets for forced alternatives. Measure stable reversals as the budget rises. Confirm any recurring mechanism on independent games before another large run. Ask for the relevant evidence if the archive is unavailable.

## Working agreement

Check [prior decisions](DECISIONS.md) and work already in flight. Name the control, what changed, the budget and the result that would change our mind. Keep the engine original. Use rival games to find questions and judge alternatives independently. Test the exported network on a clock.

Respect active jobs, the owner's current resource limits and the live bot. This document grants no permission to spend, deploy or interrupt work. At handoff, replace outdated facts here and update the relevant decision when the evidence changes. Keep raw logs and private artifacts in their experiment archive. Update these two files through Git on `dev`.
