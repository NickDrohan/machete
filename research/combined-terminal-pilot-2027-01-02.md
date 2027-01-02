# Riposte terminal fixes: research candidate

**Status: experimental; not deployed or promoted.** Three release-derived corrections were tested together: quiescence stalemate detection, a narrow reverse-futility terminal guard, and the partial-DTZ K+P root fallback. The tests below establish selected behavior, not an Elo gain or general terminal correctness. Riposte 0.7.4 remains the reference.

## Quiescence witness

The [reproduced blocked-piece quiescence defect](qsearch-stalemate-2027-01-02.md) can score a stalemate as an ordinary static evaluation. The research candidate checks whether a non-check position has any legal move before a quiescence table cutoff or stand-pat. It tries one empty-square nonpromotion pawn push and one empty-square king step as witnesses, checking each by make, king-safety test and unmake. If neither proves a legal move, it uses the complete pseudo-legal generator and tests candidates until it finds a legal one. Promotions, captures, castling and en passant are handled by the fallback. No bitboard-only legal-move shortcut is assumed.

An additional uninstrumented UCI check used a constructed legal position and one legal prefix move, then forced the stalemating capture with `go depth 1 searchmoves b6g6`. Released Riposte reported +1920 cp for White; the standalone witness reported 0, both at two nodes. The root move was explicitly restricted: this is an observed forced-line score, not an unconstrained move-choice error, a naturally occurring game or a direct trace of the internal quiescence call.

On the same constructed parent in separate fresh, unconstrained depth-1 searches, release selected the immediately stalemating `b6g6` at +1920 cp (38 nodes), while the witness selected legal, nonterminal `f7g6` at +1807 cp (39 nodes). At depth 2 both chose `f7g6` at +2702 cp, and at depth 3 both chose it and reported mate in 2. When depth 8 was requested, both stopped after completing depth 3 with that same mate report; the reported mate has not been independently proved. The divergence is a depth-1 observation on this position, not proof that the alternative wins, that deeper play fails, or that a historical game reached it.

The Mac x86 release-derived witness passed 108 existing Mach tests; a separate D70-loaded test tree passed 113. The extra checks included blocked-piece stalemates and color mirrors, a quiet-only control, legal en passant and illegal en-passant stalemate, checkmate, an intentionally seeded stale exact table entry, a Chess960 castling fixture, and differential legal-move/state checks on up to 20 deterministic games of 100 plies. They also checked a real 93-ply game history followed by further legal play and a **synthetic**, not real, history-index/accumulator-depth boundary. An ARM test tree passed 111 tests, including the synthetic boundary. Board state, selected history metadata and direct network outputs were checked; this is not exhaustive proof for all legal positions or accumulator states.

## Search and root changes

The narrow reverse-futility guard checks legal alternatives only when that pruning rule would cut off. When none exists, it returns the terminal draw or, in an excluded-move search, the incoming alpha bound. With at least one legal nonexcluded move, it retains the prior cutoff behavior. It addresses the reproduced zero-alternative cases, not every possible excluded-search bound, earlier table cutoff, or maximum-ply terminal path. A synthetic root-null-window test involving both `searchmoves` and an excluded move still showed the release and this candidate returning before the root restriction was checked; the normal shown root call path does not establish that this artificial combination is reachable.

The K+P root change allows the existing fallback when an unrelated DTZ table is loaded but the root DTZ probe fails; explicit root move restrictions and successful tablebase results remain authoritative. Its [earlier isolated controls](https://github.com/NickDrohan/machete/blob/candidate/kpk-root-20270102/docs/KPK-PARTIAL-DTZ-20270102.md) are distinct from the combined validation.

The combined Mac x86 source passed 116 Mach tests and 28 K+P/UCI controls. A separate Pi ARM build passed 114 Mach tests and 28 K+P/UCI controls after a test-harness-only network-path correction; the initial test run had one network-load failure. A 10,000-node request in those controls did not necessarily search 10,000 nodes. Those are functional checks. A Linux x86-64 executable was cross-built and its ELF header and recovered hashes checked, but it has **not been executed**. The candidate's terminal and excluded-move semantics remain under investigation.

## Small clock pilot

On Pi 2, with frozen D70, one thread, 32 MiB hash, no book or tablebases, and 20+0.20 clocks, the combined candidate played frozen release on both colors across four selected opening groups. A release-versus-release placebo played the same groups and colors. All 16 games completed and passed independent full-history PGN, move-legality, clock and draw-claim replay; there were no flags or ply caps.

| Arm | Wins | Draws | Losses | Pair scores by group |
| --- | ---: | ---: | ---: | --- |
| Combined candidate vs release | 3 | 5 | 0 | 0.50, 0.50, 1.00, 0.75 |
| Release vs release placebo | 2 | 4 | 2 | 0.50, 0.25, 0.50, 0.75 |

Both arms used an **always-claim** policy for any available threefold or fifty-move claim, including claims by an intended legal move; this can preempt winning continuations and is not necessarily either engine's choice. Nine games ended in intended-move repetition claims with independently verified legal witnesses. The placebo compares the release binary with itself; it is not a disabled version of the combined binary and does not isolate its code-layout cost.

The load guard recorded 201 entries: an initial baseline and 200 aggregate Pi CPU-utilization intervals. No interval exceeded its 65% threshold. One game's last 1.31 seconds were outside sampled intervals; short spikes, lower concurrent load, shared-cache contention and I/O interference remain possible. Four groups are far too few for a strength conclusion. Openings were excluded against the named prior overnight pools by group and four-field FEN; wider historical match or training overlap was not excluded.

## Selected fixed-work diagnostics

On the Mac, 12 selected fixtures, including six synthetic positions, were each run twice with one thread, 32 MiB hash, D70, empty Syzygy path, cold tables and randomized arm order. At depth 8 and at 200,000 **requested** nodes, the three quiescence references had matching completed UCI score/node/PV traces and best moves on all 24 paired runs. Against release, geometric wall-time ratios were:

| Research version | Depth 8 | 200k requested nodes |
| --- | ---: | ---: |
| Full legal-generation reference | 1.562× | 1.594× |
| First-legal generator reference | 1.088× | 1.101× |
| Ordinary-move witness with fallback | 1.035× | 1.047× |

For the 200k-requested condition, only **14 of 24** release runs reported at least 150,000 nodes in their last completed UCI iteration. Requested nodes and last-completed-iteration nodes are different measurements. These are performance diagnostics, not training labels or playing-strength measurements. `photolibraryd` and other OS activity were present, so the wall ratios are exploratory, not clean NPS estimates. The separately tested combined Mac candidate showed approximately 1.119× release wall time in another selected depth-8 screen; the difference between these separate blocks cannot be assigned to any one patch.

## Provenance

- Release source revision `efd4ca8bb96729cabb3c1d0f65bb42cb123bf80b`; frozen D70 SHA-256 `a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63`.
- Witness `search.mach` SHA-256 `dfc5828149aa96c6222b3ae35e25838ede173afc03680aa2cd3b571dd8aeb41f`; standalone Mac x86 binary `5c2809a49dae6d468cb72cddd315a05313eeb2faf0caa41dd6f8b637a3c4db57`; standalone Pi ARM binary `2438efe8f874dcf13150b8aecd5e688275e50097ea1d1837cacd3d738df667a1`.
- Mechanically combined `search.mach` SHA-256 `7dbf85bdca8742b858a70e66cbab8ff0ab2cc094b275fd6cd6a8b747f7db2fb4`. Its release-derived inputs were checked separately, and the final diff was reviewed; nonoverlapping hunks alone do not prove semantic compatibility.
- Combined Mac x86 binary SHA-256 `3e199dd18b42ed81b97c4e17b1842d827ff25507f39650b669fb903db5c46c32`; combined Pi ARM binary `676b86477ca06a17c1df7e351b4f5adfa455b3bc001a4aeb1c6cf32997567d39`.
- Linux x86-64 cross-build SHA-256 `b09cdbd0f1cd797d757a56c496feb700274592c1458e91f78cb6746c8c0d296f`; build log `1b66634f36ef39cf29515e72eba0206ab502b276a89f01c07315d494c01fe044`. The recorded manifest associates it with the combined source; no independent reproducible-build verification or execution has been performed.
- Forced-line UCI release result/transcript SHA-256 `708dabc60bfa31bbbdd568301913561bc56c7f0f7986d72e4f9d2a4879114acc`; standalone witness result/transcript `f7de4203c9d8dfb96a8ec87e6bf10ae5d093442d819b6ee6b1fd054e23003e8f`.
- Unconstrained depth-1 paired UCI result/transcripts SHA-256 `15f5ae0abfa00f42a910ffc6bbee188fea078e4737efa8c284aadbf147ce0888`.
- Follow-up depth-2/3/requested-8 UCI result/transcripts SHA-256 `7ee7bd5d45d5023439692567e77a784309d1a9963bb10532c8fca657bb2d412b`.
- Independent Mac reference/witness source, test logs, binaries and fixed-work data archive SHA-256 `0b6dd92a302cb48d108284e101ddaabb3e0309b27fbb4469f0f6947d3c185200`. The archive excludes dependencies and the network; the hashes identify private retained evidence and do not imply public availability.
- Independently recovered Pi combined source, binary, test logs and K+P/UCI results archive SHA-256 `6dc4994c6c6ec6941ae845c326ee3f981556709747382bed73b475bc8f121fc2`.
- Pi clock-pilot plan SHA-256 `75c586e4580f16176252ddb91160fc6603a758e805c75b412d7276bab7c80bcd`; complete PGN `e9e5eb7c44cc07b090df68dfb7bc36d178f08dd6643a00e3033a1820d50d9bba`; game JSONL `b276a08d369ec8dcf296e8cab135919c3afa4625e6c224d190979e921b3add9a`; independent replay/load audit `5efe3e88b2056cf54481876f7e85845d6a1e8763751cb88a6ab976af326babd7`. Pilot evidence archive SHA-256 `da1183d7dce0c2ae1ae0e89bf96584e1a5387b44ebb2df7df23d96c07f7de930`.

Before any promotion: finish combined controls and independent replay of any clock trial, measure throughput on target hardware, investigate remaining terminal paths and validate at relevant clocks against frozen and independent opponents. Do not infer that passing the fixture tests or a small pilot makes this engine stronger.

