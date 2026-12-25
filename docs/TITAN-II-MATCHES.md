# Titan II · 25 December 2026

**Keep Machete 0.7.1 as incumbent.** Direct16B's 20-second advantage did not replicate at 30 seconds. T91Quarter clearly beat P14 but could not establish a gain over 0.7.1. These results were collected offline.

The arena completed 12,680 games across 76 matches without a time forfeit. A separate PGN reader replayed all 2,784 games in the six comparisons below and checked the clocks, color swaps, outcomes and paired scores. The smallest recorded time remaining before an increment was 0.634 seconds. The 2,012 distinct arena openings were disjoint from the self-play book by position, side to move, castling and en passant state. This check does not exclude later transpositions.

## What finished

Two H200s each processed **25,726,471,802 training examples** in 196,278 optimizer steps across 768 shuffled shards. Both arms consumed the same positions. The total counts exposures, and a position can recur. The inherited Titan initialization had prior exposure to these sources.

| BT4 histfix source | Files | Blocks consumed | Training exposures per arm | Held entries |
|---|---:|---:|---:|---:|
| T91 | 11 | 32,914 of 32,914 | 8,103,615,530 | 7,944,636 |
| T80 | 6 | 68,691 of 68,691 | 17,622,856,272 | 17,160,458 |

The Mach engine uses 256 feature banks, eight output heads and integer SCReLU evaluation. The PyTorch and Triton trainer fit the mover-relative BT4 target `0.5 + Q / 64000`. Both arms started from expanded 0.7.1 weights. Every 32 steps the correction arm also applied an auxiliary preference loss with weight 0.0005. Only 18 initial examples were available, with two held out. No new Stockfish targets entered this run.

The extra 14,400 self-play games yielded 681 eligible pairs plus 84 reserved pairs. A separate constrained output-head fit improved its training rankings but scored 10 wins, 167 draws and 15 losses against its parent. Those examples did not alter the two main arms. The training preference loss shrank from memorization without convincing evidence of better play.

## Clock matches

Each row gives wins, draws and losses for the candidate, followed by its estimated Elo difference and paired 95% interval. Except where noted the opponent was 0.7.1. Every opening was played twice with reversed colors. The engines used one thread each, 64 MiB hash, no pondering, no variety and no repertoire. The 20 and 30 second clocks incremented by 0.20 and 0.30 seconds per move respectively. Clocks and CPU contention varied by match, so compare the engines within each row.

| Candidate | Clock | W / D / L | Elo difference [95% interval] |
|---|---|---:|---:|
| T91Quarter, primary | 30+0.30 | 46 / 686 / 36 | +4.5 [−3.6, +12.7] |
| T91Quarter against P14 | 30+0.30 | 59 / 252 / 9 | +54.7 [+39.3, +70.4] |
| Minus | 30+0.30 | 24 / 428 / 28 | −2.9 [−13.0, +6.5] |
| FinalQuarter | 20+0.20 | 24 / 281 / 15 | +9.8 [−2.2, +21.7] |
| Direct16B | 20+0.20 | 37 / 329 / 18 | +17.2 [+4.5, +29.9] |
| Direct16B replication | 30+0.30 | 40 / 434 / 38 | +1.4 [−10.9, +13.6] |

Direct16B is the projected 16,626,441,258-example direct checkpoint. Its 20-second result has two-sided paired randomization p = 0.01086. A sensitivity check using [Holm's method](https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf) across four fresh comparisons against 0.7.1 gives adjusted p = 0.0434. That adjustment does not cover every development experiment. The longer replication used new openings and a fixed 256 pairs. The P14 comparison reused 160 primary openings.

## What the weights suggest

Direct16B searched 1.729 million nodes/s versus 1.761 million for 0.7.1 in the replication, with mean depths 20.64 and 20.57. The paired sign-flip p-value was 0.911. The clock and openings both changed, so these tests cannot identify why the estimated advantage shrank.

At full width both final networks reached about 58% of 0.7.1's search speed in their respective timed matches. At 5+0.05 the direct and correction networks scored 6/94/28 and 11/75/42 respectively. Their corresponding 20,000-node tests scored 26/61/41 and 28/67/33. The extra width cost time and delivered no clear equal-node benefit.

The 2,048-unit projection averages corresponding hidden inputs and biases, then sums the two output weights. It recovers throughput, but the neurons diverged during training. Exact integer parity checks compare each deployed network with a reference evaluation of the same file. They do not guarantee that projection preserves its parent's evaluation.

Between the 12.1B and 16.6B checkpoints, the correction-minus-direct direction had cosine similarity 0.748 in the heads and 0.456 in feature weights. Subtracting one eighth of the later direction from T91Quarter changed 14,392 feature weights and 42 head weights plus output biases. Its promising short screen did not carry over to the 480-game Minus match. This difference includes optimizer drift as well as the preference objective.

For a follow-up, start from Direct16B and compare a short [quantization-aware fit](https://arxiv.org/abs/1712.05877) with the current offline projection. Match the engine's rounding and clipping, measure static disagreement with the wide parent, then use unseen paired clocks as the decision criterion. A separate trial can [compress Machete's own predictions](https://arxiv.org/abs/1503.02531) into the fast layout. Neither idea was tested here.

## Offline use and evidence

Use the Linux x86-64 Mach binary `twinengine` with `Direct16B.nnue`, `T91Quarter.nnue`, `Minus.nnue` or `FinalQuarter.nnue`. Use `titan2` for `Direct16B-full.nnue` and the two `TitanII-*-25726m.nnue` exports. The formats differ. On a separate Linux host, give the binary execute permission and set the UCI EvalFile option to the absolute path of the corresponding network before searching. The following is an example UCI session.

~~~text
uci
setoption name Threads value 1
setoption name Hash value 64
setoption name EvalFile value /path/to/Direct16B.nnue
isready
position startpos
go nodes 20000
~~~
