# Machete · championship brief

Reviewed 31 December 2026. Build an original chess engine in Mach that can compete with Torch and Stockfish in the 2027 Computer Chess Championship. The online goal is 2900+ in each competitive Lichess format, with blitz first. The project grew out of Arena tournaments. Years of generated games taught us to test the quality and relevance of supervision before scaling a corpus.

## Current reference

The published release verified for this review is [v0.7.3](https://github.com/NickDrohan/machete/tree/v0.7.3). The offline research baseline is **[0.7.4 RC3](https://github.com/NickDrohan/machete/tree/33c6991d6bd08d9ffb21a2dd0fe8f2a71b71978e)**, with RC1 search and compact Titan II Direct16B. Use branch `release/0.7.4-rc.3` for the [playable ZIP, hashes and build instructions](https://github.com/NickDrohan/machete/tree/33c6991d6bd08d9ffb21a2dd0fe8f2a71b71978e/release/0.7.4-rc.3). The development branch may contain older engine code. Check the actual revision, binary and network before attributing a result to a build. A research label does not identify the running bot.

**Decision** — retain RC3 for offline comparisons. Neither Mid31 nor Mid31B established a gain in paired timed games. Rival move agreement and replay of alternatives originally nominated by our own engine are diagnostics.

**Next question** — can we recognize which moves deserve another iteration at blitz clocks? The Velvet replay is complete. One apparent draw hid a losing queen capture, but its warning pattern was rare on fresh games. Compare predictions at equal total cost and verify the exported engine on the clock. Coordinate through [the 31 December handoff](https://github.com/NickDrohan/machete/issues/74) while it is open.

## Working agreement

Check [prior decisions](DECISIONS.md) and work already in flight. Name the control, what changed, the budget and the result that would change our mind. Keep the engine original. Use rival games to find questions and judge alternatives independently. Test the exported network on a clock.

Respect active jobs, the owner's current resource limits and the live bot. This document grants no permission to spend, deploy or interrupt work. At handoff, replace outdated facts here and update the relevant decision when the evidence changes. Keep raw logs and private artifacts in their experiment archive. Update these two files through Git on `dev`.
