# Addendum: stalemate after a constrained UCI root move

**A legal constructed parent reproduces incorrect scoring through a normal, restricted UCI search.** At depth 1, released Riposte scored a forced stalemating move at +1920 centipawns from White's perspective. An existing release-derived quiescence-witness candidate scored the same forced move as 0. This does not establish a wrong **unconstrained** best move, a naturally occurring game position, frequency, or an Elo effect.

The starting position was the constructed FEN `7k/5Kpp/1Q4N1/8/8/8/PPPPP3/8 b - - 0 1`. A chess-rules reader confirmed Black is in check and `h7g6` is its only legal move. After that legal prefix, the parent is `7k/5Kp1/1Q4p1/8/8/8/PPPPP3/8 w - - 0 2`. White has 35 legal moves. The legal capture `b6g6` leads to `7k/5Kp1/6Q1/8/8/8/PPPPP3/8 b - - 0 2`, where Black is not in check and has no legal move: stalemate. The position and single-move prefix were constructed; earlier game history is not known.

Both existing macOS x86-64 binaries loaded the same verified D70 network, with one thread, 32 MiB hash, ponder and tablebases disabled. Each received the same `position fen ... moves h7g6` followed by **`go depth 1 searchmoves b6g6`**. The `searchmoves` restriction forces the root move; selecting it is not a move-choice error.

| Binary | Depth-1 UCI score, White to move | Nodes | Best move |
| --- | ---: | ---: | --- |
| Frozen Riposte release | +1920 cp | 2 | `b6g6` |
| Release-derived quiescence-witness candidate | 0 cp | 2 | `b6g6` |

In both processes, direct evaluation of the stalemate child was −1920 cp from Black's perspective. This matches the previously recorded direct quiescence diagnostic on the same board. The uninstrumented UCI outputs and the release source's depth handoff support the quiescence explanation, but this no-build run did **not directly trace the internal quiescence invocation**. The witness result is a case-specific control, not proof of its general correctness, cost or playing strength. No timing comparison or live-bot change was made.

The original binary and network were reused; no compiler was run and no network was copied. Identifiers for the retained, separately checksummed evidence:

- Release binary SHA-256 `fb372f2bd9c34a7dd8d3137b9f9122673a14c80a72361631291e9bcaecdca154`; witness binary `5c2809a49dae6d468cb72cddd315a05313eeb2faf0caa41dd6f8b637a3c4db57`; D70 network `a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63`.
- Release result and full UCI transcript SHA-256 `708dabc60bfa31bbbdd568301913561bc56c7f0f7986d72e4f9d2a4879114acc`; witness result and transcript `f7de4203c9d8dfb96a8ec87e6bf10ae5d093442d819b6ee6b1fd054e23003e8f`.
- The independent legal-move assertions are retained with the UCI scripts. These artifacts are private; their hashes do not imply public availability.

