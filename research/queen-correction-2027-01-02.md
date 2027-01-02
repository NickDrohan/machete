# Queen-regime correction history: experiment summary

**Result: inconclusive; retain Riposte.** Three small tests did not establish a playing-strength advantage for this Machete search change. In the longest screen, the candidate and an identical-code placebo produced the same scores on all four paired openings. These tests cannot rule out a small effect.

The candidate splits the search's evaluation-correction history into three regimes: both sides have a queen, exactly one side has a queen, or neither side has a queen. The one-sided-queen regime does not distinguish which side has a queen; the test uses color presence even when a side has multiple queens. Tables are kept separately by side to move and cleared between searches. The D70 network remains frozen.

Each screen used one thread, 32 MiB hash, swapped colors, and the same openings for the candidate and placebo against frozen Riposte. Ponder, repertoire, variety, contempt and tablebases were disabled. Scores below are wins/draws/losses from each named arm's perspective:

| Screen | Candidate | Placebo | Limits |
| --- | --- | --- | --- |
| 15+0.15 | 2/6/0 in **8 scored games**, with 4 further games unscored at a 300-ply cap | 3/6/3 in 12 games | Six opening pairs per arm; only three candidate pairs had both games scored. |
| 20+0.20 | 2/5/1 | 1/6/1 | Four complete opening pairs per arm; no caps or flags. |
| 90+0.90 | 0/6/2 | 0/6/2 | Four complete opening pairs per arm; no caps or flags. Each arm's pair scores were 0.25, 0.50, 0.25 and 0.50. |

The first screen is selectively censored: its eight scored candidate games do not represent all 12 scheduled candidate games. Its controller honored mandatory outcomes but did not exercise optional draw claims. Replay found optional threefold opportunities in 9 candidate and 10 placebo games, including all four capped candidate games and positions before four decisive placebo results. Availability does not prove an engine would have claimed.

The two later screens uniformly claimed any available threefold or fifty-move draw before searching, including a claim based on an intended legal move; mandatory outcomes took precedence. This artificial policy can preempt a winning move and does not represent the engines' individual preferences or Lichess adjudication. In each screen, 11 games ended through intended-move threefold claims. Independent replay of the longer screen verified a legal claiming move for each and checked that no earlier mandatory outcome or claim was skipped.

The screens used disjoint sampled opening groups but shared engines, the network and a source corpus; wider historical match or training overlap was not excluded. Four paired groups provide little statistical precision. The results do not establish target-server performance, multithreaded behavior or Elo.

In a separate Pi test with matched network loading and a queenless fixed-node position with matching reported search traces, the candidate used approximately 18 MiB more current and peak resident memory. A clean baseline built with the same toolchain matched the frozen baseline byte-for-byte; the cause of the memory difference remains unresolved. Match peak-RSS figures had different startup conditions and cannot be compared directly. Reported search speeds and elapsed time per move came from different positions and do not constitute a controlled throughput test. The Pi clock ran approximately 56–58 seconds ahead of the coordinating host on two checks; elapsed run duration used a monotonic clock.

