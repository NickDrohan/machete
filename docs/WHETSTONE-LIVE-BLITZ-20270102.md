# Whetstone temporary live Blitz trial — 2027-01-02

This is an operational and small-sample live trial, not proof of a strength gain over Riposte or P14. See [the high-core screen](WHETSTONE-CLOCK-SCREEN-20270102.md) for candidate provenance, CPU quota, self-play limits, and source hashes. Rated standard 3+0, two allowed lanes with 96 search workers per game, pondering on, opponent floor 150 below the bot's current blitz rating, no upper ceiling. The existing controller's opening book and score-based draw policy were active. No local Syzygy files were present.

As of the first three completed games, Lichess game exports independently confirmed:

| Game | Opponent | Result | Rating change | Notes |
| --- | --- | --- | --- | --- |
| [UkZfrSIR](https://lichess.org/UkZfrSIR) | Devilfish3030 (2925) | Draw | +1 | agreement |
| [HRCadY4q](https://lichess.org/HRCadY4q) | falconengine (2764) | Win | +4 | checkmate |
| [xToXI4FF](https://lichess.org/xToXI4FF) | Taudambot (2755) | Win | +5 | opponent flagged |

Starting Blitz 2848, after three games 2858. The third win on time is not evidence that the final position was winning. Tiny, selected results cannot support an Elo estimate.

Instrumentation recorded 284 ponder starts across these games, 282 with observed search information, 142 hits, 140 misses and two cancellations. A stop may be recorded in addition to a miss or cancellation, so stop events are not added to the denominator. This is descriptive, game-specific telemetry, not a population hit-rate estimate.

The first three PGNs and runtime telemetry were recovered to `E:/machete/experiments/whetstone-256-20270102/whetstone-live-through-game3.tar.gz`, SHA256 `acb4f192914c486d46ff0bedb19a730d2889b178b033c38669477af4023bc93b`. This note is a checkpoint while the session is running; later games, shutdown, and actual billing must be recorded separately.

## Session closed

The controller drained between games at 16:04 UTC; the authenticated credential was removed from tmpfs, the controller exited, and public status showed the bot offline. No RabbitPC fallback was started. The created pod `5my470qcxgd0vg` was terminated and is absent from the pod list. No additional rated games completed after the three above.

Final session logs, all three PGNs and ponder telemetry are in `E:/machete/experiments/whetstone-256-20270102/whetstone-live-final.tar.gz`, SHA256 `6448256612ffa771b930a490a867e93e155c852b3035b7c129d7546ee4157b68`. The full controller log showed no recorded HTTP 429, bot abort or traceback. Several 3+0 challenges were declined or timed out, including some opponents who do not accept that time control.

The machine ran from approximately 14:22:46 to 16:05 UTC at $35.12/hour plus approximately $0.00274/hour for 20 GB container disk, giving an estimated total near $60. The provider's immediately available billing record showed only $27.22 for 2,790,443 milliseconds and was therefore incomplete at shutdown; that partial amount is not the final charge.
