<div align="center">

# ♞ machete 0.6.5

**A UCI chess engine written in [Mach](https://github.com/briar-systems/mach)**

</div>

---

## What changed

**p14, the engine that played on Lichess as nickdrohan.** This release is the search from commit `d342e14` with the phase3 network `p14-phase3-h1024-6b-s1.nnue` (format 5, SCReLU, 1,024 wide, three phase layers, trained on 6.18 billion positions). The network file is 4,753,472 bytes, SHA-256 `5d58d1a2b54609a5a2a01a7b1798377dfaaa8b5735bbce2e1ae5a684eda5063e`.

Against the w40 kb16-h1536 network committed on `0.6.4a`, phase3 scored **+24.01 ± 9.00 Elo** over 1,768 games at 8+0.08 (332 wins, 210 losses, 1,226 draws, 69.3% draws, decisive 332:210, LLR +2.97, SPRT [0, 5] passed).

This release does not include the kb16-h1536 kernels added later on `0.6.4a`. Those changes are not part of p14.

### Search since 0.6.3

The engine is `d342e14`, which is 0.6.3 plus:

- capture history for tactical move ordering
- static evaluation cached in unused transposition-table bits
- normalized multi-table non-pawn correction history
- main-search SEE pruning for captures and quiets at depth 6 or less
- late-move pruning base tuned to 4 and internal iterative reduction depth tuned to 3
- builds on Mach 8.17.1 and then 8.18.0

The bundled network is the phase3 network above, not the 0.6.3 network.
