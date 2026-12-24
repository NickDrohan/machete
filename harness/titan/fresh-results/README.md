# RC3 clock test and sustained throughput

## Fresh games at 16+0.16

RC3 (def5ccb) scored **27/48** against P14. The interval includes 50%. These games cannot decide promotion or establish strength at rapid or classical time controls.

| Host | W/D/L | Score | Paired 95% interval | RC3 / P14 reported nodes/s |
|---|---:|---:|---:|---:|
| [Mac](mac.pgn) | 4/17/3 | 52.08% | 39.58–62.50% | 1,119,542 / 1,183,022 |
| [Windows laptop](laptop.pgn) | 6/17/1 | 60.42% | 54.17–66.67% | 1,101,707 / 1,160,931 |
| [Combined](summary.json) | 10/34/4 | 56.25% | 48.96–62.50% | |

Both hosts played 12 color-swapped pairs with three unpinned workers, one thread and 64 MiB hash per player. No flags. We replayed all PGNs, checked colors and scores, verified the RC3 binary hashes and matched the network hashes across hosts. The starts were disjoint from 192 earlier openings checked. The Mac also built the next candidate during part of the match, so use the separate serial replay for speed. The match telemetry counts nodes at the last completed depth. [Analysis](../combine_hosts.py) resamples pairs within host 50,000 times.

To reproduce the opening selection with [arena_v.py](../arena_v.py), use book_v2.epd with balanced_200.epd excluded, seed 641223, start 31000 on Mac or 31200 on Windows, 12 pairs, base 16000, increment 160, hash 64, workers 3. The player names were TitanMerge and P14.

## Serial timed replay

We added a final single-thread node count after search to diagnostic builds of all engines. That includes work after the last reported depth. The change only affects the diagnostic binaries. Each row below covers 216 searches per engine, with wall time measured from sending go through bestmove.

| Host | P14 | RC3 | Gemini changes on RC3 | Gain over RC3 | Share of P14 |
|---|---:|---:|---:|---:|---:|
| [Mac](mac-sustain.json) | 1,320,392 | 1,132,430 | 1,143,556 | +0.98% | 86.61% |
| [Laptop](win-sustain.json) | 1,311,375 | 1,150,739 | 1,163,340 | +1.10% | 88.71% |

Each engine saw the same six game sequences from the older Mac PGN. We used 12 successive decisions by one side per game, starting after eight plies. We preserved engine history within sequences, rotated order through all six permutations and repeated three times. We used one thread, 64 MiB hash, no pondering, no parallel games and 200 ms movetime. Engines can search different trees. The 30,000 game-block bootstrap gave descriptive gain intervals of +0.45 to +1.50% on Mac and +0.14 to +2.29% on Windows. Six sequences give limited coverage. These ratios measure this workload only.

The last completed depth missed 19.6% of RC3 work and 19.5% of P14 work on Mac. On Windows the corresponding values were 19.9% and 18.7%. Counting all nodes changes the totals substantially and leaves most of the relative gap intact. The earlier 100k-node test included sparse endgames and reset between roots. It does not estimate sustained throughput on this middlegame sample.

From an empty directory, use [count-build.sh](../count-build.sh) with P14, RC3 and candidate project paths, each containing its dependencies. Run [sustained.py](../sustained.py) in that directory with the P14 and Titan net paths, [the previous Mac PGN](../clock24/mac.pgn) and a new output JSON path. Requires python-chess and NumPy. The JSON records engine hashes, legal roots, per-call totals, elapsed nanoseconds, depth and moves.

## Merge checks

The RC3 match predates merge ca4a984. That merge incorporates Gemini 5e4f9d8 over Claude’s search and benchmark work. We retained inline move selection where the two branches conflicted. The resulting source tree matched the one tested. Use the Git revision or binary hashes to distinguish builds that still advertise RC3.

The Mac passed 100 release tests and integer parity. All 512 book searches at 20k nodes matched RC3, as did 16 roots at 160k nodes with reversed comparison order. On Windows, all 192 comparisons across 64 roots at 100k nodes matched RC3, with a 1.13% throughput gain (descriptive root interval +0.19 to +2.09%). No head-to-head strength result is claimed for the merged code.
