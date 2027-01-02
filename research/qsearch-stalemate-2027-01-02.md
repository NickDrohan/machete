# Riposte: quiescence can miss stalemate when the side to move has a blocked piece

**Status: reproduced in an instrumented diagnostic build; no fix or playing-strength result established.** The release-derived quiescence search evaluates some stalemates as ordinary positions when the side to move has more than a king. This can affect terminal positions reached at the search horizon. Its frequency and impact on games have not been measured.

In Riposte 0.7.4 at commit `efd4ca8bb96729cabb3c1d0f65bb42cb123bf80b`, `src/search.mach` lines 801–819 implement a special stalemate guard only for a side with a lone king. The non-check quiescence path at lines 1147–1157 applies that guard before static evaluation. The existing horizon-stalemate regression at lines 2324–2332 exercises the lone-king case. In contrast, full search has separate no-legal-moves handling.

An independent chess-rules reader confirmed that both positions below and their color mirrors are legal stalemates:

```text
7k/5K1p/7P/6Q1/8/8/8/8 b - - 0 1
7k/5Kp1/6Q1/8/8/8/PPPPP3/8 b - - 0 1
```

On a macOS x86-64 debug test build derived from the exact release source, with the D70 network positively loaded and attached, full-window quiescence returned **−1483 cp** and **−1920 cp**, respectively, instead of draw score 0. The mirrored positions returned the same values. The nine-piece result also occurred with an explicitly allocated 8 MiB transposition table: its first call was cold, an entry was confirmed present afterward, and the second call returned the same score. A separate test-only switch bypassed quiescence's transposition-table probes and stores; it did not disable the NNUE output cache. These are direct internal-function observations, not a UCI game result.

Controls included a nearby position with two legal quiet moves, a checkmate, legal en passant as the only legal move, and an en-passant-discovery stalemate. An independent reader also verified a legal capture that reaches the nine-piece stalemate. The tested positions' board keys and subsequent evaluations were unchanged across the calls. These checks do not exhaust move-state or accumulator restoration cases.

The full 109-test diagnostic suite passed before a deliberate sentinel exit was added to the diagnostic test so its captured per-position output would be retained; that later sentinel exit is expected, not a regression-test failure. An independently built release executable separately loaded D70 and completed a one-thread UCI start-position smoke. The diagnostic build added the test-only table switch and test cases, so it must not be described as the unmodified release binary.

A conservative correctness reference that checks all legal moves before the quiescence table probe and stand-pat is under separate investigation. It requires terminal-precedence, board and accumulator restoration, maximum-ply, and en-passant controls. Measure its cost and the incidence of these positions in representative search leaves before considering an optimized change or a playing-strength test.

