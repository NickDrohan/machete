# Titan self-play, first offline generation

**Keep the parent.** The challenger has not established an advantage. Both sides used the same 0.7.1 Intel Mac executable, one thread per engine and 64 MiB hash in matches. Each test reversed colors on each opening. The paired intervals resample whole openings and neither test had flags.

| Challenger vs checkpoint 36 | W/D/L | Score | 95% interval |
|---|---|---|---|
| [12,000 nodes per move](nodes.pgn) | 22/56/18 | 52.08% | 46.35–57.81% |
| [2 s + 20 ms per move](clock.pgn) | 9/45/10 | 49.22% | 42.19–56.25% |

## Training record

[384 independent games](games.pgn) used the same frozen Titan on both sides, one thread, 32 MiB hash and 8,000 nodes per move. The game runner stored the move, elapsed time, last completed search score, nodes and depth. It used no adjudication. [Replay and fitting](fit_single.py) verified legal moves and terminal outcomes. Each of 180 checkmates contributed 24 sampled positions with equal total weight per game. These include 2,179 positions for the eventual winner and 2,141 for the loser. Each of the 204 draws supplied eight anchors, at 35% of a decisive game's weight. [Game ledger](ledger.json) and [audit results](audit.json).

The bounded correction combines the mover-relative result, current search vs parent static evaluation and the search score four plies later. Winning positions already scored as won get a smaller correction. In-check positions and large scores were filtered during sampling. Draw samples regularize toward the original prediction. A ridge fit with integer rounding feedback changes the eight output heads by at most three integer units per weight. Feature weights, biases and search are frozen. Mean absolute prediction change on the fit rows was 7.98 cp. The exported child passed 128 direct evaluation and phase comparisons. The audit checked all 464 opening positions for uniqueness across these three sets. Positions reached by transposition later in play can still overlap.

## Run another batch

Use an isolated POSIX worker with Python 3.11, numpy and chess 1.11.2. Run from the directory containing the 0.7.1 executable, network and opening files. Set H to the absolute path to harness/titan. The archived Mac arena used monotonic_ns, while the repository arena uses perf_counter_ns. Timing and exact games can vary. The recorded self-play used the following opening ranges and seed 641223. For new data, choose unused ranges or a new book, and check against all earlier test starts before fitting.

~~~sh
export PYTHONPATH="$H" OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python "$H/selfplay/self1.py" --engine ./machete --net machete.nnue --book book_v2.epd --exclude balanced_200.epd --out sp01
python "$H/selfplay/fit_single.py" sp01
gate() {
  python "$H/arena_v.py" --engine ./machete --a sp01/child.nnue --b machete.nnue --name-a Child01 --name-b Titan071 --book book_v2.epd --exclude balanced_200.epd --workers 4 "$@"
}
gate --out sp01gate --start 37000 --pairs 48 --nodes 12000
gate --out sp01clock --start 37100 --pairs 32 --base 2000 --inc 20
python "$H/selfplay/audit_sp.py" sp01 sp01gate sp01clock
~~~

The generator resumes completed records when the manifest matches. Touch sp01/STOP to pause after active games. Use a fresh directory for each fit. No component promotes a child or connects to Lichess. For a follow-up, prioritize positions where the losing side had a viable alternative and compare it against the played move at a higher equal search budget. The final outcome alone cannot identify the mistake.
