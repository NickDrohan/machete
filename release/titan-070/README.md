# Titan 0.7.0 research record

## What ships

Checkpoint 36 uses 201,361,416 integer parameters. Its SHA-256 is `dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328`. The source release is the optimized TitanFast branch of the 0.6.4b study with refreshed version identification and formatting. The match PGNs retain the original event names.

The file starts with a 32-byte little-endian header. Its eight-byte magic is MCHPHSE5. The six unsigned 32-bit fields are 98304, 2048, 255, 64, 150 and 8. The payload contains 98,304 rows of 2,048 signed 16-bit input weights, 2,048 signed 16-bit biases, eight heads of 4,096 signed 16-bit weights and eight signed 32-bit output biases. See the [independent reader](../../harness/titan/titan_parity.py).

Each side selects one of 128 banks for the single SCReLU layer. Rotate Black’s ranks with XOR 56 and reflect files with XOR 7 if the perspective king is on e–h. The normalized king file selects one of four columns. Its rank band is 1, 2, 3–4 or 5–8. The region is four times the zero-based band plus file. The bank is phase times 16 plus region. A feature row is bank times 768 plus piece times 64 plus square. Own pawn through king occupy channels 0–5, opponent pieces 6–11.

| Queens present | Piece counts, including kings | Phases in order |
|---|---|---|
| Yes | 28+, 24–27, 19–23, ≤18 | 0, 1, 2, 3 |
| No | 20+, 14–19, 9–13, ≤8 | 4, 5, 6, 7 |

The shared output head is floor((pieces − 2) / 4), clamped to 0–7. Clamp hidden lanes to 0–255, square and shift right eight. Concatenate mover then opponent. Multiply the integer dot product by 256, add the head bias, multiply by 150 and divide by 16,646,400 toward zero. Do not omit the intermediate rounding. Direct evaluation excludes search corrections.

## Training provenance

The initializer expanded an earlier independent Machete model. Training consumed 7,887,563,360 real T91 rows and 17,082,320,487 real T80 rows from history-corrected BT4 relabels. These are exposures, not unique boards. Sources were [T91](https://huggingface.co/datasets/xushawn/t91-lgs/tree/5c34f693aefa0596437c4d56c7a4d18d97e5a93a/binpacks/v6-bt4) and [T80](https://huggingface.co/datasets/xushawn/test80-bt4-relabel/tree/9945c84208fed94cc3ff7b6c19fdcc60d56f3ce1). The primary target used 50% frozen Machete P14, 43% mover-relative BT4 Q and 7% game result. Opposite-turn auxiliary judgments were counted separately. No raw Stockfish targets entered this pass. Syzygy was used for independent diagnostics. This release supports rebuilding and profiling the engine. It does not contain the full training corpus, optimizer history or a turnkey retraining run.

## Matched search experiment

One search thread per side, equal 64 MiB hash, swapped colors on 256 openings, no flags. The opponent was the 1,024-wide, three-phase P14 with SHA-256 `5d58d1a2b54609a5a2a01a7b1798377dfaaa8b5735bbce2e1ae5a684eda5063e`.

| Budget | Wins | Draws | Losses | Score | Paired 95% interval |
|---|---:|---:|---:|---:|---:|
| [40,000 nodes per move](fixed.pgn) | 175 | 303 | 34 | 63.77% | 61.23–66.31% |
| [4 seconds + 40 ms per move](fast.pgn) | 76 | 372 | 64 | 51.17% | 48.93–53.42% |

The score gap was 12.60 percentage points with a paired 95% interval of 9.18–16.02. Each bootstrap draw resampled whole openings. At equal time the engines reported 933,068 and 1,467,028 nodes/s respectively. Average completed depths were 12.13 and 13.20. A separate predeclared 512-game confirmation with the original slower executable scored 48.93% [46.58, 51.27%]. The faster build was an exploratory follow-up. Time allocation, hardware and reached positions also differ across budgets. A speedup alone does not establish Elo.

[Contribute a speed experiment](../../harness/titan/README.md)
