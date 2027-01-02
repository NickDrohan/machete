# Full-report experiment queue

2 January 2027 · [94-ID triage](overnight-2027-01-02-inventory.md) · [Primary-source checks](night-2027-01-02-sources.md)

The source review used pinned Git revision `9a3cc1904a1677cf5253c74b9f85e2a26767e2ab`. All 94 Helium batches completed. The batch manifest archived locally maps each report and fragment to the source path and SHA-256. A mechanical check found every indexed report ID in its corresponding worker output. Helium outputs in that folder saw the full verified project packet and the named full report section. They did not independently inspect Riposte or the linked primary sources. Their suggested changes are hypotheses. The primary-source ledger records the limited checks completed separately. This queue identifies source and validation status explicitly.

## 1. Root-node effort and clock allocation

**Source.** `ml-time-mgmt`; the [Muppidi et al. paper](https://arxiv.org/abs/2606.26463) studies a learned gate for state-dependent planning budgets in five real-time games. No chess-engine result is established by its abstract. Machete's `Search settings` decision records EffortTime 50 as inconclusive and `Clock sensitivity` records sign changes between clocks.

**Current work.** An instrumented Riposte source build exists, and plus, opposite-sign and no-op arms are being piloted. AGY's actual-patch review archived locally notes that aspiration-pass shares are attributed to the final best move, the fixed table can overflow, and reporting excludes aborted iterations and helper work. The center and sign must be measured rather than assumed.

**Decision.** Use the small pilot for correctness, telemetry, timing distribution and safety. Do not infer Elo or select a sign from six pairs per arm. If data support further testing, predeclare the formula, compare to a matched-spend placebo and uninstrumented Riposte, and use fresh color-swapped openings at blitz and a second clock. Record actual elapsed time, completed depth, flag count, node totals and network load.

## 2. Interrupted-iteration root evidence

**Source.** Claude's source audit and `ml-test-time-compute`; prior Machete counterfactual re-searches and blanket split are documented in `Search efficiency`, `RootTrace` and `Velvet replay`. No prior result establishes that interrupted-iteration move selection gains strength.

**Current work.** A behavior-preserving root trace found three selected intersections. Same nominal depth and an alpha raise do not establish equal effective work or a better move. The original guard was withdrawn because reduced fail-lows and aspiration bounds are insufficient. The initial same-engine 1M versus 4M requested-node rechecks changed sign in aggregate. AGY's trace review archived locally identifies omitted intermediate root activity in one compact record. Full traces should adjudicate the details.

**Decision.** Continue only as a diagnostic. If investigated further, sample unselected games, trace attempt and bound semantics without extra TT/draw probes, and evaluate candidate-versus-prior moves under independently controlled equal budgets. A behavior change requires a separate clock test and independent opponent.

## 3. LMR reduced-only false fail-lows

**Source.** `ml-learned-search` and the original `src074/src/search.mach` LMR logic. Neon proposed branch-local fail-high statistics as a possible control signal. The [Coherent Chess November results](https://stackruns.com/blog/2026-11-15-coherent-runs-t0256-t0263/) are evidence about individual changes in that engine, not Riposte. Machete's prior tests found a blanket reduction exemption expensive and inconclusive or harmful.

**Question.** How often do reduced-only fail-lows change outcome under a comparable unreduced counterfactual? Fail-high frequency alone cannot reveal reduced searches that incorrectly fail low.

**Decision.** AGY and Helium are designing an observational trace and bounded offline counterfactual. Any probe must record search windows, reduction, abort state and inherited TT/history limitations. It must preserve the played search and account for the cost of confirmation. Only a reproducible effect on unseen openings justifies a separate paired clock experiment.

## 4. Move ordering and deferred scoring

**Source.** `ml-move-ordering`, with the full-text review in batch 30 archived locally. The verified `efd4ca8` source calls `movegen.generate` and `score_moves` before its root/interior move loop. The tagged `docs/titan-throughput-and-searchless.md` records an earlier staged-TT prototype as behavior-changing because searching the table move updates history and continuation tables before remaining siblings are scored. It also notes that quiescence compaction changes selection-sort tie swaps. The exact prior playing result for the newly proposed order-preserving deferred scorer is not established.

**Question.** Can a particular scorer be delayed without changing the historical scores, pruning interactions, tie ordering, or selected tree, and save enough time to matter?

**Decision.** Audit prior implementation and score dependencies first. Treat staged generation and exact-order deferred scoring as different changes. For a claimed equivalent refactor require fixed-node trace parity and separately measure sustained NPS. A behavior-changing ordering rule needs its own paired clock test. A D70 child-evaluation proxy proposed in the batch is a separate speculative arm whose inference cost may outweigh node savings.

## 5. Quiescence transposition-table changes

**Source.** `ml-quiescence`; [ChessSI PR 157](https://github.com/LupeHiguera/ChessSI/pull/157) reports a combined TT and evaluation-cache result in another engine. The report's suggestion that Machete needs the same mechanisms is outdated. Blob checks against tag `efd4ca8` confirm Riposte's `search.mach` already probes/stores depth-zero quiescence entries and `eval.mach` already caches network outputs.

**Question.** Helium separately hypothesized using non-cutoff main-search TT bounds to refine quiescence stand-pat. This is not what the primary result isolated, and the mathematical validity of using a bound on a searched position as a bound on its static evaluation has not been established.

**Decision.** Do not implement as a shortcut. First audit bound meaning, repetition/history and mate handling in the tagged source. If a well-defined variant survives correctness tests, evaluate with a disabled control and fresh paired clocks. The combined ChessSI Elo result cannot be assigned to Machete.

## 6. History-aware move sets

**Source.** `ml-preference`, `ml2-piece-agents` and the private Torch ambiguity audit archived locally. The 238/240 figure counts draw claims lost when history is removed, not engine move differences. A later selected Riposte replay compared best moves separately. The full-fit model's 1,831 misses are selected training residuals, not an unbiased playing-strength sample.

**Question.** Can an original training target reward outcome-preserving alternatives while accounting for history, conversion and the risk of conceding a draw?

**Decision.** Reserve unseen opening groups, use independent rules and Machete search for supervision, and treat third-party engines only as offline diagnostic comparators. The 316 plausible alternatives are a threshold-dependent review set. A new network must be exported, checked and tested at equal clock against frozen Riposte before promotion.

## Primary-source and implementation checks still needed

- Verify linked claims from individual Helium batches as they arrive. A title, abstract or claimed Elo in a research report is not independent verification.
- Check exact tagged-source and binary lineage before assigning an implementation status to a running executable.
- Avoid repeating an indexed technique solely because its broad topic is marked `unknown` in the initial triage. Compare the exact mechanism with the experiment ledger.
- Keep RabbitPC clear and use the verified farm hosts for searches, builds and matches.

