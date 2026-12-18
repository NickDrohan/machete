# Machete 0.6.4b · January 2027 match candidate

The branch starts at [0.6.3](https://github.com/NickDrohan/machete/commit/9a1a299240a1709da52bd1c274d35ccbeab29fef).
It keeps Machete's Mach search and its own phase-aware 1,024-wide network.
All new labels came from Machete self-play. The competition network
remains H. No external teacher or cloud analysis was used. This is a competition branch. It has no live deployment or tag.

## Which network to use

Use **candidate H** from [0.6.2](notes-0.6.2.md) with the faster engine.
The [0.6.3 training report](notes-0.6.3.md) showed lower validation loss
for P-200M but 185 wins, 374 draws and 293 losses against H at 10,000 nodes.
The local network-only clock test (B064-H) also favored H, with considerable
uncertainty. The release network file in this branch is H, byte for byte.

| File | SHA-256 |
| --- | --- |
| `machete.nnue`, H | `df10ffa5b69ba19fa2ff5b7bc4de96260988564e0230352ffc8eac2569fa48a1` |
| Linux x86-64 match executable | `82ce985e80185517cdd7d40e45c828eb7a7c4b90382b6e48eb172cc7c1a22c16` |
| Optional `machete-064b.bin` | `5d42d98cfd26aef698262dc33a543512476ef4a41f179b6aac6dd3e801b5aa07` |

## What changed

- Before making a quiet move already eligible for pruning, test whether
  it could check. A move off a visible king ray can uncover an attack.
  Every possible check still gets verified on the board. Castling and
  promotions bypass this shortcut. B064-SPEED isolates this optimization.
- Count a game-history repetition on the third occurrence. Cut a cycle
  entirely within the search earlier. Stop at null moves and ignore
  en passant rights that cannot legally be exercised, including pinned pawns.
  The hash used by the transposition table and repertoire is unchanged.
- Score checkmate before a fifty-move draw. Recheck draws after captures
  in quiescence. Minor pieces can block their own king's escape. Multiple
  bishops on the same square color alone cannot mate, even after promotion.
- Prevent restricted root scores from leaking into unrestricted searches.
  Reuse the previous iteration's move for restricted ordering and shorten
  clock searches with a single allowed move. The `Repertoire` preference
  now defaults to zero. Set it to 40 to restore the previous preference.
- Keep an early ponder hit's clock, bound searches on an expired clock,
  clear stale scores when the evaluation changes, reset transient search
  state and prepare shared search tables before starting worker threads.

## Local measurements

Each test used [balanced_200.epd](../harness/books/balanced_200.epd), one
thread per engine, 32 MB hash, `Repertoire=0` on both sides, no pondering,
no tablebases and no move book. This existing fixture was previously screened
with Stockfish for balanced **starting positions**. It supplies no moves or
training targets. All matches ran through the queue on a Linux x86-64
AMD EPYC 9V74. Each opening was played twice with colors reversed.

| [Ledger](0.6.4b/RESULTS.tsv) | Test against 0.6.3 with P-200M | Clock in seconds | W / D / L | Points | Paired Elo ± approximate 95% margin |
| --- | --- | --- | --- | --- | --- |
| B064-H | H only, same 0.6.3 executable, first 100 openings | 0.6+0.008 | 57 / 101 / 42 | 107.5/200 | +26 ± 37 |
| B064-CLOCK | 0.6.4b before en passant correction, last 100 | 2+0.02 | 33 / 142 / 25 | 104/200 | +14 ± 25 |
| B064-FINAL | Final binary, all 200 openings | 2+0.02 | 84 / 266 / 50 | **217/400** | **+30 ± 19** |

B064-FINAL scored 54.25% with an approximate paired 95% score interval
of 51.50–57.00%. The [referee](../harness/referee.py) computes variance
over opening pairs. Pair counts from zero to two points in half-point steps
were `7/20/35/27/11`, `0/19/58/19/4`, and `1/37/98/55/9` respectively.
The queue's generic margins were 49, 49 and 34 Elo before pairing.
Do not pool these experiments or attribute the difference to the en passant
fix. Openings were reused. No result estimates performance against Grok
or at the longer competition clocks.

The harness allowed 100 ms clock tolerance, claimed available draws and
scored games reaching ply 300 as draws (3, 3 and 7 respectively). No time
forfeits, crashes or illegal moves were recorded. All PGNs were parsed
and checked for both colors and the expected starting position. The match
archive contains `h-p.pgn`, `clock.pgn` and `final.pgn`. Reproduce the final
comparison from separate installs with the correct network beside each
executable. Use a fresh PGN filename on every run and a quiet machine.

```bash
python harness/jobqueue.py submit --team owner --id B064-RECHECK \
  --change "Repeat B064-FINAL" --predicted +15 --test 0.6.4b --against 0.6.3 --tc 2+0.02 -- \
  python -u harness/match.py ../final/machete ../orig/machete \
    --games 400 --tc 2+0.02 --book harness/books/balanced_200.epd \
    --name-a B064 --name-b P200 --option-a Threads=1 --option-b Threads=1 \
    --option-a Hash=32 --option-b Hash=32 --option-a Repertoire=0 --option-b Repertoire=0 \
    --concurrency 8 --pgn data/recheck.pgn --watch 0
```

On the normal farm host let the queue runner pick up the job. On a standalone
idle test host use `python harness/jobqueue.py run --exit-when-empty`.
The measurements above used a standalone host.

B064-SPEED used four interleaved A/B/B/A rounds of the five positions in
`harness/speed_ab.py` at depth 13, one pinned core, H and a 32 MB hash.
The control had the same preliminary draw and clock changes. The quiet
check filter improved median throughput by 4.90% (range +1.85% to +16.94%).
The node counts, scores and principal variations agreed at every completed
iteration. This is an isolated timing result. Three alternatives were
slower in their three-round medians and were discarded (B064-CACHE,
B064-FAST and B064-BUF).

## Self-play weight experiment · H retained

On a separate cloud Linux workspace the Mach generator ran two eight-worker
Machete-only jobs with H. The starting sets used random legal continuations
from the opening preparation, excluding the 200 match starts. Training
and validation started from disjoint sets of 4,000 and 1,000 positions.
The generator plays through the end of each game. B064-SELF produced
120,691 records at a base budget of 2,400 nodes per move. B064-VALID
produced 16,553 records at 8,000 nodes. The generator increases the budget
in five-piece endings. These records include search labels and game outcomes.

[B064-FIT](../harness/nnue/refit_output.py) kept 119,832 distinct training
inputs and 16,487 independent validation inputs after removing duplicates
by the features seen by the network. It fitted clipped search residuals
in output buckets with enough examples. The feature transformer stayed
fixed. The trial changed 2,319 output weights plus biases. Mean squared
error against the deeper search probabilities fell from 0.0067412 to
0.0067058. The exported network passed 183 reference comparisons.

**B064-REFIT** paired the same 0.6.4b executable with the trial and H on
all 200 balanced openings, one thread and 128 MB each, 1+0.01 in seconds,
100 ms tolerance and no ply cap. The trial scored 53 wins, 285 draws and
62 losses, or 195.5/400. The paired estimate was −8 ± 19 Elo at approximately
95% confidence, with pair counts 7/38/117/33/5 and no time forfeits.
These data do not establish a playing gain. Keep H in the competition build.
This is a separate experiment from B064-FINAL against 0.6.3.

The trial network SHA-256 is
`afb37780211323c30ee2381c6191672cbcb0938ba417396397fcf12c77f535ab`.
The training data, experimental weights and PGN are separate from the
match package. To reproduce the fit on those files, use Python with NumPy
and a fresh output path.

```bash
python harness/nnue/refit_output.py net/machete.nnue data/064b-train.bin data/064b-hold.bin refit.nnue
```

## Offline checks

**B064-GATES** on Linux x86-64 used Mach 7.0.0 and the pinned std 10.1.1
and json 0.1.0 dependencies. The debug and release runs each passed all
83 engine tests. The binpack artifact passed 35 tests including shared
modules. The command-line bench is `bench depth 8 nodes 131342`. A fresh
release build matched the tested executable byte for byte.

- All six published perft counts and 330 random positions against
  python-chess passed (300 at depth 2, seed 11 and 30 at depth 3, seed 12).
- All 21 mate puzzles and the protocol harness passed. Four additional
  mate regressions passed with the network loaded at eight threads.
- Candidate H agreed exactly with the NumPy reference on 183 positions.
  AVX2 and SSE2 agreed on all four depth-12 searches. WDL and DTZ matched
  the 1,305 available three- and four-piece Syzygy reference positions.
- Built Windows x86-64, Linux x86-64 and ARM64, and macOS x86-64 and ARM64.
  Only Linux x86-64 was executed. The full Windows `check.sh` suite, five-piece
  tablebase fixtures and a live Lichess session were not run.

Rebuild from a recursive checkout and run the offline smoke test on the
match host. Adjust the target and suffix for the host. Use `python-chess` for
the offline test. Only the optional `--lichess` mode also needs `PyYAML`.

```bash
mach fmt --check .
mach test . --profile debug
mach test . --profile release
mach test . -a binpack --profile release
mach build . -t '*' --profile release -a machete
exe=out/windows-x86_64/release/bin/machete.exe
cp net/machete.nnue "$(dirname "$exe")/"
python bot/preflight-064b.py "$exe"
```

A missing network causes a fallback to classical evaluation. The smoke
test (B064-OFFLINE) checks the SHA-256 and the engine's reported `EvalFile`, verifies its
native UCI defaults, and probes all four clock formats plus a zero clock.
It caps the longer probes at depth 12 to keep startup short.

**B064-TIME** separately ran uncapped UCI probes, using eight threads,
512 MB and the optional bot settings. From the start position the first search took
2.39 s at 1+0, 11.33 s at 3+2, 33.65 s at 10+5 and 35.50 s at 30+0.
An immediate reply matching the ponder move at 1+0 produced a legal
next move in 1.73 s. These are individual move checks on one machine.

## January 1, 2027 · offline evaluation

The two entrants play 200 offline games across Lichess-style time classes.
The result informs the choice of a future Lichess candidate. The local
match director launches the UCI executable with its adjacent H network.
No bot client, credentials, online service, challenge or server quota
is involved. The optional book is external to the engine.

The organizers set the exact clocks and hardware. The following is one
possible distribution. Each pair uses the same starting position with colors
reversed. Keep the clocks in seconds when passing them to the referee.

| Format | Example clock | Referee argument | Pairs | Games |
| --- | --- | --- | --- | --- |
| Bullet | 1+0 | `60+0` | 25 | 50 |
| Blitz | 3+2 | `180+2` | 25 | 50 |
| Rapid | 10+5 | `600+5` | 25 | 50 |
| Classical | 30+0 | `1800+0` | 25 | 50 |

If using [the repository referee](../harness/referee.py), supply absolute
Windows folders containing each entrant's `machete.exe` and `machete.nnue`.
It pins one thread and 128 MB hash per side. It does not load the bot YAML.
Run each clock with its own output file, use distinct opening sets if desired,
and verify every pair and any forfeits in the saved JSON before pooling.
The [neutral referee](../harness/referee.py) and opening fixtures are unchanged.
For another match director, use identical resources and the agreed rules
on pondering, books, and local tablebases. Preserve the PGNs and report
each time class separately.

## Optional later Lichess testing

Only use the following profile when testing a separate bot installation
after the offline comparison. Use `--lichess` with the smoke test to exercise
its UCI settings and validate the optional book locally.

1. Copy the correct binary and the adjacent network to
   `engines/machete-064b/` under a dedicated [lichess-bot](https://github.com/lichess-bot-devs/lichess-bot)
   install. Keep the token in the private client configuration.
2. Apply [competition-064b.yml](../bot/competition-064b.yml) over a clean
   default config. Replace `challenge` and `engine.uci_options` entirely.
   For a private test, set the placeholder to the test opponent's username.
   Keep the assigned directory and use `machete` on Unix. Make the binary
   executable if the archive tool dropped its mode. The template defaults
   to casual standard games with one slot, no matchmaking and no resigns.
3. Verify that no client patch, stale `avoid.json`, extra go commands,
   `EvalFile`, cloud analysis or rating-specific options override the
   intended settings. The client's 2,000 ms clock reserve is separate
   from the engine's 150 ms move overhead. Recheck both against actual
   latency. The profile uses pondering and the Lichess exact online
   endgame service with at least 30 s left and at most seven pieces.
   Set `SyzygyPath` to local WDL/DTZ files if installed. Tables are external.
4. For bullet only, consider copying `bot/machete-064b.bin` beside the
   executable and enabling `engine.polyglot.enabled` in a separate profile.
   It defaults off. Repeating one line against the same opponent carries
   risk, and its match strength is unmeasured.

## Optional opening preparation

[prepare_openings.py](../harness/prepare_openings.py) starts from the
initial board plus common first moves and replies. All choices come from
Machete with H and a fresh game per position. The search follows six
plies from each seed with an eight-million-node limit per position,
one thread and 32 MB per worker. Keep a legal move only if it agrees
with the top move at both of the last two consecutive completed depths
and the last depth reaches at least eight. The [search log](../bot/machete-064b.tsv)
includes rejected moves, FEN, scores, depths, nodes and file hashes.
B064-PREP initially kept 90 of 95. B064-BOOK repeated the preparation
with the final executable, retaining 88 of 91 positions. The new choices
changed which positions were reached. For a fresh run submit this command as the
payload of a `--kind data` queue job from the repository root.

```bash
python harness/prepare_openings.py ../final/machete --workers 8 --nodes 8000000 --plies 6 --out bot/machete-064b.bin
```
