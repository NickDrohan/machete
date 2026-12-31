# Machete 0.7.4 · Titan II Riposte

31 December 2026 · [Download the complete x86-64 ZIP](https://github.com/NickDrohan/machete/releases/download/v0.7.4/Machete-0.7.4-Riposte.zip) · [Network only](https://github.com/NickDrohan/machete/releases/download/v0.7.4/machete.nnue) · [Checksums](https://github.com/NickDrohan/machete/releases/download/v0.7.4/RIPOSTE-SHA256SUMS)

**Riposte** is the public name of the D70 network. It continues [0.7.3 Titan II Direct16B](https://github.com/NickDrohan/machete/releases/tag/v0.7.3) on a filtered mix of T91 and T80 games. The biggest change we measured was in defensive evaluations. A fresh 3+2 match also favored Riposte, with uncertainty extending to an even score.

## Changes since 0.7.3

- **Network.** We continued training from the dense equivalent of the RC3 reference and exported the averaged weights in the compact MCHPRN01 format. The engine can also read the original dense MCHTWIN2 layout. Use 0.7.4 to play the new weights.
- **Storage.** The compact loader skips 44,816 impossible feature rows, including invalid pawn ranks, king conflicts and queens in queenless phases. It retains all 151,792 reachable rows and the original search indexing. The 621,809,728-byte file saves 175.06 MiB relative to the dense layout. Memory usage depends on the host.
- **Evaluation.** Eight material phases each use 32 reflected king locations, 768 piece-square inputs and a 2,048-wide transform. Eight output heads are shared. Queen presence and piece count select the phase. With a queen present, the first three cutoffs are 28, 24 and 19 pieces. Without queens they are 20, 14 and 9. The remaining positions go to the fourth phase of the respective group.
- **Clock control.** The EarlyAim UCI option adjusts the soft search budget through full move 25 when the increment covers at least twice the move overhead. Its range is 100–200 and the default remains 200. The search behavior and defaults are inherited from [RC3](https://github.com/NickDrohan/machete/tree/33c6991d6bd08d9ffb21a2dd0fe8f2a71b71978e). The release changes the UCI identity and network. Experimental search settings and live matchmaking rules remain separate.

## What went into D70

The pass covered 101,605 blocks in 11 T91 and 6 T80 histfix files. Of 25,726,471,802 reader observations, 18,595,593,130 reached training. We used game-level holdouts, excluded book positions and reentries, removed positions with seven or fewer pieces, blocked held feature signatures and suppressed recent repeats. The within-pass estimate was 16.86 billion distinct model inputs. The earlier network had already seen these corpora.

The target combined 80% mover-relative Leela BT4 value (0.5 + Q / 64000) with 20% game outcome. Positions with queens and 18–29 pieces received 1.5 times the ordinary loss weight. Training used quantized forward passes, straight-through gradients, AdamW and averaged weights. We used competitor analysis only for diagnosis. No Stockfish or Torch scores went into the training targets.

Window 30 logged 8,056,256,358 cumulative examples. It did not produce a standalone network. Window 70 completed the stream and had the lowest eligible validation index. We chose the blitz challenger by the longer 30 s + 0.30 s clock results. The archived integer check matched 699 positions across all eight phases.

## Play against RC3

| Clock | Opening pairs | Wins | Draws | Losses | Score | Paired 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| 15 s + 0.15 s | 96 | 50 | 104 | 38 | 53.13% | 49.48–56.77% |
| 30 s + 0.30 s | 144 | 59 | 176 | 53 | 51.04% | 48.26–53.82% |
| 3 min + 2 s | 76 | 32 | 99 | 21 | 53.62% | 50.00–56.91% |

The 3+2 block used fresh openings. Riposte won 21 pairs, split 45 and lost 10. The session ended with 76 of 82 planned pairs started. Every started pair finished. There were no time forfeits. Both sides used the same RC3 executable, one thread, 32 MiB hash and no pondering, book, variety or contempt. The three clocks used different opening sets. The intervals resample complete color-swapped pairs 30,000 times and do not correct for candidate selection. These results do not establish an Elo gain or predict a Lichess rating.

In a separate comparison on the same 48 openings against Velvet, Riposte scored 17/55/24 and RC3 scored 14/53/29. The difference was +4.17 percentage points with a paired interval of −2.60 to +10.94.

On 217 selected worse positions the mean error against an external reference fell by 9.61 cp at 50k nodes and 9.55 cp at 200k. On 1,932 balanced positions it rose by 0.58 and 0.29 cp. The reference also helped select the cases. This is diagnostic evidence with a measurable tradeoff.

## Verify the release

The complete ZIP includes Windows x86-64, Linux x86-64 and Intel Mac executables built with Mach 8.24.3. The Linux build passed 108 tests. With explicit and default network paths it reproduced the direct evaluations, moves, depths and node counts of all four archived D70 probes. The Windows and Mac files in this bundle were cross-built and hash-checked. Platform-specific CI archives require the separate network.

Keep `machete.nnue` beside the executable and confirm `position startpos` followed by `directeval` reports phase 0 and +40 cp. The network SHA-256 is `a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63`. Do not reuse an older EvalFile path. The release includes [the 3+2 games](https://github.com/NickDrohan/machete/releases/download/v0.7.4/Riposte-3plus2.pgn), both shorter matches and a per-window training curve. In the PGNs D70 means Riposte.
