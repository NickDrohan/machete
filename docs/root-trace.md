# Inspecting RC3 root decisions

Use the diagnostic branch for offline, single-thread, fixed-node replays. Start from the [frozen package](../release/0.7.4-rc.3/README.md) and build the branch from source. The packaged ZIP remains the uninstrumented reference.

```text
uci
setoption name Threads value 1
setoption name Hash value 32
setoption name EvalFile value machete.nnue
setoption name RootTrace value true
isready
ucinewgame
position startpos moves e2e4 c7c5
go nodes 200000
```

Confirm network load, wait for readyok and read until bestmove. Send commands between searches. Leave RootTrace off for matches. Its output costs time.

Each completed main-thread root child emits one line. The fields after `info string roottrace` are move, depth after check extension, legal move index starting at one, reduction in plies, final search stage, alpha, beta, returned score, and child nodes across attempts. Stage 0 is the first full-window child. Stage 1 is the initial scout. Stage 2 is an unreduced scout after beating alpha in a reduced search. Stage 3 is the full-window re-search. A return at or below alpha is an upper bound. A return at or above beta is a lower bound. Scores include any root bonus. A one-node return alone does not identify a transposition-table hit. An early draw or mate-distance bound can cost zero counted nodes.

Aspiration retries repeat depths. Incomplete iterations may emit completed children before the stop. Align with completed UCI depth reports before summarizing. Forced alternatives replace the candidate set and can change search depth and table usage. Validate promising reversals from full histories with an independent opponent and unforced search.

## Verification on 31 December 2026

Mach 8.24.3 on Linux x86-64 reproduced the frozen RC3 binary byte for byte at 33c6991. The diagnostic build passed 108 tests. With tracing on, all 213 sampled roots from 48 archived games matched the reference at 200,000 and 1,000,000 nodes for best move and the depth, score, node count and first PV move of every completed iteration. Both builds used one thread, 32 MiB hash and the same compact network. No performance claim follows.

- Reference executable `adcbe0149ebd4a9d4f8decb0dfeff194c94319c493f3ae905739250266779fa5`
- Diagnostic executable `fda1bf3a85cfdeae873745ee5c74cd65e89d5b49172aa9025e0185f8b20b1b59`
- Network `8c5e981711b8501156f37aca1180be274b791b6124c24fafae5d17f4906680b8`
