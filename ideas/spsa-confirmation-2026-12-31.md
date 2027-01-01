# Partial confirmation of RC3 SPSA parameters · 31 December 2026

**Partial run.** The confirmation match was stopped manually after 184 of the planned 600 pairs. All six in-flight pairs were allowed to finish. Nothing is promoted.

Final tuned configuration from commit 979457e1277f66c6819b5c2ff7e6140751bdb6eb against default RC3, unchanged binary, 15+0.15, one thread, 16 MiB hash, 6 workers.

The 600 planned openings were sampled from the remaining positions of 8moves_v3.pgn with seed 97945731. All selected openings, and every completed opening, were checked against the full tuning book (3,000), verify_8moves.epd (300) and verify_balanced.epd (200). Overlap was zero, including color-mirrored positions. The earlier 230 pairs and the new 184 pairs also share no openings.

| Set | Pairs | W/D/L | Draw rate | Elo [95% CI] | Pentanomial 0 / 0.5 / 1 / 1.5 / 2 | LLR [0, 5] |
|---|---:|---|---:|---|---|---:|
| New confirmation pairs (partial) | 184 | 20/336/12 | 91.3% | +7.6 [−2.2, +17.3] | 0 / 9 / 159 / 15 / 1 | +1.025 |
| Earlier verification | 230 | 24/423/13 | 92.0% | +8.3 [−0.9, +17.5] | 0 / 13 / 194 / 22 / 1 | +1.323 |
| Combined | 414 | 44/759/25 | 91.7% | +8.0 [+1.3, +14.7] | 0 / 22 / 353 / 37 / 2 | +2.350 |

The LLR is the pentanomial normal approximation used by harness/penta_replay.py, for logistic Elo 0 versus +5. Reference bounds for alpha = beta = 0.05 are ±2.944, so the SPRT is inconclusive. No time forfeits.

The combined estimate includes the earlier 230 pairs, which informed the decision to run this confirmation. The new 184 pairs are the independent sample.

Raw evidence: E:/machete/experiments/grok-night31/confirm979457e/. Nothing is promoted.
