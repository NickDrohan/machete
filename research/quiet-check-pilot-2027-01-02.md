# Quiet-check reduction-credit pilot

2 January 2027 · Pi 2 · D70 network · single thread

The tested search variant gave certain quiet checking moves one ply of late-move-reduction credit after the ordinary reduction clamps, only when the resulting reduction was positive. It was disabled outside non-PV nodes at depths 4–8. This is distinct from the earlier blanket check-and-killer exemption, which had regressed in a prior test.

A small fixed-depth telemetry screen recorded 726 eligible moves in 268,725 baseline main-search nodes across 12 selected positions. The candidate used a geometric 6.25% more nodes in that screen. Instrumentation includes incomplete iterations, and these selected cases are not a playing-strength sample.

The clock pilot used eight opening groups, both colors, and both candidate-on and identical-code candidate-off placebo against frozen D70. At 20+0.20, on scored 5 wins, 7 draws and 4 losses; off scored 6 wins, 7 draws and 3 losses. The matched group-score difference was −6.25 percentage points. There were no flags or ply caps. All 32 games, schedules, move histories, clocks, and claim witnesses passed independent replay.

Fourteen games ended in intended-move threefold claims under a symmetric always-claim policy. That policy can preempt a winning continuation and does not represent an engine's own draw decision. Recovery copies ran intermittently, but completion timestamps were not recorded, so individual games affected by copy activity cannot be identified. The sample is too small and the conditions too narrow to establish Elo or rule out an effect.

The independent audit SHA-256 is `6e93eaf3b22cceead530d2537e59aef2cf0198e5dc841ccc9750ae206e45e760`; the final game JSONL is `9a5d7d0d976c6e3903eae5a75bc800f32565d1133d19efff3f7017bc907a4ce5`; the PGN is `14c5c45b7e76fe5bfd6223d0659ee8e913637f560ae2b933061c640666687f7d`. Full artifacts are in the experiment archive.

**Decision:** keep Riposte's current search. A fresh, larger equal-clock comparison with a representative draw policy is required before revisiting this candidate.
