# Machete 0.6.4b on Mach 8

The reference is [the first 0.6.4b build](https://github.com/NickDrohan/machete/commit/2afa8e247b439b001d89f24833cfb71ae43c4cc1).
Both sides used Machete's H network and the same search parameters.
The new Linux x86-64 binary runs on the portable target. It selects AVX2
at runtime and retains the existing fallback.

## Why test the compiler

The [December 17 Mach benchmarks](https://machlang.org/performance/?run=ubuntu-latest+gcc+baseline)
report relative runtimes against GCC -O3 on an EPYC 7763. Mach 8.17.1
averaged 0.72 times the C runtime across 28 code generation tests and 1.08
times across 13 application workloads, using geometric means. The project
publishes the [benchmark source](https://github.com/briar-systems/mach-bench).
The following measurements compare Machete builds directly.

## Changes

- Build with Mach 8.17.1, std 10.20.1 and json 0.4.0. The binpack tool
  reads the root from the new JSON document type and passes key lengths.
- Align network arrays and the thread stacks to 64 bytes. The 1,024-wide
  layout makes each accumulator slot a multiple of the line size.
- For an ordinary move, toggle the two squares together and update the
  mailbox and Zobrist key once. Captured pieces are already removed.
  Castling and promotion retain their own paths.
- Record deltas in the fresh child slot. Every such slot has both halves
  deferred. Remove the unused shared rebuild counter. Fuse the two or
  three deltas only when their signs match, with the general path for
  other sequences.
- Fold one AVX2 load per vector into the signed maximum with zero. The
  generated source comes from `python harness/nnuegen.py --hidden 1024`.
  Network weights, rounding, clipping and search policy are unchanged.

## Fixed-depth measurements

Linux x86-64, AMD EPYC 9V74, single logical CPU 3, one search thread,
32 MB hash, Repertoire 0, no book or tablebases. Every engine warmed up
at depth 6. Each position began a new UCI game. The runner rotated engine
order each round and then reversed it. Both columns are the ratio of the
reference's total time to the candidate's for the same work. Higher is
faster. Wall time includes UCI and Python overhead. CPU time covers the
engine process. Variation between rounds includes host scheduling noise.

| Experiment | Positions | Rounds | CPU throughput | Wall throughput |
| --- | --- | --- | --- | --- |
| M8-SWEEP, compiler + dependencies alone | 5 at depth 13 | 4 | 1.071× | 1.069× |
| M8-COMBO, compiler + dependencies alone | 12 at depth 12 | 4 | 1.087× | 1.083× |
| M8-COMBO, plus alignment | same | 4 | 1.150× | 1.153× |
| M8-COMBO, plus move updates and deferred recording | same | 4 | 1.204× | 1.200× |
| M8-COMBO, full portable build | same | 4 | 1.250× | 1.242× |
| M8-COMBO, compiler only with x86-64-v3 | same | 4 | 1.187× | 1.188× |
| M8-CHECK, full portable build | 24 at depth 12 | 3 | 1.142× | 1.128× |

M8-CHECK used a second seed. Three starts also appeared in M8-COMBO.
The two samples used 2,237,390 and 5,974,019 nodes per pass respectively.
The full comparison checked every reported iteration's depth, cumulative
nodes, score and complete principal variation, and checked each best move
against the last variation. All 144 and 288 iterations per pass agreed.
These observations cannot prove that every possible position is identical.

With AVX2 off, M8-FALLBACK matched 60 iterations and 1,250,242 nodes
per pass on five positions at depth 12. Throughput ratios were 1.108×
by CPU and 1.104× by wall time over two rounds.

## Reproduce the comparison

Use separate installs with a copy of H beside each executable. Install
python-chess and psutil. Choose an idle CPU appropriate for the host and
a fresh job ID. With the normal queue runner active, submit a run from the
repository root. Windows users can omit `taskset -c 3` and use the .exe paths.

```bash
python harness/jobqueue.py submit --team owner --id M8-REPLAY \
  --change "Replay portable speed comparison" --predicted - \
  --test "Mach 8 H" --against "2afa8e2 H" --tc d12 -- \
  taskset -c 3 python -u harness/trace_speed.py old/machete new/machete \
  --depth 12 --rounds 3 --sample 24 --seed 20270101
```

M8-COMBO used `--depth 12 --rounds 4 --sample 12 --seed 1701`.
M8-FALLBACK used `--depth 12 --rounds 2 --no-avx2`. Replays compare the
two published builds. The development runs included intermediate builds
in the rotation, so timings will vary. The M8-CHECK reference trace
SHA-256 was `44d8d36064806b47fe74f38b9efc4f47ebf9c901044be02e4abb5086e7f2729f`.

## Release checks

M8-GATES passed 26 checks locally with Mach 8.17.1, including 84 engine
tests in each of debug and release and 36 binpack tests. The added test
covers slot reuse, captured-piece ordering, occupancy, key and rollback.
The fresh release binary matched the timed candidate byte for byte.
Bench remained 131,342 nodes. All six perft fixtures, 330 random perft
comparisons, 21 puzzles, the UCI protocol checks, 183 NumPy comparisons,
four paired kernel searches and 1,305 Syzygy probes passed. The offline
smoke test loaded H and passed four more mates and five clock probes.
Both the engine and binpack tool built for all five targets. Only Linux
x86-64 ran here. Hosted CI, a clean online dependency pull and execution
on the match host remain unverified.

SHA-256 for the new Linux x86-64 executable is
`91c39742b36581a160e183e3ca9ec10246b401ad17f555a45403a8427e6af4bd`.
H is `df10ffa5b69ba19fa2ff5b7bc4de96260988564e0230352ffc8eac2569fa48a1`.
The [older release notes](../notes-0.6.4b.md) describe the original
Mach 7 build and its network selection.

M8-TRACE exercised the published comparison tool against the original
Mach 7 build over the five default positions at depth 13 for four rounds.
The same 65 iterations and 2,167,799 nodes per pass gave 1.181× CPU and
1.178× wall throughput. The paired median wall ratio was 1.152×.

## Playing strength

Both clock matches use 200 openings from balanced_200.epd, once per color.
There are eight simultaneous games, one thread per engine, Repertoire 0,
no move book, no pondering and no tablebases. The harness allows 100 ms
clock tolerance. Approximate 95% Elo margins use the pair as the unit in
[referee.py](../../harness/referee.py). A speed ratio has no fixed Elo value.

**M8-CLOCK** compared this build to the previous 0.6.4b with H on both
sides at 1+0.01, 128 MB hash, without a ply cap. The candidate scored
196.5/400 with 49 wins, 295 draws and 56 losses. All games ended normally.
The pair counts for 0, 0.5, 1, 1.5 and 2 points were 2/44/117/33/4.
The paired estimate of −6 ± 17 Elo leaves the direction uncertain.
The result supports neither a claim of increased playing strength over
Mach 7 nor a conclusion that Mach 8 is weaker. The previous build remains
available for comparison at the commit linked above.
