# Synthetic null move at the fifty-move boundary

**Result: a synthetic null move can make the released search's fifty-move test fire; the controlled comparison did not produce a different bound.** This is a diagnostic observation, not an established wrong root move, game result or playing-strength effect. Keep the existing release while investigating.

## Mechanism

In the [released 0.7.4 source](https://github.com/NickDrohan/machete/tree/efd4ca8bb96729cabb3c1d0f65bb42cb123bf80b), `position.make_null` increments the halfmove counter for non-timed networks. Riposte's D70 is a non-timed network. Full search can try null-move pruning at eligible non-PV nodes, and its draw test recognizes a position at 100 halfmoves, subject to checkmate precedence. A synthetic null from halfmove 99 therefore reaches that draw test at 100, even though a null move is not a legal played move.

A release-derived diagnostic test set confirmed the counter and draw behavior on constructed legal positions: in non-timed mode, a null from 98 to 99 did not trigger the engine draw test; a null from 99 to 100 and one from 100 to 101 did. A real quiet move from 99 to 100 triggered the engine draw test, while an actual pawn push and capture reset the counter. An independent chess-rules reader verified the real positions and moves and confirmed checkmate precedence at 100. It did **not** treat the null as a legal chess move. All 108 existing Mach tests and the appended diagnostic test passed.

At halfmove 99, a player may already be able to claim a fifty-move draw by declaring a qualifying intended real move. Such a claim is optional and has its own rules. Therefore, the synthetic observation alone does not prove that a null cutoff is incorrect. The tested forced-timed-mode branch, which did not increment the counter, was a code-path control, not a test with a loaded timed network.

## Controlled direct search

The direct-search experiment used an isolated release-derived instrumented binary with the verified D70 network, one thread, no tablebases, and a cold transposition table and evaluation-output cache for each mode. An independent rules reader validated the constructed position and the four legal recorded moves `a1b3 e8f8 b3a1 f8e8`. The starting FEN had a halfmove clock of 95; the four-ply prefix reached a valid parent at 99 with White to move, nine legal moves, and an optional intended-move fifty-move claim available to White. The preceding 95 reversible plies were **not** reconstructed, so this is a synthetic history prefix, not a complete actual game history.

At depth 3 and non-PV window `[−1, 0]`, the recorded static evaluation was +4. Two fresh processes each repeated the same two modes with the same prefix and cold-table setup:

| Mode | Synthetic null child reported draw | Null cutoff | Returned score | Counted nodes |
| --- | --- | --- | ---: | ---: |
| Normal cutoff | Yes, at halfmove 100 | Taken | 0 | 1 |
| Selected cutoff suppressed | Yes, at halfmove 100 | Detected but suppressed | 0 | 11 |

Both returned **the same fail-high bound**, not an exact evaluation. Suppressing the selected parent cutoff does not turn the remaining search into a game-theoretic oracle. The diagnostic therefore shows that this synthetic draw can participate in a real null cutoff; it did not show a different bound, wrong move, playing loss or Elo change.

In both modes, the diagnostic checked restoration of board, side, key, clocks, recorded four-ply undo history, accumulator pointer and top, and recomputed evaluation after clearing the output cache. It did not compare every accumulator lane, establish restoration for every possible position, or reproduce a complete game history. The unit controls checked analogous state without an attached NNUE accumulator. No live bot or release was changed.

## Artifact identifiers

- Release revision `efd4ca8bb96729cabb3c1d0f65bb42cb123bf80b`; release `search.mach` SHA-256 `96ddef214888d07cb72376667ec11d4ad86fea5913b9d0aa2bda12cb9c611f4b`.
- D70 network SHA-256 `a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63`, with `MCHPRN01` header.
- Direct-search instrumented `search.mach` SHA-256 `b6784235605caa7b6e0b456b1ebd0ad0a9a73cdde0e2efbee2c5fbcacc4fb9fe`; instrumented Pi binary `e7b1754d1bdce706202a4480994c7201b9efef2a678d24367cc404d235ed7ea6`.
- Direct-search result JSON SHA-256 `41edd03d328df90b7c5285c1098622383b9812d5af198c3be06bf0e533f375af`; independent direct-search rule controls `b17034e020f505a99e388ed08cf342e56f0111d514932f65b7f6865bc078e3d7`; unit-test log `3345e54f485394f3a94cad4c066c06bac5da93215b9009273095d8be817cf9b3`.

These hashes identify retained private artifacts; they do not imply public availability. The first direct-search attempt declined its initial unsuitable window and is preserved separately.

