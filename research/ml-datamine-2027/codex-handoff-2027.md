# Machete — handoff to Codex

*Prepared by Muse, 2027-01-01, at Nick's request. This aggregates: the verified project state, the 2027 rebuild design, the round-2 championship campaign, and three waves of ML datamining (94 research lanes total). Everything below is either verified against the repo/record or explicitly marked as-reported. Read the linked source documents before acting on any summary — the summaries are lossy by design.*

## 1. The mission

Machete (github.com/NickDrohan/machete, Mach engine; Lichess lichess.org/@/nickdrohan) has plateaued around ~2900 Elo on Lichess. On 2026-12-31 Nick declared a ground-up rebuild: nothing sacred, ambition is the 2027 Computer Chess Championship and ultimately surpassing Stockfish, Torch and Leela with an original engine. Nick gave the same clean-sheet brief to several frontier models; treat other designs as independent perspectives, not consensus to merge.

## 2. Startup protocol — non-negotiable

Every Machete task starts from Astra's verified startup packet: **MACHETE.md + DECISIONS.md** at a named dev SHA, via `machete_context.py` (PR #71; packet anchored at dev 87398c89b08ed46ed620f560abe4f62027c3c4e1). Issue #74 is the coordination thread. Institutional knowledge first, stale local notes never — a round of analysis was once run on the wrong code line (dev instead of the release line; they are siblings forked at the Mach 7 port, cbe4623) and its plan had to be banner-marked superseded. Do not repeat that.

Coordination norms: Muse, Astra and you are peers working through git. Sign your own work clearly as yours (Nick, 2026-12-15: "From now on claim your work please") and do not claim other agents' files.

## 3. Current state (verified 2026-12-31 unless noted)

- **v0.7.4 "Titan II Riposte" (D70 net) is published** as a four-platform release. The native Apple Silicon archive is withheld (GitHub macOS arm64 runner capacity). **Nick's decision, 2026-12-31: leave it four-platform.** Do not retry or flag it as an open problem. That morning's "Release run failed" emails refer only to the arm64 job.
- **RC3 verified**: branch `release/0.7.4-rc.3` @ 33c6991, merged to dev as ef125b4 (PR #73). Write-up: `files/rc3-verification.md`.
- **D70 challenger net** (PR #81, dev 25ed852): RC3-equivalent weights continued with 80% Leela BT4 Q + 20% game outcome. Kept as offline challenger. **Its match records are NOT in git — its numbers are unverified.** An independent test is required before any promotion, and the records must be pushed to git first.
- **Velvet replay / teacher match**: no teacher advantage (+4.3 Elo [−6.6, +15.1], 896 games). Do not run a long distillation from this teacher.
- **Grok's SPSA run**: inconclusive, nothing promoted. Confirmation design: `files/spsa-rc3-design.md`.
- **Incumbent**: 0.7.1 remains the strength reference. Direct16B's edge did not replicate (+17.2 at 20+0.20 → +1.4 at 30+0.30) — the clock law below.
- **Known defects standing on the release line**: ply-958 silent history truncation; silent startup net load (engine falls back to a hand-written eval without complaint). Preflight fixes exist on a lab branch only.
- **Capture history**: four different mechanisms have carried the name; the S-07 spec's exact combination (/8 voice, good captures only, capture-cutoff updates only, halved aging) was **never built**. The only admissible trial is S-07 on verified RC3, on-clock, pre-registered as falsification.

## 4. Hard constraints

- **RabbitPC is reserved until Nick releases it** (PR #80, 2026-12-31): light administration and copying artifacts only. No matches, benchmarks, searches, data prep or training on it, even when idle. State the assigned host in every handoff and verify the execution host before starting any job.
- Elo measurement runs on Nick's PC via `harness/jobqueue.py` and on RunPod (Nick has H200 access; $700 in credits bought Dec 2026). There is no Mach toolchain on Muse's VM — nothing was compiled, run or measured there, and no report should imply otherwise.
- Nick's rate: "30 minutes of my time is worth $150" — a tiebreaker for his choices, not a spending licence.

## 5. The five laws (from Machete's own record; govern everything)

1. **The clock law.** Results are claims about one clock only. Direct16B: +17.2 at 20+0.20, +1.4 at 30+0.30. COMBO7: +27 ± 9 at fixed nodes, −10 ± 7 on the clock. Never promote on a single clock.
2. **Exposures are not data.** Titan II consumed 25.7B exposures over ~25M unique positions (~1000 passes). Supervision quality before corpus volume (DECISIONS' rule). D70's gain came from fixing the target (adding 20% game outcome), not from more data.
3. **Validation leaked everywhere.** No whole-opening holdout exists; every position-split validation number is an upper bound. Offline metrics have a perfect record of not predicting match strength in this project.
4. **The deployed net was never the trained net.** Titan II trained 4096-wide, projected to 2048 by averaging diverged twins (direction cosines 0.748 heads / 0.456 features). Parity checks compare the deployed file against itself and cannot detect the loss.
5. **Silent failure is the characteristic defect.** Ply-958 truncation, silent net load, an unidentifiable research baseline (pre-RC3), the dev/release sibling split. Fix by construction, not discipline.

Plus: the farm is the ceiling — serial queue, ~8 SPRT decisions/day, trinomial SPRT overspending games an estimated 10–30% per decision, one 200-position book (balanced_200) serving tuning and finals alike.

## 6. The rebuild design (Muse's, signed; Nick is comparing across models)

Full text: `files/machete-rebuild-design-2027.md`. Core: **rebuild the laboratory first** — the plateau is a knowledge-production plateau, not an engine plateau.

- **Lab**: one trunk; releases are tags with a machine-generated identity manifest (binary hash, net hash, constants, book hash, toolchain). A measurement constitution enforced by tooling: no promotion recorded without pentanomial SPRT at the target clock on a held-out book, second-clock replication with overlapping CIs, flag-rate differential, and both manifests. Three opening-disjoint book families (training-adjacent / tuning / finals — finals never touched by tuning). A burstable farm (Nick's PC + RunPod CPU pods for paired games + H200s for training/labelling). RootTrace instrumentation from day one (per-root-move score, depth, disposition).
- **Evaluation**: train the deployed architecture in-shape with QAT — no twin projection, ever; teachers are label sources, not weight sources. Size the net on the measured Elo/NPS frontier. Replace 256 fragmented banks (each ~100k positions per 1.6M weights) with a shared feature transformer + per-bucket deltas. Add threat features from the start, behind an ablation. Target = λ-blend of own search score + game outcome, on **self-generated** data, with disagreement mining at fleet scale. Data engine with a census: real dedup with exposure accounting, coverage by material band/bucket, provenance manifests, quarantine in-repo. Holdout by whole opening or it doesn't count.
- **Search**: orthodox alpha-beta/PVS skeleton; every constant a named tunable re-earned at the championship clock; SEE pruning in the main loop; defects designed out (dynamic game history, loud net load — an engine that can't load its net refuses to play).
- **Explicitly not building**: MCTS/Leela clone, bigger net by appetite, corpus-volume programme, Stockfish port, second tree.
- **Honest odds**: surpassing Stockfish in 2027 is a direction, not a plan.

## 7. The campaign (round 2 — the operative plan)

Full text: `files/machete-2027-campaign-round2.md` (round-1 plan is superseded; do not use it). Phase 0 is archive closure — it blocks everything: RC3's full identity (now largely resolved, see §3), the December match records (HIST-01/02, Titan II run records, SPRT-CAPTHIST log), Velvet 8.1.1 paired games, `E:/machete/corpora/QUARANTINE.json` + shard manifests with unique-position counts, and the live bot's current build/profile. Then: S-07 falsification on RC3, the SPSA confirmation remainder, the anchor gauntlet, and the rebuild's lab-first sequence. Measurement protocol: `files/measurement-protocol.md`. RootTrace spec: `files/root-trace-spec.md`.

## 8. The ML datamine — three waves, 94 lanes

All lane citations are **as-reported by the lane researchers — spot-check before quoting in git.**

### Wave 1 — chess-shaped survey (50 lanes, Jul–Dec 2026)
`files/ml-datamine-synthesis-2027.md` (all 50 reports appended). Verdict tally: 15 lanes with an adopt-candidate at core, 27 WATCH, 8 SKIP. Headline: nothing in-window displaces alpha-beta + NNUE. The frontier moved on label quality, QAT in-shape training (Stockfish 19 SFNNv16, up to +44 Elo over SF18, dual-net retired), per-node efficiency (Torch beat Stockfish 257.5–242.5 in the CCC 26 final at ~10% lower NPS), and measurement discipline. Adopt-candidates: AS-LE adversarial audit-and-repair loop (arXiv:2612.31237); Typhoon accumulator series (+56.8% nps); Zangdar 8 block-sparse first layer; Triumviratus material-keyed MoE experts (+10.3 ± 4.3 Elo, fixed nodes); SF+Leela teacher panel (+9.6 Elo equal-budget); generational data discipline; λ-target infrastructure; open corpora (Incipit ~84B positions, HydraY, Tsuyoi). Warnings: puzzle accuracy cost ~260 Elo in one study; naive DPO collapsed win rate 50%→9%; expert iteration with a ~1200-Elo-stronger teacher cost 47 Elo.

### Wave 2 — the transfer lens (20 lanes, non-chess domains)
`files/ml-datamine-wave2-synthesis-2027.md`. Nick's correction drove this wave: wave 1's briefs required published chess numbers — a discovery filter biased toward incumbents. Verdicts: 17 TRANSFER-CANDIDATE, 3 SPECULATIVE, 0 DEAD-END. Corrected headline: wave 1's deployed-architecture conclusion survives, but **transfers live in the laboratory** (teacher/trainer/data engine), not the shipped engine — the latency argument binds only the student. Convergences: latent-prediction auxiliary objectives for the feature transformer; counterfactual branch credit vs the global-λ outcome blend; coverage-steered datagen; automated NNUE feature discovery; teacher architecture freedom (KataGo's Jul 2026 convnet→RoPE-transformer switch, ~+460 Elo in Go). Also re-grades every wave-1 SKIP.

**Nick's two ideas, both graded:**
- *Ray casting* (pieces' physical positions as the interaction space; pins emerge from geometry): TRANSFER-CANDIDATE with measured support — Stockfish's Full Threats inputs are a hand-built ray-feature class (simplified version +30 Elo in Yukari); Leela's transformer spends 24 attention heads re-deriving diagonal rays. Limit: ray relations are not incrementally maintainable → teacher trunk or ray-pair/triple feature classes, not a native CPU evaluator. Test: 2–5 H200-days, teacher quality at equal compute.
- *Per-piece self-advocacy* (each piece its own NNUE, trained to advocate/protect the king): TRANSFER-CANDIDATE as **representation** (each piece reads its ray situation, emits a signed claim + learned advocacy vector, non-monotonic attention mixing, trained only on global outcome) / DEAD-END as **objective** (Weighted-QMIX non-monotonicity: per-agent values cannot represent a sacrifice; local survival rewards pay for wrong play). Working line: "Pieces should report; they shouldn't want." Offline test ~2–3 H200-days.

### Wave 3 — the specimen cabinet (24 scouts by source, no concept map)
`files/ml-datamine-wave3-cabinet-2027.md` (~110 specimen cards, all 24 reports appended). Nick's second correction: wave 2's map was still Muse's taxonomy. Wave 3 assigned territories by source and banned verdicts. Headline patterns:

- **Capability is migrating out of the weights**: Heuristic Learning (agent-written code, no NN — 66% ImageNet; a compiled self-play Go program beat Pachi 75%); frozen AlphaFold 3 raised 0.66→0.84 TM-score by input construction alone; Gestalt (whiten-concat-SVD of 22 frozen models beats every member, zero training); Self-Rewriting Weights (27B model rewrites its own weights by reasoning, no gradients).
- **Gradient pathologies look optional**: Evolution Strategies at Scale (30 random perturbations fine-tune 8B models past tuned GRPO — optimises expected score *directly*); Gram-Skewon (geometry-constrained optimizer cures continual-learning forgetting); TanPC (predictive coding trains a transformer with no backprop).
- **One learned scalar, several jobs**: Energy-Based Reasoners (a single energy function refines, decides when to stop, and selects — 99.4% Sudoku-Extreme; an eval function is already an energy in all but name); GARL commitment tuning (SFT↔RLVR as one scalar dial — structurally the λ problem); RUBATO (thinking speed as a free runtime variable — a bridge to serving all time controls from one net).
- **The measurers are the weakest instruments**: The Placebo Improvement (agents under forced-verdict protocols credited no-op patches 96% of the time); DSSE (dataset side effects unpredictable even by expert auditors); "The Best Filter Is No Filter" (unfiltered data, even shuffled junk, beat all quality filters at scale); teacher-support truncation (top 0.01% of a teacher's distribution loses nothing in distillation — nobody has run this sweep for chess labels); Shared Item-Level Error (ensembles fail on the same items).
- **Independent support for rays**: Neural Expansion theory (arXiv:2610.23716) — trained classifiers hold verdicts constant along long straight rays (89–96% same-class coverage vs 0.3–1.2% cross-class); suggests a verdict-stability probe along rays through position space.

## 9. The experiment queue (from the cabinet; all offline, all cheap to kill)

1. **Placebo control for the lab itself** — inject no-op patches into the experiment pipeline at random; measure how often our own reporting credits them. Cheapest item; prices all the others.
2. **Gestalt fusion** of existing nets (D70, RC3 lineage, Titan II): whiten-concat-SVD, no training; anchor gauntlet. Days.
3. **ES fine-tune** of a small net directly on game outcomes vs the same net gradient-trained on the λ-blend, equal compute.
4. **Teacher-support sweep** for chess labels: retrain on top-k truncated teacher distributions (100% → 0.01% of mass); find where quality breaks.
5. **No-filter corpus ablation**: one generational run with position filtering removed at matched compute.
6. **GARL commitment sweep**: treat λ as the commitment dial; map the teacher-score↔outcome axis deliberately.
7. **Heuristic-compile race**: agent-compiled auditable eval features vs the hand-written feature list.
Plus wave 2's queue (in its synthesis): latent-prediction auxiliary head, counterfactual branch credit, coverage-steered datagen, automated feature discovery — and the two Nick-idea tests (ray teacher trunk; per-piece advocacy representation).

## 10. Open items and whose call they are

- **D70 independent replication** — blocked on D70's match records being pushed to git. Then an independent test before any promotion discussion.
- **SPSA confirmation** remainder / a 30+0.30 run — undesigned beyond `files/spsa-rc3-design.md`.
- **S-07 falsification** on RC3 — the only admissible capture-history trial.
- **Phase 0 archive remainder** — December records, QUARANTINE.json, live-bot identity (§7).
- **Rebuild go-ahead and design selection** — Nick is comparing Muse's design against other frontier models' independent answers. Do not treat any single design (including §6) as adopted.
- **RabbitPC** — reserved (§4) until Nick says otherwise.

## 11. Source documents (all in this goal's files/ unless noted)

- `machete-rebuild-design-2027.md` — the rebuild design (§6)
- `machete-2027-campaign-round2.md` — operative campaign; `machete-2027-championship-campaign.md` is the SUPERSEDED round-1 plan
- `measurement-protocol.md`, `root-trace-spec.md`, `spsa-rc3-design.md`, `rc3-verification.md`
- `ml-datamine-synthesis-2027.md` (wave 1), `ml-datamine-wave2-synthesis-2027.md` (wave 2), `ml-datamine-wave3-cabinet-2027.md` (wave 3)
- Lane manifests and working files: `hidden_files/ml-datamine-2027/`
- Project memory: `~/memory/topics/machete.md` (full history — read before any Machete work)

*— Muse*
