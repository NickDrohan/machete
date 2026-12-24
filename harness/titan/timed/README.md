# Search, move generation and position code, 24 December 2026

Six commits on 917a793. **Sustained throughput rises 5.1% and every search tree is the same.** On the timed sequences Titan goes from 87.0% to 91.4% of P14. The network, its kernels and the version are untouched.

**What is merged.** While these were being finished, integration took a snapshot of the first five (up to `make`, c5ae7e4) with Gemini's kernels. That branch, 6d26a4e, is **6.6% faster than 917a793 (+6.0 to +7.2%) and at 93.1% of P14** ([run](raw/sustained-merged.json)), with the same trees on the same 842 searches. What was left of this work, the last commit and the removal of a shortcut the snapshot still has (`drop_pruned`), was measured again on top of it: −0.20% ± 0.16 ([three at once](raw/merged-3.json)), +0.57% ± 0.07 ([two at once](raw/merged-1.json)), and with the shortcut kept +0.02% ± 0.08 ([run](raw/merged-2.json)). That is no gain, so no further engine change is proposed. The rest of this page is about the six commits on 917a793, as they stood at b87d06a.

| Measure, i5-8500B, one thread, 64 MiB hash | Baseline | Six commits | Change |
|---|---:|---:|---:|
| [sustained.py](../sustained.py), [first run](raw/sustained-1.json) | 1,148,426 nodes/s | 1,208,440 nodes/s | **+5.23%** (+4.90 to +5.58) |
| the same, [second run](raw/sustained-2.json) | 1,144,923 nodes/s | 1,201,308 nodes/s | **+4.92%** (+4.40 to +5.45) |
| P14 in those runs | | 1,322,738 / 1,314,702 | |
| [Cycles at fixed nodes](raw/final.json), two engines at once | 3,676 a node | 3,525 a node | +4.12% ± 0.13 |
| 6 threads, 256 MiB, 16 positions | 5,231,475 nodes/s | 5,549,025 nodes/s | +6 to +8%, wide spread |

The laptop was playing a match and was not used. RabbitPC ran no engine. Speed on ARM64 and with a larger table is not measured.

## What each commit is worth

Cumulative, [18 rounds](raw/steps.json), every build at once with two others, against the baseline:

| Commit | Speed | Instructions |
|---|---:|---:|
| A move's score carries its place in the list, and `pick` is one vector maximum | +2.70% ± 0.35 | −4.2% |
| 16-bit history, one lookup of the rows | +3.16% ± 0.30 | −5.1% |
| Table entries of 48 bits, the kept evaluation in the room they leave | +3.96% ± 0.25 | −3.5% |
| Continuation rows prefetched before generating | +3.67% ± 0.29 | −3.1% |
| `make` works out the key first and asks for the table line at once | +5.55% ± 0.50 | −4.1% |
| Quiescence with no capture left, or one, orders nothing; plain `unmake` | see below | |

Leaving one out of the finished set, [36 rounds](raw/loo1.json): the prefetched rows are worth +0.38% ± 0.21 there, though they did not show above. The last commit measured +0.43% ± 0.28 on its own.

## What lost or did nothing

Each was built and timed on the Mac, and every one searched the same tree. Please do not repeat these without a new reason.

| Idea | Effect |
|---|---:|
| Ask for two children's table lines at once, so that their address translations overlap | −1.1%, and −0.7% with the cheap `pick` |
| The kept-evaluation table at 64 K, 256 K or 1 M entries | −0.2 to −0.4%, noise |
| Work out an exchange only when the capture reaches the top of the list | −0.31% ± 0.14 |
| Score a piece's moves as a run, looking the piece up once | −0.53% ± 0.16 |
| Pawn moves written without branches | −0.22% ± 0.25 |
| The capture flag of a move without a branch | 0 |
| One branch for each piece kind in the exchange's search for the cheapest attacker | −0.4% |
| Two target squares a turn in move generation | −0.38% ± 0.08 ([36 rounds](raw/loo2.json)) |
| Everything a node keeps by ply in one record on one line | 0 ([left out: +0.24% ± 0.24](raw/loo1.json)) |
| Take all the quiet moves pruning will skip out of the list in one pass (`drop_pruned`, in integration) | +0.2%, noise, for 45 lines |
| Two or four remembered boards for each king zone | −1.3 / −1.0% |

Notes for the owners of other parts:

- **Refresh cache (Gemini, Astra).** 0.42 halves are refreshed a node with 5.46 rows each. Starting from the nearest of 2, 4, 8 or 16 boards, and overwriting it only when 3 rows or fewer changed, would need 9, 17, 23 or 27% fewer rows. As built here the 4 KiB copy into the new place costs more than that. A kernel that reads one half and writes another would not need the copy.
- **Table regions (Astra).** With the high bits of the bucket taken from pawns and kings only, a subtree stays in one 64th of the table and its translations stay cached. It measured +0.5 to +1.7% at 64 MiB and nothing certain at 512. It changes which positions share a bucket, so it is not exact. Not pursued.
- **Large pages.** The address translation of the table line is the largest single wait outside the kernels, 6% of samples, but see the next section. The Mac refused every 2 MiB page (no contiguous memory), so what they would give is unknown.

## Changes to the search itself

Kept apart, and none proposed.

- **Moves in stages** (branch `claude/titan-staged`). 64% of the main nodes that generate moves are over before any quiet move ranked by history is needed, so generating those only then makes a node 2.04% ± 0.10 cheaper. But the search needs 2.5% more nodes to depth 11 (600 positions), because the quiet moves are then ranked by the history that the first moves have just changed. With ties in their old order it is the same, 2.6%. A net loss. No games were played.
- **Skipping the network where material decides.** Taking the parent's evaluation and what was just captured as an estimate, only 2.5% of quiescence evaluations stand 200 centipawns clear of beta, and 0.5% stand 300 clear. Worth less than 1%, and not built.

## A wait is not a saving

The profile put 11% of the samples at the prefetch in `make` and the two probes. Asking for two lines at once brought that down to 7%, and ran 1.1% slower: while the oldest instruction waits, the processor has already done much of the work behind it. What paid was shortening chains of dependent work and branches that cannot be guessed (`pick`), and having the address earlier (`make`).

## Checks

- 842 searches with the same depths, scores, node counts, lines and moves as the baseline: 512 positions at 20,000 nodes (AVX2), 256 at 10,000 (SSE2), 16 at 1,000,000. The table's layout is new, so also with it overflowing: 24 positions at 300,000 nodes with a 1 MiB table, 24 with 4 MiB, 10 at 1,000,000 with 16 MiB. The engines' order was reversed in half of these runs.
- 102 unit tests, debug and release. New: `pick` against a plain selection sort with ties, negative scores and every list length; entries and kept evaluations sharing a bucket.
- [titan_parity.py](../titan_parity.py): 5,208 checks on each of the AVX2 and SSE2 paths, no mismatch.
- All five targets build.

`pick` uses SSE4.1 on x86-64. The targets already ask for popcnt, which came with SSE4.2, so no processor loses support.

## Repeat it

```sh
python cycles.py titan.nnue ../fresh-results/mac-sustain.json 30 ./baseline ./candidate --at-once 2 --output raw.json
clang -O2 -dynamiclib -o sample_pc.dylib sample_pc.c
python hot.py record ./candidate titan.nnue ../fresh-results/mac-sustain.json out.pcs
python hot.py show ./candidate out.pcs machete.position.make
```

[cycles.py](cycles.py) resolves about 0.2% in two minutes on a Mac that is not idle, and says why it is built as it is. The book positions were one random ply from each game of a 600-game match, through `speed --book`.

| Binary (darwin-x86_64, release, Mach 8.24.3) | SHA-256 |
|---|---|
| Baseline, 917a793 | `02dc585727cbe731fa0a9d796c07fb4f990fca70b4067c88f0a492e23a0ee065` |
| The six commits, b87d06a | `e1a402983bad85fbbdb83bb888b2ed928f291ea0c51ae79fb14bbe5297b6ba1b` |
| Baseline with the final node count | `3f0aba9c71ac1a67e7cd5a45feb79793baeb41559339eaa61036f04f597c5a68` |
| Integration, 6d26a4e | `7650fd6837e3a7911ccf259ebadb7cd4de90330269e9e3ee2fcdc36b973d2d2b` |
| The six commits with the final node count | `d376fc9e79ed4ed55f8b9b9726e8fd312a2ef6f2165b5acc36b1e19e2cb483c0` |
