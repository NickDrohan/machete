# 0.6.4b search trials, December 22

The control for every match was [the December 17 Mach 8 build](https://github.com/NickDrohan/machete/tree/dc5dc7a2692e3a82c00a093cca0d6b17ff30a710),
named `m8f` in the game files. Both sides used identical H weights. No new
training labels, external engine searches or books supplied any decisions.
The tests ran offline on Linux x86-64, one search thread per engine, eight
games at once, Hash 32 MB and Repertoire 0.

## Defects reproduced on the control

- Qxg7# was skipped at a capture-only leaf. The exchange approximation
  counted a knight pinned to its king. A legal mating capture must survive
  the exchange and material cutoffs. The test position is
  `7k/6p1/8/7n/8/8/1B4Q1/K6R w - - 0 1`.
- A stalemate at a leaf could get a static score, even triggering a
  cutoff. The new check first tries to prove mobility with a pawn push
  or a king step. A trapped king with other pieces needs a legal reply
  test. The regression suite includes blocked pawns and an en passant
  capture as the only legal move.
- When MoveOverhead was zero, zero increment met the threshold for the
  doubled aim. A positive increment is now required. With 60 seconds,
  no increment and zero overhead, the default soft budget is 3,000 ms
  and the hard stop is 15,000 ms. The old soft budget was 4,800 ms.

All three original regression tests failed before the fixes (C22-RED).
These were internal horizon and budget tests. The engine already recognized
stalemate at the root and the default overhead was positive.

## Experiments

The first variant (`qcor`) applied the existing pawn correction to the
stand-pat score. The broader candidate (`corrfix`) added the three
safeguards and searched every checking capture that would have been
pruned. Its faster equivalent (`qfast`) updated only newly exposed slider
attacks during an exchange and deferred allocating the reply list. Against
`corrfix`, all 192 reported iterations on 16 starts matched, with 3,688,696
nodes per pass and 2.3% higher aggregate wall throughput (C22-SEE, three
rotating forward and reverse rounds at depth 12, seed 221226). This speed
comparison applies to those two experimental builds only.

| Run | Candidate | Budget per move or clock | W / D / L | Points | Paired Elo ± approximate 95% margin |
| --- | --- | --- | --- | --- | --- |
| C22-Q | qcor | 5,000 nodes | 85 / 241 / 74 | 205.5/400 | +10 ± 20 |
| C22-Q15 | qcor | 15,000 nodes | 74 / 270 / 56 | 209/400 | +16 ± 20 |
| C22-CF | corrfix | 8,000 nodes | 78 / 248 / 74 | 202/400 | +3 ± 22 |
| C22-T | qfast | 1+0.01 | 42 / 292 / 66 | 188/400 | −21 ± 18 |
| C22-1000 | qfast | 6,000 nodes | 501 / 928 / 571 | 965/2,000 | −12 ± 10 |

C22-T and C22-1000 both favored the control. The broad change is rejected.
The evidence concerns the combination. It does not identify the effect of
any individual change. The earlier pawn-only runs reused starts and were
inconclusive. There was no change to the installed network.

## Narrow candidate

The second build (`lean22`) restores the control's raw stand-pat evaluation.
An otherwise pruned capture must give check with no legal reply to survive.
The full search for speculative checking sacrifices is gone. The stalemate
and clock fixes remain, together with the incremental exchange routine.
A tactical pawn generation pass now works backwards from possible victims
and includes the en passant target and every candidate promotion. An empty
tactical list can return immediately with the same transposition bound.

The isolated move-generation and empty-list changes were checked on the
same narrow search with the tentative pawn correction enabled on both sides.
C22-ORDER matched 144 reported iterations and 3,061,113 nodes on 12 starts
per pass at depth 12. Three paired rounds gave 1.009× aggregate wall
throughput, with a median of 0.980×. This establishes no reliable speedup.
The regression tests compare tactical move order with a filtered full list
on 2,000 positions and incremental exchange scores with fresh attacks at
each recapture on 2,400 positions. Special cases exercise promotion captures
and en passant.

## Match conditions

- The [200 standard starts](../../harness/books/balanced_200.epd) were used
  for C22-Q, C22-Q15, C22-CF, C22-T and C22-LT. This existing fixture was
  screened for balance with Stockfish. Its evaluations never enter the
  search or any training targets here.
- C22-1000 and C22-LEAN use [1,000 other starts](starts.epd) generated
  from Machete opening preparation with random legal continuations.
  They were previously used to validate a rejected network fit, not to
  train H. None repeats a standard start. They are not screened for balance.
  C22-LEAN reuses C22-1000 openings after the wider search lost.
- Fixed-node trials use the Mach arena and a 300-ply limit. C22-T and
  C22-LT use the Python match harness with no ply limit and a 100 ms clock
  tolerance. Both engines received MoveOverhead=2 ms in these offline
  trials so that the 10 ms increment activates the increment budget.
  Neither ran with live network latency. No default overhead was changed.
- Each opening was played once per color. Elo margins use the variance
  of the two-game mean across openings. These are exploratory trials.
  No correction for trying multiple variants was applied. Avoid pooling
  results across settings or opponents.

## Results for the candidate

| Run | Starts | Budget | W / D / L | Points | Paired Elo ± approximate 95% margin |
| --- | --- | --- | --- | --- | --- |
| C22-LT | Standard | 1+0.01 | 49 / 298 / 53 | 198/400 | −3 ± 16 |
| C22-LEAN | Machete | 6,000 nodes | 532 / 923 / 545 | 993.5/2,000 | −2 ± 5 |

**Decision.** Keep the December 17 competition build. The narrower
candidate fixes the three regression cases, but neither match demonstrated
a playing gain. The two runs are consistent with small changes in either
direction. The C22-LT pair counts from zero to two points in half-point
steps were 1/42/117/40/0 and C22-LEAN gave 7/102/791/97/3. The latter
has many split pairs, which makes its paired margin smaller than the
arena's generic estimate. These margins describe the tested openings,
budgets and host. They cannot predict the January opponent's score.

All 6,000 game records from seven runs passed replay. Six reached the
300-ply cap and were scored as draws. The other 5,994 ended by chess
rules including available draw claims. There were no clock forfeits or
illegal moves. Neither long Lichess clocks nor RabbitPC were tested.

## Build checks

C22-GATES passed 27 checks on Linux x86-64 with Mach 8.17.1, including
89 engine tests in each of debug and release, plus 37 binpack tests.
The depth-8 bench repeated at 131,390 nodes (control 131,342). All six
perft fixtures, 330 random perft comparisons, 21 mate puzzles, the UCI
protocol tests, 183 reference evaluations, four AVX2 versus fallback
comparisons and 1,305 Syzygy probes passed. The offline smoke test passed
four additional mates and five clock probes. The Linux release executable
matched the tested candidate byte for byte. Five targets built, with only
Linux x86-64 executed.

| File | SHA-256 |
| --- | --- |
| H | `df10ffa5b69ba19fa2ff5b7bc4de96260988564e0230352ffc8eac2569fa48a1` |
| Linux x86-64 | `90b76c559cb05928cf6d7dc92588b3e0ba1942a5fae8a50d652300ae7fcc0b05` |
| Windows x86-64 | `20db0a0464f73b8d6638ed8ca4fa3b533165642bd2f87c94dcb5c8a512b39d6d` |

## Replay and reproduction

The package contains all games and their starting positions. From its
root with Python 3.9+ and python-chess installed, use
`python release/0.6.4b/verify_games.py .`. The script matches PGNs to
their opening and color independently of worker completion order. It
checks the final positions with draw claims enabled and reports the
pair counts and Elo margins. To check a single run append its ID.

Build the tested engine and native arena with Mach 8.17.1 from a
recursive checkout. Use a separate directory for the December 17
control with its matching executable and H file. The binary names in the
commands below are for Linux x86-64.

```sh
mach test . --profile release
mach build . --profile release -a machete
mach build . --profile release -a arena
cp net/machete.nnue out/linux-x86_64/release/bin/
```

The following queue submissions assume an idle runner, unused IDs
and new filenames. Replace `/path/to/control` with the absolute path
to the directory containing the old binary and H. There is no need
for a Lichess account or any external evaluation engine.

```sh
bin="$PWD/out/linux-x86_64/release/bin"
old=/path/to/control
python harness/jobqueue.py submit --team owner --id C22-REPEAT-N \
  --change "Repeat the 1000 start match" --predicted +2 --test lean22 \
  --against dc5dc7a --tc 6000 -- "$bin/arena" "$bin/machete" "$old/machete" \
  --games 2000 --nodes 6000 --book release/0.6.4b/starts.epd \
  --name-a lean22 --name-b m8f --option-a Threads=1 --option-b Threads=1 \
  --option-a Hash=32 --option-b Hash=32 --option-a Repertoire=0 --option-b Repertoire=0 \
  --concurrency 8 --watch 0 --pgn data/C22-REPEAT-N.pgn
python harness/jobqueue.py submit --team owner --id C22-REPEAT-T \
  --change "Repeat the increment clock" --predicted +3 --test lean22 \
  --against dc5dc7a --tc 1+0.01 -- python -u harness/match.py "$bin/machete" "$old/machete" \
  --games 400 --tc 1+0.01 --book harness/books/balanced_200.epd \
  --name-a lean22 --name-b m8f --option-a Threads=1 --option-b Threads=1 \
  --option-a Hash=32 --option-b Hash=32 --option-a Repertoire=0 --option-b Repertoire=0 \
  --option-a MoveOverhead=2 --option-b MoveOverhead=2 --max-plies 0 \
  --concurrency 8 --watch 0 --pgn data/C22-REPEAT-T.pgn
```
