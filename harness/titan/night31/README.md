# Night 31 · measurements for the Direct16B distillation

31 December 2026. CPU only. Read against `release/0.7.4-rc.3` and tonight's teacher, `Direct16B-full.nnue` (SHA-256 `c82cd03c…2f23`). Student is the dense `Direct16B.nnue` (`ad55eb3b…20e8`), whose evaluation RC3 preserves. No GPU, live bot or rental was touched.

## Before spending GPU time

**1. The wide teacher has no recorded strength advantage per node.** What `docs/TITAN-II-MATCHES.md` and the December log record, all against 0.7.1:

| Wide net | Equal 20,000 nodes | Score |
|---|---:|---:|
| direct, end of run (25.7B) | 26 / 61 / 41 | 44.1% |
| correction, end of run (25.7B) | 28 / 67 / 33 | 48.0% |
| direct / correction, T91 checkpoint | from the log | 49.2% / 46.5% |

None of these is the 16.6B teacher itself, so I played it directly.

**Teacher against student, equal 20,000 nodes a move, 448 openings in both colours:**

| W / D / L | Score, paired 95% | Elo | Pairs ahead / level / behind |
|---|---:|---:|---:|
| 129 / 649 / 118 | 50.61% [49.05, 52.18] | **+4.3 [−6.6, +15.1]** | 90 / 275 / 83 |

No advantage is established, and the interval rules out a large one. A perfect distillation into the narrow net would recover about this much, so the +15 to +40 in PR 72 is not available from this teacher at this node budget. One limit: 20,000 nodes is short, and the gap could differ at longer searches. Every game is in `wide-vs-narrow.csv`.

**2. The projection error is small and partly systematic.** On 2,600 non-check positions with more than five pieces, from the December gate games:

| Difference | rms | median | mean |
|---|---:|---:|---:|
| Student minus teacher | 8.8 cp | 5 cp | +2.0 cp |
| 16.6B parent minus 25.7B parent | 5.6 cp | 3 cp | −0.4 cp |

Student minus teacher by material phase, mean cp for the side to move:

| Phase | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Mean | −2.3 | +4.7 | **+9.9** | +2.6 | +3.3 | +2.0 | 0.0 | +0.6 |

A constant bonus for having the move that changes between phases misprices the exchange that crosses the boundary. Random error of the same size would not.

**3. Part of it comes out without training.** Fitted to the teacher on 17,162 positions, chosen on 2,276, reported on 4,562, split by opening:

| Change to the student | Held-out rms against teacher |
|---|---:|
| None | 8.34 cp |
| 8 integer output biases | 7.41 cp |
| Integer refit of the output heads (ridge, at most ±7 units) | 6.43 cp |

This is the baseline for the distillation to beat. **It is agreement with the teacher, not strength.** Point 1 says agreement is worth little.

## Corrections to the runbook (PR 72)

- **`eval_scale` 360–400 does not repair a saturated gradient here.** The December loss is `sigmoid(m) − Q` with `m` the raw network output. `SCALE = 150` is applied afterwards, only in the engine's integer output (`nnue.mach`, `screlu_head`), so it never enters the gradient. With Q targets, raising it to 400 multiplies every reported score by 2.67 and leaves the training problem unchanged, while every centipawn margin in the search (futility, razoring, ProbCut, aspiration, contempt) would mean something else. Keep 150 for anything meant to drop into RC3. It would matter for a target derived from centipawns, which is a different experiment.
- **December's data was shuffled across files.** `Stream.__init__` shuffles the blocks of all files in a stage with one seed, then `feed.py` permutes 33.5M-row shards. T91 before T80 is the only sequential boundary. A global shuffle across the two stages is still a fair test, but its expected effect is smaller than the runbook implies.
- **Confirmed as written:** zero weight decay, a learning-rate floor at 35% of peak, no outcome term in the main loss, clamping only at checkpoints. On my sample 91.1% of the student's hidden values are zero and 0.22% are saturated. All 2,048 units fire somewhere, so "dead" overstates it: this is sparsity.

## What I would do with the GPU

1. **Do not run a long distillation from `Direct16B-full`.** The size was fixed in advance and the teacher did not win.
2. A short readout fit is still cheap. The CPU refit above, 6.43 cp, is its control, and only games can promote it.
3. Point the hours at a target that is not the parent: game outcomes, or deeper RC3 search on quiescence stand-pat positions, which were 59.7% of evaluations in the Mid31 trace.

## Method

Integer evaluation in `harness/titan/night31/static.py` follows `verify2.py`. It matched `directeval` in the actual engines on 300 of 300 positions for each net. Match engines were built from `1d10c6d` (wide) and `v0.7.3` (narrow), whose search files are identical, with the thread cap lowered from 32 to 2 in both, because the wide build's static data otherwise exceeds what Windows will load. The openings are the 448 from `gateDirect` and `replicateDirect`, already used in December, so no reserved CCC opening is spent.
