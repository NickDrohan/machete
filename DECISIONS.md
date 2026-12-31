# Machete decisions

Read the [current brief](MACHETE.md) first. Each entry gives the reason for a decision and the evidence that would reopen it. The December experiment names refer to offline research records. Request the original report for precise numbers or replication. [RESULTS.tsv](RESULTS.tsv) covers earlier work through 3 October 2026.

## Strength and release

- **Clock sensitivity.** The same pruning stack changed sign at 40 and 300 ms per move (HIST-01/02). In December the Direct16B advantage at 20+0.20 failed to replicate clearly at 30+0.30. Use fixed nodes to diagnose, then test on fresh openings with swapped colors, equal resources, uncertainty, flags and replayable PGNs. Replicate at a relevant longer clock and include independent opponents.
- **Packaging.** RC3 omits structurally impossible rows while preserving RC1 search. Require integer parity and unchanged traces for equivalent optimizations. Measure sustained throughput and memory separately. Rare legal rows stay live. The older three-phase mask does not describe Direct16B.
- **Preflight.** The December campaign review reproduced silent truncation after ply 958 on a synthetic legal move stream and an unavailable network with no adjacent file. Check history boundaries, explicit load status, direct evaluation and recovery on the intended build before competition. Verify tablebase files and probe behavior on the actual host.

## Search and learning

- **Allocation.** Reserve's early result did not hold across the fresh repeats. Split436 isolated TT and null-move rejections without a clear winner. Retain the reference search until an intervention repeatedly recovers good alternatives at equal total cost.
- **Move ordering.** See SPRT-CAPTHIST and the later capture-history variants. The implementations, clocks and verdicts differ. Identify the changed mechanism before another trial. Staged generation and lazy scoring that preserves ordering need different tests.
- **Labels and scale.** Direct Q error, a P14 judge and greater training volume were insufficient promotion criteria. Distinguish unique positions from repeated exposures. Preserve ordinary game and search distributions, hold out whole openings and exclude decisions guaranteed by book or tablebase. Clock28/29 showed why access to complete tables matters. Reopen endgame training for measured misses, transitions or uncovered positions.
- **Matching rivals.** Sweep1, Focus436 and Mid31 showed that targeted edits can change moves without establishing stronger play. Mid31B agreed more often with Torch on the rapid sample. The loss replay favored the baseline by testing many moves it had itself proposed at that budget. Use independent case discovery and confirmation. Reopen weight fitting for recurring evaluation errors that persist after deeper search.
