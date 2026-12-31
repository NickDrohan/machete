# EffortTime: shorter thinks on early moves already decided

31 December 2026. UCI option `EffortTime`, default 0 (identical to RC3 on 61 searches). At 50, the aim of a move is halved once 70% of the search went into its best move, through move 25.

**Unresolved. Keep it off.** The rule fixed before the match asked for a paired 95% interval above zero.

| Control | Openings × 2 | W / D / L | Score, paired 95% | Elo |
|---|---:|---:|---:|---:|
| 18+0.2, this match | 800 | 112 / 1402 / 86 | 50.81% [49.97, 51.66] | +5.6 [−0.2, +11.5] |
| 30+0.30, Astra's, separate pool | 59 | 5 / 106 / 7 | [46.61, 51.69] | not resolved |

No flags in either. Treatment as Black 46 / 703 / 51, as White 66 / 699 / 35. It spent 10.5 s on its first 15 moves against 13.2 s, and finished with 3.5 s left against 2.4 s. So it moves time as intended, and what that is worth is still open.

**Why this rule.** From 330 first thinks out of book in 66 of the bot's 3+2 games:

- Machete spent 23% of its clock on its first five own thinks, and its opponents 13% over the same span.
- A best move holding over 80% of the nodes changed later 1% of the time. One with 20–40% changed 49% of the time.
- **Against the idea:** moving the same total time from decided to undecided early moves gained nothing in simulation. Only the one-sided cut was worth a match. The candidate moves in that simulation were judged by Machete itself.

**To settle it** at this effect size, about 2,400 more pairs are needed for ±3.4 Elo. They should be at 30+0.3 or longer, since gains at this clock have failed to repeat before.

**Build:** Windows, one thread, 32 MiB, no pondering, dense `Direct16B.nnue` (`ad55eb3b…`), engine source `40da72e`, protocol fixed before the first game. Openings from book_v2: none ends on one of the 471 held CCC exits, and one lies on a held line. All games are in `efforttime.csv`.
