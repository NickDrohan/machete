# Improving Titan search speed

Use a clean tagged build as the reference. For a pure performance change, preserve the search tree, scores, node counting, evaluation and move choices. Report search changes separately. The benchmark compares identical fixed work, including the final incomplete iteration in elapsed time. It alternates order, warms both engines, checks network error handling, and rejects divergent traces. A faster reported NPS can hide a change in work done.

## Reproducible Linux checks

Start at the repository root after following the build instructions. Use Python 3.11 or newer. The generator makes 4,096 legal test fixtures with a fixed seed, independently of the training set. It uses the validation row format only for compatibility. These are parity fixtures and do not measure prediction quality.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install chess==1.11.2 numpy
python harness/titan/make_fixtures.py
cp out/linux-x86_64/release/bin/machete ./reference
# Edit the source, then build the candidate.
mach build -p release -t linux-x86_64 .
cp out/linux-x86_64/release/bin/machete ./candidate
python harness/titan/titan_parity.py machete.nnue --engine ./candidate --validation fixtures.npy --output candidate-parity.json
python harness/titan/bench.py machete.nnue --base ./reference --fast ./candidate --nodes 100000 --rounds 8 --output avx2.json
python harness/titan/bench.py machete.nnue --base ./reference --fast ./candidate --nodes 100000 --rounds 8 --sse2 --output sse2.json
```

Use an AVX2 host with idle physical cores. Pin the benchmark with `--cpu N` if needed. Use fresh output filenames. The default roots cover the eight phases. Add a local `--book openings.epd` for more coverage. The parity reader independently computes integer scores, checks both accumulator paths and exercises special moves and phase changes. No separate neural library is needed.

## Test on the clock

The commands below use an opening file you supply. Use at least 128 distinct legal starts. Keep the book fixed between arms. Separate fresh confirmation openings from tuning positions. No Lichess login is involved.

```sh
python harness/titan/arena_v.py --out trial --engine-a ./candidate --engine-b ./reference --name-a Candidate --name-b Reference --a machete.nnue --b machete.nnue --workers 2 --hash 64 --book openings.epd --pairs 128 --base 4000 --inc 40
python harness/titan/arena_v.py report trial
```

Repeat with a new output folder and `--nodes 40000` in place of the base and increment for a node-limited control. Times above are milliseconds. Both colors of an opening are one sampling unit. Preserve flags, time losses and load errors. A short run cannot establish long-clock strength. The earlier study PGNs are useful for debugging, but those starts have already been inspected.

On Windows and macOS the arena starts fresh Python workers without CPU pinning. Keep `watchdog_uci.py` beside the scripts. Each worker runs two engines, which alternate turns. Leave enough memory for two loaded networks and both hash tables per worker. On Linux the harness pins workers to separate physical cores when the OS exposes affinity.

For independent matches on two hosts, use the same opening book, seed, exclusions, players, settings and network hashes. Give each host a disjoint range using `--start` and `--pairs`. Collect each complete match directory and run the following command.

```sh
python harness/titan/combine_hosts.py mac-run laptop-run new-report
```

The report resamples whole pairs within each host, checks for overlapping positions, and preserves each host's NPS separately. The clock measures elapsed time from sending the search command through the best move. The node count comes from the last complete search iteration that the engine reported.

## Measure the gap to P14

Use the P14-compatible executable alongside its own network. Run this on a quiet host after timed games finish.

```sh
python harness/titan/headroom.py ./p14 p14.nnue ./candidate machete.nnue budget.json --nodes 100000 --rounds 6 --book openings.epd
```

This comparison alternates the engines on each root and measures wall time for a requested node budget. It includes time spent on the last incomplete iteration. The P14 and Titan trees differ, so compare their throughput here and use `bench.py` separately to check identical work between Titan builds. A ratio above 1 means Titan finished the same budget faster. Interpret budget NPS only on positions that reach the limit. Forced mates and immediate terminal positions can shorten a run.

## Where to look

| Question | Entry points |
|---|---|
| Is work repeated after a cutoff? | [search.mach](../../src/search.mach), static evaluation, quiescence, null moves and transposition hits |
| How far back is a ready accumulator? | [nnue.mach](../../src/nnue.mach), materialise_bank, carry_side and carry_fused |
| How often does a new king or material bank force refresh? | [position.mach](../../src/position.mach), [eval.mach](../../src/eval.mach), refresh_side and its bitboard differences |
| What is the cost of moving 4 KiB per feature row? | [kernels.mach](../../src/kernels.mach), column updates, carries and SCReLU output |

**Update:** the branch after 0.7.0 searches the same trees about a third faster on an Intel Core i5-8500B. [SPEED.md](SPEED.md) has the measurements, what each step is worth, and the ideas that lost.

The 0.7.0 build caches each perspective and applies the changed piece columns in pairs. A later experimental cache checked the side and 12 bitboards before reusing a raw NNUE score. It measured a 1.025× fixed-work ratio on an Intel Mac over 32 comparisons. That small effect does not close the speed gap. A separate half-width readout fit lost 7 wins to 90 losses with 31 draws against P14. Neither experiment is enabled here.

A useful contribution includes the exact commit, Mach version, CPU model, affinity, compiler profile, network digest, hash size, root-level measurements, parity report and paired game results. For cache changes, cover reloads, separate worker stacks, transpositions, en passant, promotions, castling and both sides crossing a mirror boundary. Report the extra memory per worker.
