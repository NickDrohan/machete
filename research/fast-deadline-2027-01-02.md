# FastDeadline isolated Pi 2 screen — 2 January 2027

**Decision:** Retain released Riposte. The default-off experimental build showed a small fixed-node throughput loss, and its substantial 25 ms latency improvement occurred in only one of three positions. These data do not establish an Elo or flag-rate improvement. The option was never enabled in the bot.

**Mechanism and baseline.** Riposte's main thread polls its hard deadline on the original 2,048-node cadence. The default-off V2 experiment adds intermediate checks only for short initial hard budgets, and after a short-budget `ponderhit`. It uses 256-node intermediate ticks but preserves the old 1,024-node branch, yielding an actual maximum 512-node gap. This is a bounded experiment, not an adaptive final-seconds policy. An earlier Pi protocol screen measured 21–27 ms external wall time in five 10 ms middlegame searches, but did not establish the cause; the current positions/conditions are different.

**Adversarial review and first build.** The first build passed 109 Mach tests, direct frozen D70 evaluation and 12 cold/warm fixed-node parity cases. AGY identified a genuine publication window: the first fast path could run after `fast_deadline` was published but before `pondering` cleared; it also duplicated some existing deadline checks. AGY lacked the full source in that review, so claims about unspecified guards or helper propagation were not taken as established. V2 adds the pondering guard and avoids duplicated original ticks. AGY also flagged default-off overhead, incomplete race coverage and the 512-node gap; they remain limitations.

**V2 correctness.** 110 Mach tests passed. Direct D70 evaluation and 12 cold/warm fixed-node trace/best-move checks matched the untouched release for option-off and option-on. An additional 100 UCI cases returned legal moves and did not hang: 80 ponderhit cases spanning one/four threads, PonderCredit 0/1 and four delays, plus 20 immediate-stop cases. These are smoke checks, not proof of race freedom. The timed screen subsequently matched all 24 fixed-node blocks; its completed-iteration node counts ranged from 199,211 to 299,040 against a 300,000 requested limit.

**Predeclared timing screen.** Three independent engine processes were interleaved in randomized order: release, V2 off and V2 on; frozen D70, one thread, 32 MiB hash, no ponder, no Syzygy; hash cleared for each request. On 12 existing fixtures × 2 repetitions at 300,000 requested nodes, geometric mean speed versus release was **−0.34% for V2 off** (descriptive case-cluster bootstrap 95% interval −0.54% to −0.09%) and **−0.19% for V2 on** (−0.46% to +0.08%). Fixtures include six synthetic cases and are not representative independent games.

At 25 ms requested movetime, median wall times in milliseconds across eight repeats of each position were:

| Position | Release | V2 off | V2 on |
|---|---:|---:|---:|
| game-2449-ply-45 | 38.73 | 38.79 | 25.97 |
| middlegame | 24.04 | 24.22 | 24.08 |
| startpos | 24.42 | 24.45 | 24.30 |

Overall arm maxima at 25 ms were 40.65, 42.12, and 26.64 ms respectively; these maxima were driven by the first position. Repeated measurements of a single position are not independent positions. At 10 ms the start-position median was 11.70/11.63/10.46 ms; the other two position medians were within 0.1 ms. The 100 and 1,000 ms movetime and two clock-command results and individual UCI traces are in the raw JSON. Supplied clock time is not the engine's computed move budget. Wall time includes IPC/scheduling and must not be confused with the last completed-iteration UCI time or node count. No test was a game.

**Environment and identity.** Pi 2, ARM64, single active engine thread; initial load 0.05/0.28/0.39, 56.75 °C; observed peak 65 °C. `vcgencmd get_throttled` showed `0x80000`, a historical soft-temperature event with no current low-bit throttle reported, before and after the screen. All three engines and the runner exited; the runner had Python `finally` cleanup, not an independent hard-stop supervisor. Background desktop/htop and previously stopped processes were left alone.

Release ARM binary SHA-256 `ce965c43c0babf5e1219eea0109881ed87a90fc8286016bd6b582ccf8030ed44`; V1 binary `9a2f96164562d219127ee0056614d50264e1d3db917f9824c6de925a35d0b6e6`; V2 binary `0601ad9e5bb84d168a2ac5c87f9320b15f35875b6fce7ad0a61b39f5e89debd4`; D70 `a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63`. The D70 file is not bundled. Raw benchmark JSON SHA-256 `5c3acb6b53d4c7ee5e9a887bcc3f16472a1c7e3f575ddd1ff7f76c8b1cb4fce5`. Evidence archive SHA-256 `113bbbfee410a86686407fc2f9af8a718006ff648e4fe654a2e1c35bcea6f82e`; it contains V1/V2 sources, binaries, build/test logs, raw UCI results, frozen input fixture manifest and the baseline binary. Local AGY reviews and the predeclared plan are saved beside it.

