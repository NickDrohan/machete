# Round six at 32+0.32

Round six (b443847) scored 16/28 against P14 and 13.5/28 against the [0.7.1 release](https://github.com/NickDrohan/machete/releases/tag/v0.7.1). Neither comparison establishes a strength gain. These small, offline matches cannot predict rapid or classical ratings.

| Opponent | Mac W/D/L | Laptop W/D/L | Overall W/D/L | Score | Paired 95% interval |
|---|---|---|---|---|---|
| [P14](P14/summary.json) | [2/9/1](P14/mac.pgn) | [3/13/0](P14/laptop.pgn) | 5/22/1 | 57.14% | 50.00–64.29% |
| [0.7.1](071/summary.json) | [2/9/1](071/mac.pgn) | [1/12/3](071/laptop.pgn) | 3/21/4 | 48.21% | 41.07–55.36% |

All 56 games finished with zero flags. One thread, 64 MiB per engine, no pondering. Round six and 0.7.1 loaded the same Titan checkpoint 36. The summaries include exact executable, book and network hashes. Round six was cross-compiled with Mach 8.18.0. The release executables came from GitHub. Match results include any differences between toolchains.

The laptop played 35000–35007 against 0.7.1 first, using four workers. The Intel Mac played 35100–35105 against P14 first, using three workers. Indexing starts at zero in the arena and one in the PGN headers. Both hosts replayed each opening against each opponent with swapped colors. The [audit](audit32.py) verified distinct starts against 508 earlier boards across 12 PGNs in the Titan harness and 0.7.0 record, game scores, colors, player hashes and pair identities. [Combination](../combine_hosts.py) resampled whole opening pairs within hosts 50,000 times per opponent.

## Throughput

The arena reports the last completed iteration. The diagnostic builds print ENGINE.nodes immediately before bestmove, counting the interrupted iteration as well. Use the latter for speed comparisons. Each engine ran alone with 200 ms per position and retained its history within each game. Two passes reversed order at each root. The release and round six diagnostics used the same compiler. The P14 diagnostic was the existing count-stock build.

| Replay | P14 NPS | 0.7.1 NPS | Round six NPS | Round six vs P14 | Round six vs 0.7.1 |
|---|---:|---:|---:|---:|---:|
| [Mac, new](raw/mtest.json) | 1,331,628 | 1,239,806 | 1,297,570 | −2.56% | +4.66% |
| [Laptop, new](raw/ltest.json) | 1,232,014 | 1,287,107 | 1,338,200 | +8.62% | +3.97% |
| [Mac, common](raw/mhold.json) | 1,370,580 | 1,247,749 | 1,310,697 | −4.37% | +5.04% |
| [Laptop, common](raw/lhold.json) | 1,227,832 | 1,234,000 | 1,303,948 | +6.20% | +5.67% |

The first screen used six games from each host’s P14 match. The second used the same six [earlier Windows games](../clock16/reclaim.pgn) on both hosts. Each sequence supplied twelve positions beginning at ply eight. The sampled trees for P14 and Titan differ. Timing intervals describe this workload only.

## Search experiments

[Fixed-work comparisons](ttscreen.py) rotated four executables over 288 searches per host at 60,000 nodes. All three variants matched the round-six depth traces, scores, total nodes and best moves. Stopping at the first empty transposition-table slot gained 1.35% on [Mac](raw/mtt.json) and 0.62% on [Windows](raw/ltt.json). Comparing packed entry fields gained 0.75% and 0.16%. Manually unrolling the four probes lost 0.08% and 0.68%. The baseline and all three table builds passed 107 release tests each on Linux ARM64.

The SIMD variants hoisted row pointers when the refresh added and removed exactly one or exactly two rows. Before each timed replay the Titan variants had to match the release trace over 72 warm searches at 40,000 nodes. The first two-row result was +0.73% on Mac and +0.18% on Windows. One-row results were +0.15% and +0.55%.

Keep [the first-empty shortcut](https://github.com/NickDrohan/machete/commit/238d5e2). Slots fill in order, and clearing the table clears every slot. Empty has value −1000, below the minimum occupied value of −252. The store can stop as soon as it reaches an empty slot. [Native CI passed on five targets](https://github.com/NickDrohan/machete/actions/runs/51706459978). The change has no independent match result.

On the common replay, it reached 1,330,160 NPS on Mac (+1.49% vs round six, sequence interval +0.73 to +2.39%) and 1,318,978 on the laptop (+1.15%, −1.07 to +3.36%). The Mac still trails P14 by 2.95%. The laptop leads by 7.42%. The two-row variant alone gained 0.14% and 0.61%. Combining it with the table change gained 1.01% and 1.14%, so leave the larger kernels experimental. These comparisons were selected after screening and cover only six sequences. See the [Mac](raw/mhold.log) and [Windows](raw/lhold.log) logs.

## Reproduction

Use the book and network SHA-256 values in the summaries. With [arena_v.py](../arena_v.py), pass --seed 641223 --base 32000 --inc 320 --book book_v2.epd --exclude balanced_200.epd, the starts, pairs and workers above, and Round6 as player A. The Mac arena used its native monotonic clock and the laptop used perf_counter_ns. Run audit32.py with the four match folders under a common root, the prior PGN tree and a new output directory. Put the parent harness directory on PYTHONPATH.

For diagnostics use a scratch folder with released/src and released/mach.toml from v0.7.1 and a sibling r6build containing the b443847 sources, manifest and dependencies. Run on a builder with Mach 8.18.0. The build scripts write only to new scratch subdirectories. Use the count-stock binary from [count-build.sh](../count-build.sh) for P14. Copy the diagnostic executables to the working directory on the target host.

~~~sh
python lab32.py release six two one
python buildtt.py
# For the combined variant copy the two project and use empty/src/tt.mach.
# Build with the same flags as lab32.py and name the executable diag-stack.
python replay32.py titan.nnue p14.nnue games.pgn screen.json two one
python ttscreen.py titan.nnue screen.json table.json empty packed straight
python replay32.py titan.nnue p14.nnue reclaim.pgn common.json two empty stack
~~~

The timing logs show NPS, then the ratio to round six and a descriptive 95% interval resampling entire sequences 10,000 times. Raw timing rows contain elapsed nanoseconds, total nodes, last completed iteration nodes, depth and move. No speed variant played in the 56 games above.
