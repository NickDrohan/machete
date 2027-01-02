# Narrow-window terminal diagnostics

2 January 2027 · Release-derived `v0.7.4` source · D70 network · diagnostic only

A full-search diagnostic found a second terminal-handling failure, separate from the [quiescence stalemate result](qsearch-stalemate-2027-01-02.md). A legal position with White to move and no legal moves is:

`RBn2kBK/P1P2P1P/8/8/8/8/8/8 w - - 0 1`

An independent chess-rules reader classified it as stalemate. With no Syzygy configured and an initialized, cold TT, direct non-PV depth-one calls with windows `[0,1]` and `[99,100]` returned a positive fail-high bound (+2193 in the diagnostic) at one node. The same position returned draw zero with a wide PV window. Increasing the reverse-futility margin enough to suppress that cutoff also returned zero for the narrow windows.

An independently written release-derived D70 test reproduced the narrow-window failure in a separate test tree. It persisted with the full-search TT probe forcibly bypassed. The separate test tree passed 109 tests. AGY reviewed the source excerpts and proposed cases, but did not run or review that exact test suite. These are source-derived diagnostic builds, not observations of an unmodified production binary during a game. A fail-high result is a bound, not an exact evaluation.

A separate fixture with one legal move returned a positive fail-high when that sole move was excluded and reverse-futility pruning was active; suppressing the cutoff returned the alpha bound. Excluded-move search has different semantics from actual stalemate and should be investigated separately.

The first diagnostic checked the position's board and bitboards, keys, clocks and other metadata, accumulator pointer and top, and identical evaluation after search. The output cache was not disabled, so that check alone does not prove every accumulator lane was restored. No rate of occurrence, game outcome or Elo effect has been measured.

The first evidence archive on the experiment host has SHA-256 `898b93e89d875bed89af84dd70dfcfc7b63d539d5403c4261a5ff6502eeaeb9c`. Its diagnostic deliberately returns a nonzero sentinel after printing results; that sentinel is not a test failure. Preserve exact source, commands, oracles and test logs when evaluating a fix.

**Decision:** retain Riposte while investigating a targeted correction. Check terminal and excluded-move semantics, state restoration, test coverage and fixed-work cost; then compare candidates at equal clocks before considering promotion.
