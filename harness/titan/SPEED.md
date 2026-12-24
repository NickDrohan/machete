# Search speed after 0.7.0

Measured on the eight search commits that 0.7.1-rc.1 merged. Its own additions are in the tools, not in the engine.

The same search, faster: on every position and at every node limit tried, the released 0.7.0 and this branch print the same depths, scores, node counts, lines and moves. Only the clock differs. The network file is unchanged.

## Results

| Machine | Path | Work | Released 0.7.0 | This branch | Ratio | Same tree |
|---|---|---|---:|---:|---:|---:|
| Intel Core i5-8500B, macOS | AVX2 | 100,000 nodes, 5 rounds | 817,488 nodes/s | 1,103,958 nodes/s | **1.352** (1.267 to 1.443) | 16/16 |
| Intel Core i5-8500B, macOS | SSE2 | 60,000 nodes, 2 rounds | 214,881 nodes/s | 274,970 nodes/s | **1.284** (1.120 to 1.556) | 16/16 |
| Intel Core i5-8500B, macOS | AVX2, 6 threads | 100,000 nodes a main thread, 2 rounds | 4,816,153 nodes/s | 6,376,213 nodes/s | **1.315** (1.169 to 1.636) | not comparable |
| Threadripper 2920X, Windows | AVX2 | 100,000 nodes, 4 rounds | 666,792 nodes/s | 916,206 nodes/s | **1.376** (1.246 to 1.506) | 16/16 |

One search thread, 64 MiB hash (256 MiB with 6 threads), release profile, Mach 8.24.3, std 10.20.1, no affinity on macOS. Ratios are the geometric mean over sixteen positions of the fastest round of each; the brackets are the lowest and highest position. The network is checkpoint 36, SHA-256 `dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328`. The released macOS binary is SHA-256 `c5f634d8b1fcfa19c2b05453700df2b3a5e9220bb113ec8c5c07a59d464d1eb2`, this branch's `a836fdbec8e9fc59cd1bd252e5abfc07b364f8942e35da8f50fa0d7dd4bd11f6`. With several threads no search repeats, so that row counts work and proves nothing about agreement. The Threadripper run was made between two of the bot's games on a desktop in use, so trust its ratio and not its nodes/s.

### On the clock

This branch against the released 0.7.0, both with Titan: 600 games, 300 openings with colours reversed, 4 seconds plus 40 ms a move, one thread, 64 MiB hash, three games at a time on the i5-8500B.

| Wins | Draws | Losses | Score | Elo, 95% interval over whole pairs | Losses on time |
|---:|---:|---:|---:|---:|---:|
| 74 | 497 | 29 | 53.75% | **+26** (+14 to +38) | 0 |

The opponent is the same network a third slower, so this is the worth of the speed at a fast clock and no rating against others. Longer clocks usually pay less for the same ratio.

### 0.7.1-rc.2, with the dual-perspective sweeps and the move generation work added

Three engines in the same runs on the i5-8500B, each against the released 0.7.0:

| Work | This branch | rc.2 | Same tree, both |
|---|---:|---:|---:|
| 16 positions, 1,000,000 nodes, AVX2 | 1.297 | **1.369** | 16/16 |
| 512 positions, 20,000 nodes, AVX2 | 1.337 | **1.398** | 512/512 |
| 256 positions, 10,000 nodes, SSE2 | not run | **1.378** | 256/256 |
| 16 positions, 6 threads | 1.315 | **1.380** | not comparable |

The 512 positions are one random ply from each of the match's games, from 2 kings and a few men to full boards. The AVX2 and SSE2 runs over them shared the machine, so they are there for the trees more than for the ratios.

## What changed, in the order of the commits

Each step was measured alone on the machine above or on a Threadripper 2920X, and kept only if it gained.

| Step | Why it is faster |
|---|---|
| Kept evaluation outputs | A quarter of the evaluations in a 100,000 node search are of a position evaluated before, a fifth in a 1,000,000 node one. One 64-bit word holds 48 key bits and the score, the index the other 22, so a hit matches the whole key. |
| Two prefetches in `make` | The table bucket and the kept output are a miss nearly every time, and there is a move's work to do before either is read. |
| Weight rows on page boundaries | A row is 4,096 bytes. Off a boundary each one touched two pages. |
| Carry and read out in one sweep | The SCReLU sum is taken from the registers the new half is still in: one pass over 4 KB where there were two. |
| Refresh by tiles | A refresh applies 5.2 rows on average. A 256 byte tile now stays in registers while all of them are applied, and is read out before it leaves. |
| A frame per ply for move lists | Mach zeroes every `var`. The move, score and quiet lists were zeroed at each node. |
| Bit scans as intrinsics | A function with inline assembly is never inlined. `std.math.bits` compiles to the instruction. |

**Memory:** 32 MiB for the kept outputs, once for the process and not per thread, and about 0.15 MiB per search thread for the frames.

**Processor:** the x86-64 targets now declare `popcnt` in `mach.toml`, so the compiler may use it anywhere. 0.7.0 already executed it unconditionally in its population count, so no processor loses support. Processors without AVX2 still get the SSE2 kernels.

## What was tried and left out

| Idea | Effect | Machine |
|---|---:|---|
| Keep the parent's board in the refresh cache | -2.6% | i5-8500B |
| Branch-free move picking | -1.5% | i5-8500B |
| Prefetch weight rows inside the sweep, 512 bytes ahead | -1.9% | i5-8500B |
| Prefetch the second half's rows during the first, 64 lines / 16 lines | -3.9% / -0.4% | i5-8500B |
| Prefetch the moved piece's rows in `make`, 16 lines / 4 lines | -2.2% / -0.8% | i5-8500B |
| Magic attacks inlined | +0.4%, noise | i5-8500B |
| Kept outputs 1M or 16M entries in place of 4M | +0.2% / +0.1%, noise | i5-8500B |
| x86-64-v3 build | +1.2%, and it stops older processors | i5-8500B |
| 8-bit weights | not lossless: 82.6% of the rows hold a value past 127 | |

## How it was checked

- `titan_parity.py`, unchanged, on the Windows x86-64 build: 5,464 checks on each of the AVX2 and SSE2 paths, no mismatch, network reload included. Validation and audit files were those of the 0.7.0 study. It ran before that script had its portable watchdog, through a wrapper that supplied the missing `SIGALRM`.
- 99 unit tests pass in debug and in release on macOS x86-64. Four are new. One plays 32 random games, over 4,000 positions with captures, promotions, castling, en passant and bank changes, and holds every evaluation to one worked out from the board alone. Three faults planted in the kernels were each caught.
- The perft counts of `fixtures/perft.epd`, the mate fixtures, and 100 random positions against python-chess pass on Windows x86-64. All five targets build.
- CI runs the unit tests natively, debug and release, on Linux x86-64, Linux ARM64 and Windows x86-64. ARM64 speed is not measured, and Titan itself has not been run there.

`bench` in the engine reads no network: it times the hand-written evaluation. Its count is 126169 in the released 0.7.0 and here, and `fixtures/bench.expected` still says 131342, from before 0.7.0. This branch leaves that file alone.

## Repeat it

```sh
mach build -p release -t linux-x86_64 .
mach build -p release -t linux-x86_64 -a speed .
out/linux-x86_64/release/bin/speed machete.nnue --nodes 100000 --rounds 5 ./released ./candidate
```

[speed](../../src/tools/speed.mach) takes about 20 seconds, compares the whole trace and exits 3 if a tree differs. `--option Avx2=false` times the other path and `--threads N` a pool, whose node limit is the main thread's alone. `--book positions.fen --count 512 --nodes 20000 --rounds 1` takes the positions from a file: use it to show that two builds agree before timing them.
