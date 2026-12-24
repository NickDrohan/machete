# Titan 0.7.1-rc.2 · integration results

The neural network remains Titan checkpoint 36. Its SHA256 is `dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328`. No training, pruning or new labels entered this candidate.

Claude contributed fused evaluation and refreshes, a shared 32 MiB output cache, prefetches, bit scans, per-ply move storage and the Mach speed tool. Gemini added dual-perspective sweeps, compact kernels, ray filtering, delayed pin computation and quiescence scoring. Integration retained the updated benchmark load checks, portable Python watchdog and cache documentation.

## Fixed work

The comparison used Mach 8.24.3 release builds on an Intel i5-8500B Mac mini with one thread, 64 MiB hash and no CPU affinity. The Python harness alternated execution order. Every measured single-thread trace matched the 0.7.0 reference, including depths, moves, node counts, principal variations and scores. Each AVX2 run used 24 roots, four rounds and 100,000 nodes per search. The SSE2 check used eight roots, two rounds and 40,000 nodes. Intervals are descriptive 95% bootstraps over roots.

| Candidate | Throughput vs 0.7.0 | Interval | Raw traces |
|---|---:|---:|---|
| Claude RC1, AVX2 | 1.309× | 1.292–1.331 | [96 pairs](rc1.json) |
| Combined RC2, AVX2 | 1.370× | 1.351–1.390 | [96 pairs](rc2.json) |
| Combined RC2, SSE2 | 1.337× | 1.288–1.412 | [16 pairs](rc2-sse.json) |

The Mach speed tool separately compared RC2 against RC1 at 100,000 nodes for three rounds, matching all 16 trees with a 1.052× speed ratio. RC2 passed 100 tests in each of debug and release. The independent reader reported 5,272 checks per accumulator path, zero score mismatches and zero warnings. The tested engine tree at `2a2b80f` differs from the integrated engine at `77d46a4` only in whitespace. The benchmark JSON retains roots and traces and omits machine paths, setup and warmup.

## Offline screen against P14

Each run used 64 different openings with colors reversed, one thread per player, equal 64 MiB hash, three game workers and 2 seconds plus 20 ms per move. Both runs had zero time losses. Each 95% interval resamples whole opening pairs. The opponents used the same frozen P14 as [the release study](../../../release/titan-070/README.md).

| Candidate | W/D/L | Score | Paired interval | NPS vs P14 | Games |
|---|---|---:|---:|---:|---|
| Claude engine before RC1 version change | 29/92/7 | 58.59% | 54.69–62.50% | [929,989 / 1,083,361](c1-clock.json) | [PGN](c1.pgn) |
| Combined RC2 | 44/72/12 | 62.50% | 57.42–67.58% | [756,497 / 856,432](rc2-clock.json) | [PGN](rc2.pgn) |

The PGN event and site headers correct stale defaults in the match script. The games and clocks are unchanged. The two screens used separate openings and ran under different loads. Their scores cannot establish a head-to-head gain. RC2 reached 88.3% of simultaneous P14 NPS. Test longer clocks and additional hardware before drawing conclusions about rated play.
