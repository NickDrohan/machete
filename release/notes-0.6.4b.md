# Machete 0.6.4b · January 2027 match candidate

The branch starts at [0.6.3](https://github.com/NickDrohan/machete/commit/9a1a299240a1709da52bd1c274d35ccbeab29fef).
It keeps Machete's Mach search and its own phase-aware 1,024-wide network.
No new teacher labels, external search engine, cloud analysis or distillation
were used. This is a competition branch. It has no live deployment or tag.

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
or at full Lichess clocks.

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
match host. Adjust the target and suffix for the host. Python needs
`python-chess` and `PyYAML` for the smoke test.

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
test checks the SHA-256 and the engine's reported `EvalFile`, replays the
book decisions, and probes all four clock formats plus a zero clock.
It caps the longer probes at depth 12 to keep startup short.

**B064-TIME** separately ran uncapped UCI probes, using eight threads,
512 MB and the match options. From the start position the first search took
2.39 s at 1+0, 11.33 s at 3+2, 33.65 s at 10+5 and 35.50 s at 30+0.
An immediate reply matching the ponder move at 1+0 produced a legal
next move in 1.73 s. These are individual move checks on one machine.

## Match setup

The intended start is **January 1, 2027**. Use a dedicated Lichess **bot**
account and [Bot API](https://lichess.org/page/fair-play). The
[server limit](https://github.com/lichess-org/lila/blob/master/modules/bot/src/main/BotLimit.scala)
counts starts for both accounts and allows 100 bot games per day.
A 200-game series needs at least two quota windows. Leave room for other
games and aborts, obey either account's wait time and resume only once
both can play. Do not assume a midnight reset.

Proposed schedule if the organizers have not specified clocks yet.
Play 25 rounds of four color-swapped pairs from the standard starting
position. Each round contains one pair at each of 1+0, 3+2, 10+5
and 30+0 (minutes plus seconds per move), for 50 games per
[time class](https://lichess.org/faq#time-controls). Rotate the first
color and retain the PGNs. A single game slot means the longer clocks
can take several days. The external match director must count games
and stop after 200 completed games. The profile only accepts challenges.

1. Copy the correct binary and the adjacent network to
   `engines/machete-064b/` under a dedicated [lichess-bot](https://github.com/lichess-bot-devs/lichess-bot)
   install. Keep the token in the private client configuration.
2. Apply [competition-064b.yml](../bot/competition-064b.yml) over a clean
   default config. Replace `challenge` and `engine.uci_options` entirely.
   Set the opponent placeholder to the exact confirmed bot username.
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
