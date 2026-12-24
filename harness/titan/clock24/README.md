# Titan against P14, 24 December 2026

RC2 won more games than it lost on each host at four times the [previous clock](../rc2/README.md). P14 still searched faster. All games were offline, with one thread per engine, 64 MiB hash each and 8 seconds plus 80 ms per move. These results do not establish strength at rapid or classical time controls.

| RC2 games | W/D/L | Points | Paired 95% interval | Flags |
|---|---:|---:|---:|---:|
| [Intel Mac](mac.pgn) | 11/49/4 | 55.47% | 50.78–60.16% | 0 |
| [Windows laptop](laptop.pgn) | 13/48/3 | 57.81% | 52.34–64.06% | 0 |
| [Combined](summary.json) | 24/97/7 | 56.64% | 53.13–60.55% | 0 |

Each opening was played with reversed colors. With seed 641223, the Mac used 32 openings starting at index 29200 and the laptop used 32 starting at 29400. The hosts used three and five unpinned workers respectively. [Combination code](../combine_hosts.py) checks the book, weights and disjoint openings. The combined interval resamples whole pairs within each host 50,000 times. The summary includes hashes and telemetry. PGN headers use offline labels.

An earlier Windows batch at index 29300 was discarded in full. The Windows Python 3.11 monotonic clock advanced in roughly 15.6 ms steps, sometimes charging zero for a short move. We switched to perf_counter_ns and played fresh openings. The Mac monotonic clock had sufficient resolution.

## How much speed remains

The [fixed-budget test](../headroom.py) times 100,000 requested nodes through bestmove on 24 positions, eight material examples and 16 book samples. Engines alternate order and run individually. Each network can choose a different tree. Rates divide requested nodes by elapsed time. Intervals resample roots and describe this workload.

| Host and sample | Titan nodes/s | P14 nodes/s | Titan / P14 | 95% interval |
|---|---:|---:|---:|---:|
| [Mac RC2](budget-mac.json) | 1,222,546 | 1,274,563 | 95.92% | 93.72–98.25% |
| [Mac RC3 trial](budget-tri.json) | 1,276,384 | 1,310,867 | 97.37% | 95.36–99.53% |
| [Laptop RC2](precise-budget.json) | 1,001,177 | 1,025,081 | 97.67% | 93.85–101.77% |
| [Laptop RC3 trial](tri-budget.json) | 1,256,338 | 1,279,174 | 98.21% | 95.95–100.42% |

Both engines changed absolute speed between runs, especially on the laptop. Use within-run comparisons. During the RC2 matches, last completed iteration nodes divided by total search time gave 90.7% of P14 on the Mac and 91.5% on the laptop. That measure omits work in interrupted iterations and includes concurrency.

## RC3 follow-up

Commit 8a8047d loads a full AVX2 tile before child stores, pads ply slots by 64 bytes and inlines hot move selection, exchange and transposition table calls. The trial binaries still advertised RC2. Commit def5ccb identifies the merged engine as 0.7.1-rc.3. The network is unchanged.

Against RC2 with the same Titan network at 120,000 nodes, [Mac](tri-compare.json) gained 1.36% over 256 paired measurements (95% interval +1.14 to +1.61%). [Laptop](tri-win.json) gained 1.08% over 144 (−0.39 to +2.49%). The laptop result remains uncertain. All 512 additional Mac book searches at 20,000 nodes matched RC2's trace. The versioned Mac build matched the trial on 16 searches and RC2 on 16 with AVX2 disabled. Integer parity passed.

The [Mac trial](trial.pgn) scored **7/24/1** against P14, 19/32 points with [no flags](trial.json). RC2 scored 17.5/32 on these same 16 opening pairs. This exploratory sample reuses positions after optimization screening. Keep it separate from the 128 games above. It cannot establish an RC3 strength gain over RC2.
