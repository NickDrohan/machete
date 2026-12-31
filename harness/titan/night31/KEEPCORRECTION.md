# KeepCorrection: correction history carried from move to move

31 December 2026. UCI option `KeepCorrection`, the percentage of the correction table one move's search leaves the next. Default 0: RC3's empty table for every move.

**No gain. Drop it.** 100 against 0 at a fixed 60,000 nodes a move, 1,500 openings in both colours, size set before the first game:

| W / D / L | Score, paired 95% | Elo | Pairs ahead / level / behind |
|---|---:|---:|---:|
| 311 / 2372 / 317 | 49.90% [49.10, 50.72] | −0.7 [−6.3, +5.0] | 251 / 993 / 256 |

Carrying the table over should help most in short searches, where a fresh table has the least time to fill, so there is no case for a clock test. This settles only the existing single table, keyed by pawn structure. It says nothing about adding other tables.

Mac mini, one thread, 32 MiB, no pondering, dense `Direct16B.nnue` (`ad55eb3b…`), source `f27c73f`. Openings 800–2299 of the shuffled book_v2 sample: none lies on any of the 471 held CCC lines. Every game is in `keepcorrection.csv`. The default-off overhead raised in review was not measured, because the option is not proposed.
