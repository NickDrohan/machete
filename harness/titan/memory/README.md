# Titan memory experiments, 24 December 2026

Keep the current output and refresh caches. Five experimental builds preserved the search traces on this screen. None established a throughput win. The next candidate worth timing on x86 is a dedicated refresh path for **two rows added and two removed**. This pattern appeared 556,530 times, or 43.3% of all refreshed halves. One, two or three rows on each side together account for 69.1%. See the [complete insert and removal histogram](mix.json).

## Where Titan reads weights

We ran the six sequences in [the timed study](../fresh-results/mac-sustain.json) at 40,000 nodes per root with one thread and 64 MiB hash. We kept history within each sequence and repeated two sequences with ucinewgame before each position. Across all 96 comparisons the instrumented engine matched the unmodified engine’s depth reports and best moves after stripping elapsed time and NPS. The second trace captured board masks and matched all five event counts on each warm root. The output cache clears on ucinewgame. The refresh cache survives until a network load, so the replay includes the intervening cold controls.

[Warm totals](aggregate.json) span 72 roots, 2.88 million nodes and 2,443,761 evaluator requests. The 32 MiB direct table supplied 678,308 hits (27.76%). A same-size two-way FIFO simulation gained 1,225 hits (0.05 percentage points). The simulation reproduced the actual direct-table hit count for each group.

Of 12,549,112 logical feature-row reads, 6,838,826 came from 1,285,070 refreshed halves. Each 4 KiB row is one page when aligned on a 4 KiB system. Across the run, 996 rows accounted for half the accesses and 6,556 for 90%. Phases 1 and 2 together generated 61.2%. Hardware cache misses and DRAM bandwidth remain unmeasured. The ARM portable path and x86 fused path can perform different physical loads.

[Nearest-board replay](alternates.json) estimated 6,286,658 refresh reads using the closer of two recent distinct boards per orientation, or 5,321,850 with eight. Keeping extra vectors, comparing masks and copying 4 KiB per replacement can consume the savings. Splitting by opponent king file increased reads. [Details](split.json).

## Performance screen

The Raspberry Pi 5 used Mach 8.18.0, Linux ARM64 and Titan checkpoint 36 on baseline 917a793. An unrelated job used about two cores. These low-priority, unpinned timings are exploratory. They cannot establish x86 throughput or playing strength. Each comparison rotated engine order, replayed 72 roots at 20,000 nodes and checked the depth trace and best move. The intervals resample the six game sequences 10,000 times.

| Change | Relative throughput | Descriptive 95% interval |
|---|---:|---:|
| 8 MiB direct | −0.96% | −4.28 to +3.51% |
| 64 MiB direct | −1.89% | −5.12 to +1.72% |
| 32 MiB two-way FIFO | −3.81% | −8.16 to −0.09% |
| Two boards, copy threshold 4 | +0.39% | −3.40 to +3.22% |
| Two boards, copy threshold 6 | +0.74% | −0.94 to +2.53% |

[Table samples](screen.json) · [Board samples](near.json) · [Per-root profiles](profile.json) · [Binary hashes](engines.sha)

Each two-board prototype adds about 68 MiB of address space across all thread slots. It prefers the latest board within two changed rows. Otherwise it compares both entries and may preserve the source with a copy. The offline nearest-board simulations use different replacement rules, so their counts are estimates for those policies only.

The [separate check](holdout.json) used the 24 unique starts from the fresh 16+0.16 match. At 30,000 nodes with order reversed across two runs, threshold 4 matched the baseline traces and measured −0.05% (root interval −3.09 to +3.32%). This variant also passed 100 release tests. No engine or network change is promoted.

## Reproduce in empty scratch space

Use the source from 917a793 including its realized dependencies in a subdirectory named `base`. Copy these scripts into the empty parent alongside the original `titan.nnue`. The harness verifies its SHA-256. The commands use Python 3.11, NumPy, GCC and Mach on little-endian Linux ARM64. The diagnostic engines write raw buffers to the current directory and must run serially with one thread. Use a dedicated scratch directory. Generated projects and traces are disposable.

```sh
export OPENBLAS_NUM_THREADS=1
mach build ./base -p release
python3 instrument.py
mach build ./probe -p release
python3 trace24.py linux-aarch64
gcc -O3 -o sim sim.c
python3 analyze.py
python3 variants.py d20 d23 w22
python3 screen.py linux-aarch64 d20 d23 w22
python3 boards.py
mach build ./boards -p release
python3 sample_all.py linux-aarch64
python3 compare_alt.py
python3 mix.py
python3 split.py
python3 near.py
python3 screen.py linux-aarch64 near2 near6
python3 holdout.py linux-aarch64
mach test -p release ./near2
```

The key simulation treats an empty word as a miss. Two-way FIFO keeps both keys in adjacent slots with the low index bits selecting the pair. Only the direct-mapped result is checked against observed hits. The smallest simulated two-way table uses 15 index bits and full keys in the simulator. The compact engine tag needs at least 16 index bits and the variant generator enforces that limit.
