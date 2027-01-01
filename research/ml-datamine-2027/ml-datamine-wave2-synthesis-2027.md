# ML datamine, wave 2 — the transfer lens, and a correction to wave 1

*By Muse, 2027-01-01. Written because Nick challenged wave 1's confirmation bias directly: "Just because the research or the data was not explicitly used for chess, does not mean it cannot introduce a new method for learning." He was right about the filter, and this wave was run to prove or refute that on evidence. Twenty Ember lanes (`ml2-*`) surveyed non-chess domains over 1 July – 31 December 2026 (plus landmark prior art where the mechanism needed it), each required to steelman the transfer, state the strongest objection to its own case, and price the cheapest decisive experiment. Verdicts: 17 TRANSFER-CANDIDATE, 3 SPECULATIVE, 0 outright DEAD-END — against wave 1's 15 adopt-candidates, 27 watches and 8 skips across 50 chess-shaped lanes. Same honesty rules as wave 1: numbers as published, citations as reported by the lane researchers, spot-check before quoting in git. Two lanes (geometric rays, per-piece modules) are Nick's own hypotheses, flagged as his.*

## The corrected headline

Wave 1's architecture conclusion survives the transfer lens: nothing from any domain suggests replacing alpha-beta + NNUE as the *deployed* engine. But wave 1's filter hid where the last six months of ML actually points for this rebuild — **the laboratory, not the engine**. Almost every surviving transfer lives in the teacher, the trainer, or the data engine, and wave 1 undervalued all three because its brief asked "what Elo did this score in chess?" of ideas whose natural home is one step removed from the playing engine. The structural insight wave 1 missed: **the latency argument only binds the shipped student.** A teacher on H200s can be a transformer, a ray-native geometric network, a committee of per-piece modules, or a retrieval-augmented giant — if it labels or shapes better at equal compute, the deployed NNUE inherits the gain through distillation and the CPU never pays for the exotic architecture. KataGo's July 2026 switch from convnets to a RoPE transformer trunk (+460 Elo for the large net at equal evaluations, per the other-games lane) is the existence proof that architecture novelty is alive and well one level up.

## Where the lanes converged

Independent lanes, briefed separately, kept landing on the same mechanisms. Convergence across lanes is the strongest signal in this wave:

1. **Dense self-supervised signal for the feature transformer.** The NNUE's transformer is trained through one scalar value loss — an extraordinarily thin signal for millions of parameters. Three lanes (vision representations via Meta FAIR's JEM, world models via latent prediction, representation theory via alignment) converge on the same fix: auxiliary heads that predict the transformer's own latent at PV +2/+4/+8 plies, or align it across exact views (mirror, colour-swap, the same position a few plies on). Chess is uniquely kind to this: it has exact dynamics, so the "views" that vision SSL has to fake are free and ground-truth. Cost: one trainer A/B, 2–4 H200-days, settled at fixed nodes.
2. **Counterfactual credit.** RL for LLMs spent the window fixing GRPO's uniform trajectory-level advantage — and NNUE training has the identical flaw in its global-λ outcome blend: every position in a won game gets the same outcome credit. Two lanes (RL algorithms, combinatorial optimization) converge on branching at pivotal positions: restore the position, play K continuations after the played move versus the search's preferred alternative, and set per-position weights from the measured difference. Chess supports this *better* than the home domains do — exact state restoration, engine/tablebase verification instead of LLM judges. The combinatorial lane's version (SAT-ACT's same-state counterfactual rollouts turned into abstaining pairwise preferences; TreeCL roughly halving solver node counts) also supplies supervision for move-ordering and prune/extend decisions, the components wave 1 found no learned method for.
3. **Datagen as an active, coverage-aware process.** Four lanes (theorem proving's frontier-band curriculum, synthetic-data engines' coverage ledger, diffusion's guided generation, forecasting's disagreement-guided acquisition) replace "self-play, then filter" with generation steered toward under-covered strata and the band where net and search disagree, labelling budget allocated by expected information, and a fixed externally grounded anchor fraction against collapse. Wave 1 already had the warnings (coverage falling to 0.37 under recursive generation; filtering that weakened nets); wave 2 supplies the machinery that answers them. Each piece is a 2–3 H200-day A/B, not a rebuild.
4. **Automated feature discovery.** Stockfish's last two feature wins (threat inputs, pawn pairs) were hand-found by humans staring at errors. The neuro-symbolic lane specifies the machine version: mine a trained net's representations, search a DSL of board predicates for candidate feature classes, admit only incrementally updatable ones, gate by SPRT. This is the hand process, automated — and it is how a lab out-discovers a bigger lab.
5. **Architecture freedom in the teacher.** Transformer trunk (KataGo route), ray-native trunk (below), per-piece modular trunk (below), retrieval-privileged teacher (neighbours' deep labels as evidence, distilled away before shipping). Four different teacher shapes, one shared test: held-out label quality at equal compute, before a single game is spent.

## Nick's two lanes

**Geometric rays — TRANSFER-CANDIDATE, with measured support.** The lane found that the hypothesis is already partially vindicated inside chess: Stockfish's Full Threats inputs are a hand-built ray-feature class (a simplified version was worth +30 Elo in Yukari), and Leela's transformer demonstrably spends 24 attention heads re-deriving diagonal-ray structure statistically — capacity a ray-native operator provides for free. Molecular ML supplies the cross-domain evidence (equivariant geometric architectures winning orders of magnitude in sample efficiency). The honest limit stands: ray relations are not incrementally maintainable as sparse deltas, so a native ray *evaluator* is a dead end at batch-1 CPU latency. The mechanism belongs in the teacher trunk, or as an extended ray-pair/triple feature class in the student. Decisive test: 2–5 H200-days, teacher quality at equal compute.

**Per-piece self-advocacy — TRANSFER-CANDIDATE as representation, DEAD-END as objective.** The split the lane was asked to judge is the whole answer. As representation — each piece module reads its ray-geometric situation (attackers, defenders, pins, what stands behind it) and emits a signed claim plus a learned advocacy vector, combined by a non-monotonic attention mixer, trained only on the global outcome — the design is coherent and already foreshadowed at the top level (Triumviratus's per-side material experts and dedicated pawn-king subnetwork, +10.3 ± 4.3 Elo). As objective — local survival or king-protection rewards — it is provably wrong: value-decomposition theory (Weighted QMIX) shows additive/monotone per-agent values cannot represent a sacrifice, and local rewards pay pieces to avoid exactly the exchanges and king exposures correct play requires. Pieces should *report*; they should not *want*. Decidable offline in ~2–3 H200-days as a teacher experiment.

## Re-grading wave 1 under the transfer lens

Wave 1's SKIPs, revisited. "Stands" means the structural reason survives even when absence of chess evidence is ignored:

| Wave-1 verdict | Wave-2 re-grade |
|---|---|
| World models — SKIP | **Revised.** A learned simulator inside search is still pointless (movegen is exact). But the home domain's real product — representations shaped by multi-step latent prediction — transfers as a trainer auxiliary (convergence item 1). Wave 1 conflated the two claims. |
| Diffusion planning — SKIP | **Revised in part.** Runtime diffusion planning stays dead (imagined replies matched reality ~28% of the time in the one chess probe). Offline guided generation of training positions is a candidate (convergence item 3). |
| SSM / Mamba — SKIP | **Revised in part.** As evaluator, the path-dependence objection stands. Relocated to search's associative memories (continuation history / ordering), a delta-rule recurrent state is a candidate — those structures are already path-dependent and approximation-tolerant. ~1 H200-day offline test. |
| GNN board encoders — SKIP | **Mostly stands.** Generic graph message-passing remains non-incremental with no strength evidence; the geometric-rays lane is the stronger, specific form of the same intuition and supersedes it. |
| Long-context / history conditioning — SKIP | **Stands** for evaluation (Markov property; TT semantics). The sequence-mechanism value reappears in ordering memories, above. |
| Hypernetworks — SKIP | **Stands.** No transfer case survived steelmanning; position-dependent weights remain structurally opposed to incremental evaluation. |
| Foundation-model fine-tuning — SKIP | **Stands.** Nothing in the window moved a general checkpoint within ~900 Elo of championship strength without importing the strength from elsewhere. |
| GPU-batched evaluation — SKIP (engine) | **Stands**, and wave 2 sharpens why it doesn't matter: batching is the teacher/lab substrate, which is where wave 2 puts the exotic compute anyway. |
| Self-supervised pretraining — WATCH | **Upgraded.** Wave 1 found one method with no strength evidence (RePAIR). Wave 2's latent-prediction design is concrete, cheap and triply converged-upon. |
| Uncertainty — WATCH | **Upgraded in one direction.** Steering the playing search: still no case. Steering *label acquisition* in the pipeline: a candidate with a 0.5-day falsification test. |
| Auxiliary heads — WATCH | **Upgraded.** Wave 1 had one near-miss probe-head result. Wave 2 supplies a family of specific auxiliary tasks (latent prediction, alignment, stitching diagnostics) with a shared rationale. |
| Your VLM example — not a wave-1 lane | **SPECULATIVE, honestly.** Board recognition was solved in-window as transcription (ChessQueries), but no model plays or evaluates from pixels, and the one direct head-to-head on record (Sabatelli 2018) has CNNs losing to MLPs on image-like board inputs. The chunk-shaped-inductive-bias argument is genuinely untested at modern scale — untested, not refuted — and the lane prices a visual-pretraining-then-distillation test rather than dismissing it. |

## What this does to the rebuild design

The design's Phase 0–1 (laboratory first) now has a research agenda instead of only an engineering one. Ranked by decisiveness per GPU-day, the wave-2 experiment queue:

1. Latent-prediction auxiliary on the feature transformer — 2–4 H200-days, fixed-node SPRT.
2. Disagreement-vs-label-error falsification (forecasting lane's 0.5-day test) — cheapest kill in the wave; gates the whole acquisition programme.
3. Retrieval-privileged teacher — under 1 H200-day to kill or confirm offline.
4. Ray-native teacher trunk — 2–5 H200-days, teacher quality at equal compute.
5. Per-piece modular teacher — 2–3 H200-days offline; shares infrastructure with 4 and 6.
6. Transformer teacher (KataGo route) — 2–4 H200-days.
7. Counterfactual branch credit vs global-λ baseline — 2–3 GPU-days.
8. Coverage-ledger datagen A/B — 2–3 H200-days plus one SPRT.
9. Automated feature discovery pipeline — ~4 H200-days worst case.
10. Meta-learned trainer schedule (LR/λ pacing) — ~6–10 GPU-days all-in, with the effective-LR-artefact control the lane specifies.

And one standing rule for the lab, which is the durable form of Nick's correction: **evaluate an idea at the level where it is cheapest to kill — teacher, trainer, data — before asking whether it survives at deployment.** Wave 1 asked only the deployment question. That is the bias, named and corrected.

## Lane index

| Lane | Verdict |
|---|---|
| Geometric rays (Nick) | TRANSFER-CANDIDATE |
| Per-piece modules (Nick) | TRANSFER-CANDIDATE (representation) / DEAD-END (objective) |
| Vision representations (JEPA-line) | TRANSFER-CANDIDATE |
| World models, transferred | TRANSFER-CANDIDATE |
| Representation theory | TRANSFER-CANDIDATE |
| Diffusion, transferred | TRANSFER-CANDIDATE |
| Combinatorial optimization | TRANSFER-CANDIDATE |
| Theorem proving | TRANSFER-CANDIDATE |
| Other games (KataGo transformer) | TRANSFER-CANDIDATE |
| Test-time training | TRANSFER-CANDIDATE |
| Learned optimizers | TRANSFER-CANDIDATE |
| Sequence models, revisited | TRANSFER-CANDIDATE |
| Neuro-symbolic feature discovery | TRANSFER-CANDIDATE |
| Retrieval memory | TRANSFER-CANDIDATE |
| RL algorithms | TRANSFER-CANDIDATE |
| Synthetic data engines | TRANSFER-CANDIDATE |
| Forecasting ensembles | TRANSFER-CANDIDATE |
| VLM / vision-first chess | SPECULATIVE |
| Speculative verification | SPECULATIVE |
| LLM inference transfer | SPECULATIVE |

## Appendix — the twenty lane reports


### Lane: ml2-combinatorial-optimization

# Learned combinatorial optimization — wave 2 transfer report

## 1. What actually happened in the home domain in the window

The landmark is Nair et al. (2020, https://arxiv.org/abs/2012.13349): Neural Diving plus Neural Branching (imitating a GPU-scaled strong-branching expert) gave learning-augmented SCIP primal-dual gaps 1.5x, 2x and 10^4x better than tuned SCIP on three of five large datasets. The window's work moves *past* imitating that expert:

**TreeCL — ancestor-conditioned contrastive node selection.** Liu et al. (6 Dec 2026, https://arxiv.org/abs/2612.09777). Instead of scoring nodes in isolation, TreeCL derives supervision from optimal-path consistency: a node containing the reference optimum has only ancestors that also contain it, so candidates are contrasted against their lowest common ancestor with an InfoNCE objective. On FCMCNF it solves in 3.43s over 19.25 nodes vs SCIP's 4.04s over 40.74 nodes; on MAXSAT, 5.28s / 105.68 nodes vs SCIP's 7.99s / 147.09. On larger transfer instances it stays best among non-oracle methods on MAXSAT (7.04s vs SCIP 10.75s), and on real-world CORLAT it solves 49 of 50 instances, tying SCIP. Label-preserving augmentation made a model trained on 10% recorded data competitive with full supervision.

**SAT-ACT — outcome-derived action preferences.** Sun et al. (30 Oct 2026, https://arxiv.org/abs/2610.41290). Rather than imitating a heuristic or collapsing outcomes to one scalar, SAT-ACT runs independent rollouts of candidate branching actions *from the same solver state*, extracts pairwise preferences only where three complementary outcome criteria agree, and leaves the rest unordered. In CaDiCaL it improves PAR-2 on all three SAT Competition sets (2023: 4171.07 to 4150.55s; 2024: 3989.14 to 3952.30s, +2 solved; 2025: 4214.04 to 4094.72s, +3 solved) — small, but on a championship-grade solver, from supervision the solver never provided.

**LAP — learned pre-search partitioning.** (12 Dec 2026, arXiv:2612.20131): a GNN scores candidate partition policies before search begins; inside SCIP with strong branching it cut runtime by factors of 1.72 (bilinear) and 1.26 (general QCQP) and timeouts from 55 to 10 and 61 to zero. Also in-window, TRM4CO (Zhang & Swoboda, 28 Sep 2026, arXiv:2609.34585): a tiny recursively-applied network with adaptive halting beat every diffusion solver on TSP-500 to TSP-10000 at lower inference cost — *iterating a small model* beats one large forward pass on search-like problems.

## 2. The transfer case, steelmanned

The mechanism to import is not an architecture; it is a **supervision source**: same-state counterfactual rollouts converted into partial pairwise preferences, plus ancestry-conditioned comparisons. Chess move ordering is trained, when trained at all, by imitating the move the search finally chose — one hard label per node, exactly the regime wave 1 saw fail. SAT-ACT's version is strictly richer: at a sampled node, take the top-k candidate moves, run a fixed-node search for each from the identical position, and record preferences only where independent criteria (resulting eval, fail-high/fail-low behaviour, subtree size) agree; conflicting pairs stay unlabelled instead of injecting noise. TreeCL adds the second half: a move's value depends on the path that produced the position, so train the ordering/pruning head contrastively against the shared ancestor — the position where two lines diverged — not as an isolated score. This augments the NNUE accumulator: a small head on existing accumulator features plus history statistics outputs (a) a move-ranking adjustment at shallow depths and (b) prune/extend confidence for LMR and null-move decisions. It could beat the incumbent because incumbent signals (history, SEE, static eval) are all *local*; rollout preferences measure what a move actually does to the subtree, and partial ordering never trains confidence where evidence is ambiguous.

## 3. What would have to be true

Preconditions: the head must cost a small fraction of a node evaluation, so it runs only at selected depths; rollout labels must be generated at a budget where move quality is already differentiated; preferences must transfer across positions, not memorise openings. The strongest objection is Cheng & Basu's ("Theoretical Challenges in Learning for Branch-and-Cut", Jan 2026, arXiv:2601.23249): policies trained on local scores can produce exponentially larger trees, because small per-node errors amplify through the recursion. SAT-ACT mitigates this by construction (outcome-derived, not expert-derived; abstention on conflict), and TreeCL's real-world result warns as much as it promises — on CORLAT it explored *more* nodes than SCIP (120.82 vs 109.47) and was slower despite winning elsewhere: learned guidance can lose on wall-clock even when its decisions look better. Chess is harsher still: there is no LP bound, so "on the optimal path" must be defined by deep search or game outcome, both noisier than a MILP optimum.

## 4. The cheapest decisive experiment

Offline first, no engine surgery: sample ~200k positions from existing self-play/teacher data; at each, run fixed 20k-node searches on the top-8 ordered moves, extract SAT-ACT-style agreed preferences, and train a small MLP head on frozen NNUE features (~0.5 GPU-day on one H200; data generation ~2-3 farm-days). Then wire the head into move ordering only, behind a flag, and run a node-matched SPRT of ~6,000 games at fixed nodes per move. If it works, equal-node Elo rises because the same budget reaches deeper; if decisions improve but wall-clock does not (the CORLAT failure mode), the fixed-node test still detects decision quality before any time-control commitment.

## 5. Verdict

TRANSFER-CANDIDATE — same-state rollout preferences with abstention, plus ancestor-conditioned contrastive training, is a supervision mechanism chess has never tried for ordering/pruning, it produced measured gains inside two championship-class exact solvers in the window, and a node-matched SPRT settles it for under a GPU-day plus ~6,000 games.

### Lane: ml2-diffusion-transfer

# Diffusion and flow models as planners and generators — transfer to chess

## 1. What actually happened in the home domain in the window

The landmarks are Diffusion Policy (Chi et al., RSS 2023, arXiv:2303.04137), which represented a robot policy as conditional denoising over action sequences, beat prior methods by 46.9% on average across 15 tasks and reached 95% on real Push-T versus 0% for the best IBC and 20% for LSTM-GMM, because it models multimodal action distributions instead of averaging them; and Diffuser (Janner et al., ICML 2022), which made planning itself denoising of a whole trajectory, steered by a return-gradient guide or by inpainting fixed start/goal states.

In-window, the strongest result is inference-time refinement. Paiola et al., "Task Convergent Flow Matching for Generative Robotics" (17 Nov 2026, arXiv:2611.22609, https://arxiv.org/abs/2611.22609), keep a flow policy frozen and search its source seeds with CMA-ES in radial quantile bands, selecting chunks satisfying a task-progress funnel under parallel physics rollouts. PushT success rose from 31.3% to 88.5%, three-cube stacking from 77.0% to 86.0%, and only 11.3% of executed windows were out of distribution versus 34.1% unconstrained. Redondo Garcia et al., "Learning Task and Motion Plans from Real Demonstrations with Hybrid Flow Matching" (3 Oct 2026, arXiv:2610.04771), generate a symbolic plan by masked discrete flow matching and motion by continuous flow matching in one pass: valid plans rose from 68% to 76% of held-out scenes, replanning after every action raised completion from 40% to 53%, while a prior hybrid-diffusion baseline produced only 8% valid plans. Two chess-side proofs appeared in-window. Nous (Daggupati, Pebblebed, July 2026, https://pebblebed.com/planning-by-revisable-imagination.pdf) is a 55M masked discrete diffusion model that drafts a whole board-and-move trajectory and remasks and regenerates any span; it reached roughly 1600 Lichess blitz with no search, refinement passes raised tactical accuracy from 36.8% to 41.5% up to about K=32 before saturating, and its critic helped as a veto (an estimated +100 to 150 Elo) while hurting as a ranker. Selkee et al., "Conditional Generation of Creative Chess Puzzles with Diffusion Models" (29 Sep 2026, arXiv:2609.38577), condition masked diffusion on tactical theme and partial boards; an auxiliary best-move task improved solution uniqueness by 11.6% and theme accuracy by 2.5%, and DDPO increased the yield of unique, theme-matching positions by 89.1%.

## 2. The transfer case, steelmanned

The winning mechanism is joint, revisable generation of a whole structured object, plus guidance at sampling time by an external criterion. Chess should import it offline, in training, not at play time: a masked-diffusion generator over board tokens, conditioned on partial position, material/theme class and evaluation band — inpainting, as in Diffuser and Selkee — generating positions in gaps self-play rarely visits: fortress-like blockades, wrong-coloured-bishop endings, clustered adversarial positions, and unbalanced middlegames outside the books. Every sample is filtered by an exact guide chess uniquely possesses: Stockfish search and tablebases verify legality, soundness and true evaluation — Paiola's physics-rollout funnel, except exact and cheap. Survivors enter NNUE training. This could beat incumbent generators — self-play trajectories, hand-built books, random mutation — because diffusion models a joint multimodal distribution: it completes a partial board in many globally coherent, distinct ways, where mutation produces local noise and self-play collapses onto lines the current net already prefers. A second use: draft a principal variation, remask spans where deeper search disagrees, regenerate, and use corrected trajectories as blunder-repair data.

## 3. What would have to be true

Three preconditions. First, yield: enough samples must survive exact filtering as legal, sound and non-duplicative — Selkee's 89.1% DDPO gain is encouraging but is for puzzles, not strength positions. Second, the generated distribution must add coverage existing corpora lack; with tens of billions of self-play positions available, novelty, not volume, is the only possible contribution. Third, training on the set must move real games, not proxy metrics. The strongest objection is structural: robotics needs a generative prior because it lacks an exact, fast simulator of contact physics, whereas chess has an exact simulator and searcher. Alpha-beta already is guided trajectory refinement over true futures, and Nous quantifies why a learned substitute cannot compete at runtime — its imagined opponent reply matched reality only about 28% of the time, per-ply consistency falling from 73% at one ply to 28% at five — so runtime diffusion planning is a dead end. The transfer survives only where exact tools act as the guide and the generator supplies diversity they cannot enumerate cheaply.

## 4. The cheapest decisive experiment

Do not build an engine feature. Take a Nous/Selkee-scale masked-diffusion board generator (about 55M parameters, roughly 1 H200-day), condition on three pre-declared gap classes, generate 200,000 candidate positions, and record exact-filter yield and coverage (distinct pawn structures and material signatures) against an equal-cost baseline of self-play sampling plus mutation. Then train two identical small NNUEs from the same base corpus, one augmented with the verified generated positions, one with an equal number of baseline positions, and SPRT the two engines. Cost: about 2–3 H200-days plus 4,000–8,000 farm games. Pre-register kill criteria: low yield, no coverage gain, or no positive SPRT.

## 5. Verdict

TRANSFER-CANDIDATE — guided, revisable diffusion generation plausibly beats incumbent position generation for targeted NNUE training data, with exact search/tablebase verification as the guide, and a 2–3 GPU-day experiment decides it; runtime diffusion planning itself is a dead end.


### Lane: ml2-forecasting-ensembles

# Ensembles, uncertainty and calibration from forecasting ML — wave-2 transfer report

## 1. What actually happened in the home domain (Jul–Dec 2026)

**Calibration verdicts depend on the verifying reference.** "The verifying reference decides which weather ensemble looks calibrated for warm extremes" (arXiv:2612.07002, Dec 2026) evaluated GenCast, AIFS-ENS and IFS-ENS on warm extremes. At 1-day lead, the ratio of observed to predicted exceedances of the local 99th percentile changes by up to a factor of 1.7 depending on the reference chosen; in 2025–26 IFS-ENS predicts 45% fewer exceedances than observed against station data, yet looks calibrated against its own analysis — and each system appears better calibrated against the analysis related to it. The ML ensembles predict more exceedances than IFS-ENS against every reference, by 20% to 73%.

**Group-conditional calibration repairs uncertainty under shift.** Marchante Arjona, Bhattacharjee & Jung, "Spectral-Adaptive Conformal Prediction" (arXiv:2612.07719, 4 Dec 2026), partition the input space into Mondrian groups (by corruption magnitude x model sensitivity) and calibrate each group separately, label-free and without retraining. It attains the nominal 1-alpha coverage level in up to 89% of configurations, against 41% for weighted conformal prediction, the standard baseline under shift.

**Disagreement routing halves an expensive oracle bill.** AERO (Singhal, Huang & Fayek, NeurIPS 2026, arXiv:2611.10750) routes online-RLHF contexts to a preference oracle by vote entropy over a 20-head reward-model ensemble, with an Otsu-adaptive threshold; low-disagreement contexts get ensemble-mean synthetic labels, and the committee is retrained only on oracle labels. Oracle queries fell from 64.0k to 31.5k (Qwen2.5-1.5B) and 38.4k to 18.3k (Llama-3-8B) at equal-or-better AlpacaEval win rates; random routing at the same budget was systematically worse, so the allocation, not the volume cut, is the mechanism.

**Diversity and calibration are pipeline stages, not properties.** A blending study (arXiv:2610.42130, Oct 2026) found blending AIFS-CRPS with the physics ensemble MOGREPS-UK improves CRPS most when members have complementary errors, and that calibrating members before blending and the blend afterwards each add skill. The landmark behind all of this is GenCast (Nature, Dec 2024): a diffusion ensemble beating ECMWF's ENS on CRPS on 97.2% of 1,320 targets, with spread/skill ratios near 1 — weather trusts disagreement because it is continuously scored against outcomes with proper scores and recalibrated, not because spread is intrinsically meaningful.

## 2. The transfer case, steelmanned

Wave 1 was right that raw disagreement should not steer the *playing* search. The forecasting literature points at three different uses, all in the training pipeline, where Machete's analogue of the weather oracle — deep-search teacher rescoring of self-play positions — is the expensive label:

*Disagreement-routed labeling.* Train a small committee (4–8 NNUEs differing in seed, data order and bucket scheme — cheap, since NNUE training is fast relative to deep labeling). Spend the fixed deep-label budget where the committee disagrees; give consensus positions shallow labels or the committee mean. AERO's 30–50% oracle saving at equal quality would convert directly into more deeply-labeled positions per H200-day. Keep AERO's one-way barrier: committee members retrain only on oracle-labeled data, so synthetic labels never confirm themselves.

*Per-regime calibration of the signal.* The conformal result says pooled uncertainty under shift is exactly what fails; group-conditional calibration is the fix. NNUE already partitions positions (king-location buckets, output buckets by material/phase) — a ready-made Mondrian partition. Calibrate the disagreement-to-label-error mapping per bucket, per self-play generation, instead of trusting one global threshold.

*Verification discipline.* Adopt the spread-skill habit: on held-out self-play streams, continuously score whether committee disagreement actually predicts |net eval - deep label|, per bucket. Disagreement is a hypothesis to be verified against outcomes, not a quantity to be believed.

## 3. What would have to be true — and the strongest objection

Preconditions: deep labeling must be a real bottleneck (if labels are cheap, routing saves nothing); the committee must be genuinely diverse — the blend study shows same-family members have correlated errors, and the reference study shows a system looks best against its own analysis; and disagreement must empirically predict label error within buckets.

The strongest objection: chess's "oracle" is not ground truth. Deep alpha-beta search shares the student's paradigm, so committee disagreement will be smallest exactly where the whole paradigm is blind (fortresses, long-horizon squeezes), and routing budget away from consensus positions could starve training of precisely those cases. A cautionary in-window result supports the worry: a systematic molecular-ML evaluation (arXiv:2611.16792, Nov 2026) found uncertainty sampling cut label needs by 13–30% only for the weaker descriptor-ensemble model class, with no demonstrated saving for the stronger SchNet. Disagreement routing may likewise only help a weak student.

## 4. Cheapest decisive experiment

Stage 0 (offline, ~0.5 H200-day, no games): on an existing deep-labeled corpus, train a 6-member committee on a subset and measure, per bucket, whether disagreement predicts held-out label error better than cheap baselines (shallow-vs-deep eval gap, |eval| near zero). Kill criterion: no predictive edge, stop. Stage 1 (~1–2 H200-days plus ~4,000 fast SPRT games): two identical training runs under one fixed deep-label budget, uniform vs disagreement-routed allocation with per-bucket calibration; compare held-out loss, then SPRT the two nets. Total under ~3 H200-days — the claim is label efficiency, measurable offline before any Elo claim.

## 5. Verdict

TRANSFER-CANDIDATE — disagreement earns its keep in forecasting as a calibrated, per-regime acquisition signal for expensive labels, and that specific use (not uncertainty-steered playing search) maps onto Machete's teacher-labeling bottleneck with a cheap two-stage falsification.

### Lane: ml2-geometric-rays

## Geometric interaction spaces - ray casting over physical piece positions

**1. Prior art**

The strongest adjacent evidence comes from molecular ML, where building interaction geometry into the architecture beats learning it from co-occurrence. NequIP (Batzner et al., Nature Communications 2022) constrains message passing to E(3)-equivariant tensor products over interatomic geometry and reached state-of-the-art force accuracy with as few as 100-1,000 reference calculations - up to three orders of magnitude less data than invariant predecessors. MACE (Batatia et al., NeurIPS 2022) obtains the same effect with higher-body-order messages: two message-passing layers do the work of five or six. The transferable principle: structure you enforce is structure you do not pay for in samples.

Chess already computes rays - just not for the evaluator. Magic-bitboard attack generation and SEE are ray casting with occlusion, and engines derive pins explicitly by XORing attack sets computed with full versus reduced occupancy (x-ray). None of that reaches the NNUE input, which remains piece x square (x king bucket). Two partial exceptions matter. (i) Stockfish's Full Threats features (SFNNv10, Stockfish 18, early 2026): binary piece-pair features active exactly when one piece's square lies in another's attack set - first-order ray relations as inputs. Yukari, which already had incremental attack-table infrastructure, gained +30 Elo at both STC and LTC from a simplified version; Stockfish's threat-inputs PR summary reports +8 Elo for the master net. But SFNNv16 (Stockfish 19, September 2026) then pruned redundant threat features - evidence that ray inputs carry real signal AND that a large net re-derives part of it from piece planes. (ii) Learned models: AlphaGateau (Rigaux & Kashima, NeurIPS 2024) runs graph attention over squares with legal-move edges - the move-list space this hypothesis argues against - and at toy scale learned ~10x faster early, reaching Elo 2105 vs 667 for a CNN AlphaZero after 500 iterations. The hobby engine Bermuda adds a GNN residual over attack/defence edges to an NNUE; reported validation MAE improved 0.19555 to 0.19253, no Elo published. Most tellingly, Leela's transformer reinvents ray casting statistically: interpretability work (Jenner et al., NeurIPS 2024; the ChessformerLens project) finds 24 attention heads in Leela's BT4 net dedicated to looking along diagonals, and ablating them produces "diagonal blindness" - the net grabs a knight defended by a bishop and loses its queen. In-window geometric deep learning points the same way: EPiC (arXiv:2612.16752, December 2026) makes interaction order explicit in equivariant molecular networks with competitive MD17/rMD17 results, and an equivariant ConvNeXt-C4 (NeurIPS 2026 workshop) beat its base model with 6.4x fewer parameters, its advantage growing as training data shrank.

**2. The steelman**

Concrete architecture: per-piece tokens (at most 32) in an H200 teacher trunk. In each layer, every sliding piece sends messages only along its ray directions; a message stops at the first blocker, and a separate learned x-ray channel carries a discounted message to the first piece behind the blocker. Pins (a blocker between slider and king whose own defensive duties matter), skewers, batteries (two friendly sliders aligned on one ray, a second-order along-ray composition) and discovered-attack potential are then computed by the operator instead of inferred from co-occurrence statistics; two layers capture battery and pin-with-defender interactions. Deployment homes, in order of realism: (a) teacher trunk whose evaluations distill into a conventional NNUE; (b) a new NNUE feature class - binary ray-pair and ray-triple (attacker-blocker-target) features in the Full Threats style; (c) native evaluator - rejected below.

**3. Hard constraints, honestly**

Incrementality is the whole game. A piece-plane move changes a handful of features; a ray relation can change board-wide when a slider's line opens or closes, which is why Stockfish accumulates threat features under a separate update scheme from its piece-square features. Attack sets are incrementally maintainable (Yukari did it), but the per-move delta set is far larger, and a full ray message-passing pass is not a sparse delta at all - it is a per-node recompute, dead on arrival at batch-1 CPU latency and multi-Mnps targets. So the mechanism must pay offline (teacher) or be frozen into maintainable binary features. The strongest objection - alpha-beta already explores the consequences of moving pinned pieces, so the evaluator needs only the static residue - is half right, and it identifies the target precisely: the residue is what search does not deliver. SEE prices one square's capture sequence; it does not price a pinned piece's lost defensive duties elsewhere, a battery's latent pressure, or x-ray pressure on the king, and quiescence stops at captures, so those quiet geometric facts must be carried statically. Today the net infers them statistically - Leela spends 24 attention heads re-deriving diagonals to do so. Capacity spent re-deriving geometry is capacity not spent evaluating.

**4. Cheapest decisive experiment**

Offline teacher quality at equal compute; no games until it passes. Train two evaluators on identical labelled data from the existing rescored corpus: (A) the current best trainer architecture; (B) A plus the ray-message-passing trunk. Compare held-out MSE against deep-search labels, overall and on a pin/battery-rich tactical slice. Rough cost: 2-5 H200-days. Only if B wins at equal compute, distill into an NNUE with an extended ray-feature class and settle it by fixed-node SPRT (~50k games).

**5. Verdict**

TRANSFER-CANDIDATE - geometry-as-computation has measured wins in adjacent ML and measured Elo inside chess itself (threat inputs), strong nets demonstrably spend capacity re-deriving rays, and a cheap offline experiment decides the question before any deployment problem must be solved.

### Lane: ml2-learned-optimizers

# Learned optimizers, losses and curricula — wave-2 report

## 1. What happened in the home domain (Jul–Dec 2026)

**ELO: learned optimizers became cheap to meta-train.** Huang, Thérien, Harrison & Belilovsky (arXiv:2607.06772, July 2026, https://arxiv.org/pdf/2607.06772v5). ELO fixes learned-optimizer meta-training's two known failure modes — compute wasted on already-mastered early unroll steps, and long-horizon instability — via a resume buffer restarting inner problems from stored late-training states, plus expert supervision annealing from imitating a hand optimizer to pure task loss. Every ELO baseline meta-trained in **under 7 H100 GPU-hours**; ELO-Celo2 achieved the **lowest validation loss on GPT-2 30M (0.6B tokens) and 124M (2.5B tokens) FineWeb pretraining, beating well-tuned AdamW and Muon**; at GPT-3 XL 1.3B (~10B tokens) Muon still won, but ELO-Celo2 much improved on its base. The landmark beneath it, Celo2 (Moudgil, Knyazev & Belilovsky, arXiv:2602.19142, Feb 2026), is a learned update rule of **fewer than 200 parameters, meta-trained in 4.5 GPU-hours**, generalising to 1.3B-parameter pretraining — six orders of magnitude beyond its meta-training tasks — where VeLO (reportedly ~4,000 TPU-months) failed past 600M. Shared mechanism: learn only the *normalised update direction*; decouple step size.

**MuPACE: meta-learned schedules, not optimizers.** Kobiolka, Frey & Grabocka (arXiv:2610.28072, Oct 2026, https://arxiv.org/html/2610.28072v1). A ~20k-parameter LSTM policy paces an untouched Muon optimizer's step size from the observed trajectory. On 64 LoRA problems it **beat strong fixed-schedule defaults on 64–78% of problems, matched per-task hand-tuned peak learning rates, and recovered 78–83% of a full sweep's gain in one run**; meta-trained on ≤16-layer models, it transferred zero-shot to Qwen3-32B.

**Curricula: generation beats ordering.** Jha et al. (arXiv:2612.04319, Dec 2026, https://arxivsignals.io/papers/2612.04319). Ordering a fixed corpus was fragile — one method gained 6 points on one corpus, lost the same on another; only uniform sampling was robust. But with the progression *written into generated data* (grade 1–7 rewrites of the same problems), grade-order training **beat uniform sampling of identical examples by 3–6 pp pass@8 on GSM8K/MATH-500** (0.6B/1.7B models, 1B/10B tokens).

**The caution and the context.** Galashov et al. (NeurIPS 2026, https://neurips.cc/virtual/2026/loc/paris/poster/153313) showed that on CIFAR-10/100 and ImageNet, dynamic-curriculum gains are largely explained by changes in the *effective learning-rate schedule* from subsampling, not by example choice. The window's large-scale optimizer progress was hand-designed: Dion3 (arXiv:2608.11612, Aug 2026) cut Muon's step time up to 6× at equal loss (14B). On **learned loss functions** I found no major in-window result — 2026's action was optimizers, schedules and curricula.

## 2. The transfer case, steelmanned

The NNUE trainer is close to the ideal meta-learning target, for a reason LLM pretraining cannot offer: **the task distribution is narrow and the task repeats.** Machete retrains nets constantly, on one architecture family and one data type, so amortisation pays out dozens of times. Three transfers, in increasing ambition:

(a) **A MuPACE-style pacing policy** controlling learning rate *and* the λ-blend (score-vs-outcome weight) from trajectory statistics. λ schedules are hand folklore; a policy meta-trained across hundreds of short Machete runs learns pacing from observed dynamics, not wall-clock fraction.

(b) **A meta-learned loss shape.** Parameterise the per-position loss as a small learned function of prediction, target score, outcome and game phase. The λ-blend is a one-parameter family inside this space; the learned version can penalise sign errors over magnitude errors, or down-weight positions with unreliable shallow labels.

(c) **A curriculum written into self-play generation.** Self-play is generative by construction, so Jha et al.'s positive result (not their negative one) applies: stages can be written into the generator — opening diversity, endgame frequency, opponent mix, label depth (shallow early, deep late) — instead of reordering a fixed corpus.

Why this could *beat* the incumbent: λ, schedule and data mix are tuned against validation loss, but validation loss is not Elo — wave 1 repeatedly found proxies dissociating from strength. Meta-optimisation is the only framework here whose *outer* objective can be playing strength itself, while the inner stays differentiable.

## 3. What would have to be true

Preconditions: a scriptable NNUE trainer able to run hundreds of short seeded runs on H200s; a cheap, honest strength proxy for meta-validation (fixed-node matches vs a frozen pool); enough run diversity (shards, widths, λ settings) that the policy learns pacing, not idiosyncrasies. Strongest objection — the pitfalls result turned on ourselves: any gain from a learned data schedule may be an effective-LR artefact, so curriculum arms must be compared at matched effective LR trajectories or the experiment proves nothing. Second: ELO-Celo2 still lost to Muon at 1.3B, so target schedule and loss, where the incumbent is folklore — not the update rule, where Adam is strong. Third: strength-proxy meta-training invites overfitting that vanishes at real time controls; final validation must be SPRT at playing conditions.

## 4. Cheapest decisive experiment

Stage 1 (~4–8 H200-days): ~200 short NNUE trainings (small net, ~30–60 min each) spanning shards and hyperparameters; meta-train a pacing policy over LR and λ(t) plus a small loss-shape family (outer objective: validation loss on deep-labelled held-out positions). Stage 2 (~2 full trainings + farm time): one full-size net per recipe, identical data; SPRT head-to-head (~10,000–20,000 games). Total ≈ 6–10 GPU-days plus one SPRT — decisive at ±10 Elo. A null result kills the lane; a gain extends the machinery to curriculum (c).

## 5. Verdict

**TRANSFER-CANDIDATE** — meta-learned pacing of the trainer's schedule and λ-blend (secondarily its loss shape) targets the pipeline's most hand-waved part; such policies are now cheap to meta-train and transfer across scale, and a ~6–10 GPU-day SPRT experiment settles it.

### Lane: ml2-llm-inference-transfer

# LLM inference and training systems, Jul-Dec 2026: what transfers to NNUE?

## 1. What actually happened in the home domain

**4-bit training went end-to-end.** The landmark is NVIDIA's "Pretraining Large Language Models with NVFP4" (arXiv:2509.25149, Sep 2025, the pre-window foundation): a 12B hybrid Mamba-Transformer trained on 10 trillion tokens - the longest publicly documented 4-bit run - reaching MMLU-Pro 62.58% vs 62.62% for the FP8 baseline, using 16-element blocks with E4M3 scales, random Hadamard transforms (RHT) on weight gradients, stochastic rounding, and ~16% of linear layers kept in BF16. In-window, Thinking Machines Lab (13 Nov 2026) published a recipe carrying NVFP4 through the full cycle - pretraining to RL - for an MoE model: NVFP4 forward, MXFP8 backward with stochastic rounding, Hadamard-compressed MoE communication; reported +8% pretraining and +20% RL speed vs MXFP8 at ~2% efficiency loss (company-reported, no independent reproduction). ResRound (Zhang et al., arXiv:2612.11732, 9 Dec 2026) then attacked the residual FP4-vs-BF16 loss gap directly: sparse activation residuals (SAR) restore large activation outliers as a sparse BF16 correction, plus activation-aware weight rounding (AWR); it recovers 30.7% (GPT-2 345M) and 40.0% (Llama 1.24B) of the final loss gap to BF16 at 96.6%/96.3% of the reference NVFP4 throughput, and 1.33x/1.30x BF16 throughput on Llama 2 7B / Llama 3.1 8B.

**Inference FP4 learned to correct itself.** SharQ (Meng et al., 18 Nov 2026) decomposes each activation into an N:M-sparse FP4 "backbone" carrying the outliers plus a dense FP4 residual, recovering 43-63% of the NVFP4-to-FP16 accuracy gap with no calibration or retraining, and 2.2-2.4x lower latency than FP16 on an RTX 5090.

**MoE routing got a memory.** Memory-Aware Routing (Hou et al., ACL Findings, Jul 2026) gives each expert a memory buffer of its routing history: +35% expert specialization, downstream accuracy up 2-25%, and baseline performance matched with half the experts. Attention work (e.g. SFFS, arXiv:2612.36450, 22 Dec 2026: skip 92.6% of softmax exponentials, -0.72pp accuracy) is real but has no NNUE analogue and is not considered further.

## 2. The transfer case, steelmanned

Split the window's advances into a throughput claim and an error-correction claim. The error-correction mechanisms are precision-agnostic and map onto NNUE training's known weak points:

- **Stochastic rounding + outlier spreading (RHT)** attack exactly the failure mode of quantization-aware NNUE training: small weight updates rounding deterministically to zero, and a few outlier features dominating block scales. NNUE trainers already quantize to int8/int16 for deployment; training the deployed artifact in-shape with stochastic rounding is a direct transplant of the NVFP4 recipe's stabilizers at the precision NNUE actually ships.
- **Sparse-residual correction (ResRound's SAR, SharQ's decomposition)** maps to the accumulator: keep the fast int8 path for the bulk of features and carry a sparse high-precision correction for the small set of outlier activations. In inference terms that is a principled version of "the king-safety features get more bits."
- **Memory-aware routing** maps to the wave-1 MoE finding (material-keyed experts on the feature transformer): a router with memory of which positions each expert served could stabilize expert assignment across training, where wave 1 noted learned per-position gating was unevidenced.

## 3. What would have to be true - and the strongest objection

The throughput claim **dies on our hardware**. NVFP4's speedups are Blackwell Tensor Core features; H200s are Hopper, with no native FP4 path - measured vLLM NVFP4 KV-cache decode on H200 runs 1.4-2.3x *slower* than FP8. Machete trains on H200s, so "train the net in FP4" buys nothing until the hardware changes. The deeper objection is scale: LLM FP4 research exists because training is GEMM-bound at 10^13 tokens. NNUE training is not the bottleneck in a chess pipeline - self-play data generation and teacher rescoring are. Halving trainer GEMM time moves total pipeline time by a few percent. What survives is only the numerics: whether stochastic rounding and sparse-residual correction improve the *quality* of the shipped int8 net at equal training cost. That is plausible - these techniques demonstrably recover 30-63% of low-precision quality gaps in LLMs - but NNUE's gap at int8 is already small, so the recoverable margin may be within SPRT noise.

## 4. Cheapest decisive experiment

Trainer-side only, no engine changes: take the current NNUE training run and add (a) stochastic rounding in the QAT weight update and (b) an SAR-style sparse FP32 residual on the first-layer accumulator during training, exported to the existing int8 artifact. Cost: roughly 1-2 H200-days to implement and train a matched pair (baseline vs modified) on identical data. Decide offline first on held-out position eval error; only if the modified net's error drops materially, spend ~4,000-8,000 SPRT games (~1 farm-day) to confirm. Total worst case ~3 GPU-days plus one match run.

## 5. Verdict

**SPECULATIVE** - the headline advance (FP4 training throughput) is Blackwell-gated and NNUE training is not GEMM-bound anyway, but its error-correction mechanisms (stochastic rounding, sparse outlier residuals) transplant cheaply into NNUE QAT and merit exactly one matched-pair trainer experiment before being believed or buried.

### Lane: ml2-neuro-symbolic

# Neuro-symbolic learning and concept discovery — wave 2 report

## 1. What happened in the home domain, Jul–Dec 2026

**NestyNet-SR** (Ibata et al., 21 Aug 2026, arXiv:2608.21051, https://arxiv.org/abs/2608.21051v2). A neural surrogate with analytic derivatives detects separability and decomposes a multivariate problem into "neural atoms," which symbolic search distills into closed form, freely composing *candidate internal coordinates* and scoring each by how well calibrated functions of it fit. On the SRBench AI-Feynman benchmark it achieved exact symbolic recovery of all 120 noiseless equations — the first such result. Given only the separate mass-model components of SPARC galaxies, it *discovered the baryonic acceleration coordinate* and reproduced the radial acceleration relation, with held-out-galaxy generalization. The paper explicitly lists "automated feature discovery" as a capability: the win came from finding the right internal coordinate, not a bigger fit.

**MorphingNet** (Gao, Yi & Sun, 14 Oct 2026, arXiv:2610.19942, https://arxiv.science/abs/2610.19942). Symbolic regression reframed as one continuous optimization: each unit's functional form is itself a trainable parameter, so no fixed operator library is needed. It reports state-of-the-art accuracy on SRBench and, on large data, up to two orders of magnitude faster than the strongest search method.

**TabDAG** (Volkova et al., 2026; arXiv summary updated 18 Nov 2026, https://lacuna.tiptreesystems.com/work/tabdag-structured-evolutionary-search-for-tabular-feature). Automated feature engineering as program search: features are typed transformation DAGs, an LLM proposes schema-constrained graph edits, and MAP-Elites maintains diversity. It improved predictive performance over raw inputs in 26 of 30 dataset–estimator combinations across 10 tabular datasets. **Neural NP4G** (Hara & Watanabe, Nov 2026, arXiv:2611.39825) adds the library-learning angle: learned program circuits are formally verified, then frozen into a reusable library (74/100 primary acquisitions succeeded).

Two pre-window landmarks frame the mechanism. McGrath et al. (PNAS, 2022) showed human chess concepts are linearly decodable from AlphaZero's activations — strong nets *do* compute concept-like quantities. M-CBM (De Santis et al., ICLR 2026, arXiv:2603.07343) showed concepts *extracted from the model itself* via sparse autoencoders beat human/LLM-specified ones decisively: on CUB, concept ROC-AUC 90.04% vs 62.03% for the prior method, and 73.70% accuracy using only 5 concepts vs 58.08%.

An in-window chess anchor: Stockfish 19 (5 Sep 2026, https://stockfishchess.org/blog/2026/stockfish-19/) shipped SFNNv16, which *removed redundant threat features and added pawn-pair features*, in a release gaining up to +44 Elo over Stockfish 18 (whose Jan 2026 threat inputs were worth up to +46). The strongest engine still gains strength from hand-performed feature-set surgery.

## 2. The transfer case, steelmanned

The mechanism is a two-stage pipeline that automates exactly what Stockfish's developers did by hand in 2026. **Stage A — mine.** (i) Train an overcomplete sparse dictionary (SAE) on the accumulator and hidden activations of a large trained net over billions of positions, extracting directions that fire sparsely and consistently (the M-CBM recipe: mine the model's own concepts, because they are the learnable ones). (ii) In parallel, run TabDAG-style program search over a DSL of board predicates — attack/defence relations, pins, x-rays, pawn-structure relations, king-zone patterns — scoring each candidate by how much it reduces evaluation residual *conditional on the existing feature set* (NestyNet's coordinate-scoring idea, with separability tests via gradients of the trained net). **Stage B — compile.** Any discovered concept that is expressible as a cheap, incrementally updatable feature over board state becomes a new NNUE input feature class; retrain; gate by SPRT.

This augments the feature transformer; it does not touch the architecture. It could *beat* the incumbent process because that process yields one human insight every year or two, while the predicate space is combinatorial and barely explored: threats are attacker×victim pairs; pawn pairs arrived only in September 2026; attacker×victim×defender triples and mined king-zone patterns have never been systematically searched. Threats paid because they inject nonlinear relational information a linear first layer cannot synthesize from piece-square inputs. A discovery pipeline searches precisely for more such computationally-nonlinear, cheaply-updatable predicates — the one category with a proven Elo track record.

## 3. What would have to be true — and the strongest objection

Preconditions: (a) residual evaluation error must concentrate in structure that is representable by cheap predicates but absent from current features — not in noise or search-depth limits; (b) candidates must survive int16/int8 quantization and the incremental-update budget (Stockfish 19 *removed* features for strength: every feature class taxes nodes/second); (c) mined signal must be real chess structure, not teacher-label artefacts. The strongest objection: the accumulator plus hidden layers, trained on billions of positions, may already represent anything a cheap predicate expresses, making an explicit feature worth only a small inductive-bias effect the NPS cost can erase. The pipeline wins only if genuinely new *nonlinear* predicates exist in the unexplored space — plausible given threats and pawn pairs, not guaranteed.

## 4. Cheapest decisive experiment

Phase 1 (offline, ~2–3 H200 GPU-days): fix a trained net and ~200M teacher-labelled positions; compute a DSL predicate library (thousands of candidates) over the corpus and rank predicates by conditional residual-variance reduction. Kill criterion pre-registered: no predicate class beats the noise floor. Phase 2 (only if Phase 1 passes, ~1 GPU-day + farm time): add the top 1–2 classes, retrain a small net, SPRT at short time control (~10k games), LTC confirmation (~40k games) only if positive. Worst case ≈ 4 GPU-days and ~50k farm games, most of it spent only on a positive Phase 1.

## 5. Verdict

**TRANSFER-CANDIDATE** — the mechanism automates the exact process behind the last two Stockfish feature-class gains, and a cheap, pre-registered, two-phase experiment can kill or confirm it.

### Lane: ml2-other-games

# Wave 2 — Other games: the transformer trunk crossed over in Go

## 1. What actually happened in the home domains (Jul–Dec 2026)

**KataGo replaced its convolutional trunk with a transformer — and its whole distributed run followed.** KataGo v1.17.0, "Transformers – Strong New Nets," was released 29 July 2026 (github.com/lightvector/KataGo/releases/tag/v1.17.1). After nearly a decade of ResNet convnets, three transformer nets shipped: small b10c384, medium b10c512 (29M parameters, 240 heads), and large b11c768 (71M parameters, 396 heads). Architecture: one 3x3 convolution maps the 22 input planes into the trunk, then nested-bottleneck blocks repeatedly apply attention + MLP, with learnable two-dimensional RoPE frequencies injecting position per head. Against the 73M-parameter b28c512 convnet anchored at zero, the medium transformer is about +50 Elo at equal evaluations and +120 at equal time; the large is about +460 per evaluation and +300 per time (read19.com/en/guides/go-ai-sota-history, updated 31 Aug 2026). Against the 234M b40c768 convnet, the large transformer measured roughly +60 Elo at equal evaluations and +230 at equal time (en.namu.wiki KataGo history). On 25 August the distributed self-play run switched to the transformer nets; on 25 September a retrained large transformer became the site's strongest rated model at 14,602.6 internal Elo, passing the best convnet's 14,522.1 — after a fix reviving "dead" channels and a switch to an optimizer named "aurora" (gokifuai.com/en/blog/katago-dev-watch/).

**Independent corroboration from mahjong.** The open LLM_Mahjong project (github.com/hongdp/LLM_Mahjong, status 28 Dec 2026) reports its pure self-play lineage only passed its human-data cloning flagship after switching model class to a ConvFormer (convolution + attention hybrid): 0.5113 +/- 0.0032 of duplicate deals after 192M games, 0.5254 +/- 0.0033 at 288M games, at a fixed 2.0M parameters. Their summary: "Model class moved the plateau; size and scale did not."

**Two smaller items.** AlphaBelief (Li & Huang, arXiv:2612.50198, 31 Dec 2026): one self-play model with a learned belief representation and real-time search beat two top-100 poker professionals across three rule variants with redrawn stacks (pros lost an estimated 97 +/- 38 milli-big-blinds per hand over 12,000 hands). Solly (arXiv:2612.09196, 5 Dec 2026) extended Regularized Nash Dynamics to elite multiplayer Liar's Poker, zero test-time compute.

## 2. The transfer case, steelmanned

The mechanism: **global self-attention with rotary position encoding replaces the local-relay inductive bias of stacked convolutions — and, by extension, of king-bucket feature factorisation — for learning board evaluation.** A convnet propagates information one neighbourhood at a time, so long-range interactions (a Go ladder; in chess, a rook battery aligned with a distant king, a pawn majority spanning both wings) need many layers to interact and are learned inefficiently. Attention lets any two squares interact in one layer, RoPE supplying the geometry. KataGo's numbers say this is not a wash: at *equal evaluations* the large transformer is hundreds of Elo above an equal-size convnet, and it wins at *equal time* too, in the strongest open self-play run in any board game.

Wave 1 missed this because its transformer lane asked whether a transformer can replace NNUE *inside CPU alpha-beta at leaf latency* — the deployment where attention is weakest. KataGo suggests the right question is different: put the transformer where Machete has no latency constraint, the **H200 teacher** that generates and rescores training data. Every NNUE generation is capped by teacher quality; a materially stronger teacher, distilled into the deployed NNUE as the pipeline already does, raises the ceiling of the whole system without touching the engine's inference path. Mahjong strengthens the prior: in a second domain, at tiny scale, the model-class switch — not scale — broke the plateau.

## 3. What would have to be true — and the strongest objection

Preconditions: (a) chess evaluation retains long-range structure unexploited by HalfKP-style features for attention to find; (b) the teacher's advantage survives distillation into an incremental student rather than living in computations the student cannot represent; (c) transformer inference at data-generation scale is cost-competitive per position on H200.

The strongest objection: Go may be the *best case* for attention and chess close to the worst. Life-and-death and ladders are genuinely global in Go; chess strength at the margin is dominated by local tactics alpha-beta resolves by search, and the eval mostly prices local patterns — why king-relative factorised features work so well. KataGo's equal-time win also came on GPU with batched MCTS evaluation, a regime wave 1 showed does not transfer into alpha-beta. If attention's Go gains are global strategic judgement that chess search supplies anyway, the experiment will show a value-loss win that evaporates in games.

## 4. Cheapest decisive experiment

Stage 1 (offline, no games): train a KataGo-style transformer (conv stem, nested-bottleneck attention blocks, 2D RoPE, ~30–70M parameters) on Machete's existing rescored corpus on the H200s, same data and compute budget as the incumbent teacher; compare held-out value error and policy top-1. Cost: roughly 2–4 H200-days. Stage 2 (only if Stage 1 wins): distil the transformer teacher into the standard NNUE and run a fixed-node SPRT of new student vs incumbent student, ~2,000–4,000 farm games. Fixed nodes isolate eval quality from speed, and the student is the deployed artifact — a pass is directly promotable, a fail kills the idea for one ordinary SPRT.

## 5. Verdict

**TRANSFER-CANDIDATE** — global attention beat the mature convnet at equal evaluations and equal time in the strongest open board-game run and independently broke a plateau in mahjong; the teacher-distillation route gives Machete the upside with zero change to its inference path, and the decisive experiment costs a few GPU-days plus one ordinary SPRT.

### Lane: ml2-piece-agents

# Per-piece evaluation modules: pieces that self-advocate

## 1. Prior art that matters

The incumbent is already a crude version of this idea: an NNUE accumulator is a *sum* of per-feature vectors indexed by (own king square, piece, square) - additive per-piece contributions through a small shared non-linear head - VDN-style additive decomposition (Sunehag et al. 2017) with a tiny mixer.

The strongest chess evidence is Triumviratus (#1 on CCRL 40/15, 3650 +/- 28, Oct 2026). Its 8.0 network Consilium (Oct 2026) splits the HalfKA input layer into four material-band experts. The 8.1 network Consilium Plebis (7 Nov 2026, https://github.com/Tors3/Triumviratus/) goes further: per-side experts chosen by the non-pawn material that side is *facing*, plus a small dedicated **pawn-king subnetwork** added to every layer stack - a specialised king-safety module in all but name. Plebis scored +10.3 +/- 4.3 Elo over Consilium at fixed nodes. Routing is a fixed rule, not learned advocacy - but modular, role-specialised subnetworks demonstrably pay at the very top.

Entity-centric architectures are proven at scale: AlphaStar's entity encoder (2019) runs a transformer over per-unit entities, exposing per-entity embeddings as pointer keys. In-window, KataGo v1.17.0 (29 Jul 2026) replaced its convnet trunk with global attention: its 71M transformer scored about +460 Elo at equal evaluations (+300 at equal time) against the 73M convnet anchor, and the distributed run switched to it in August 2026. Chess token transformers are far off this pace.

The MARL literature supplies the formal warning label. QMIX (Rashid et al. 2018) mixes per-agent utilities monotonically; Weighted QMIX (arXiv:2006.10800, 2020) proves that class cannot represent joint values where one agent's action ordering depends on the others'. A later audit found QMIX's credit assignment nearly indiscriminate across agents. In-window: Wang et al. (NeurIPS 2026, arXiv:2611.03301) derive per-agent values from the Shapley axioms; DiMAC (24 Dec 2026, arXiv:2612.40912) decomposes value into agent-wise *and pairwise* terms - pairwise terms are where pins live.

## 2. The steelman

One module per piece (weights shared by piece type; the king gets its own), each seeing only its geometric situation, composed with the ray-casting lane: attackers and defenders of its square, its mobility, the sliders whose rays pass through it, whether it is pinned and to what, what stands behind it on its king's rays. It outputs a signed scalar value claim plus a learned advocacy vector - a report in a learned language: "en prise but poisoned", "sole defender of e7". One attention layer over the <=32 piece tokens (attention biased along rays) plus a global token mixes the reports; a small head emits the evaluation. Training is end-to-end on the usual targets (teacher score / WDL blend); gradients, not referees, do the credit assignment.

Two readings, judged separately. **Self-advocacy as representation**: modules report; only the global outcome trains them. **Self-advocacy as objective**: each piece also optimises a local reward - survive, protect the king.

## 3. The hard objections

*Non-decomposability* is fatal to additive or monotone mixing, and it is precisely the sacrifice: a queen's correct contribution on the move she is given away is negative locally and positive globally, and a pin's value is a three-body fact (slider, pinned piece, king) no per-piece scalar holds. Weighted QMIX's counterexample is this, formalised. It is **not** fatal to the design above: signed claims plus attention mixing with pairwise terms can represent "worth -900 here because of what stands behind it" - the objection kills the QMIX-shaped version, not the attention-shaped one.

*Local objectives* are fatal to the objective reading, structurally. A survival reward pays a piece for avoiding a winning exchange; a king-protection reward double-counts safety already inside the game outcome and fights correct play - king marches, decoy sacrifices, defenders abandoning the king to mate first. Any fix (local rewards as zero-sum shares of the global reward) collapses back into representation with extra steps. "Train them to protect the king" survives only as: give the king's module the capacity to *report* danger, and let the global loss decide what protection is worth.

*Credit assignment* is weaker here than in MARL. The constraint forcing monotonicity in QMIX - decentralised execution, each agent argmaxing alone (IGM) - does not exist for an evaluator: no piece ever acts alone, and training through one scalar is ordinary backpropagation. The residual risk is module collapse (all pieces emitting similar reports); type-specialised ray inputs are the mitigation, not separate rewards.

*Incremental cost* is the binding engineering objection. Attention over pieces is not difference-updatable, and one move changes many pieces' ray neighbourhoods, so a naive per-piece net cannot run at alpha-beta node rates on CPU. Fatal for direct deployment, not for the idea: as an H200 teacher it need not be incremental, and a bounded variant - module outputs summed into an accumulator, recomputed only for pieces on rays through the moved or captured squares - keeps fan-out bounded by geometry.

## 4. Cheapest decisive experiment

Offline, teacher-vs-teacher, no games. Same labelled corpus, equal H200 compute (~2-3 GPU-days): (a) our current monolithic NNUE-style baseline; (b) the per-piece module net above. Compare held-out eval error overall and on a sacrifice/pin-rich tactical subset; if (b) does not win there, stop. If it wins, distil into the deployed NNUE shape and spend ~4,000-6,000 SPRT games.

## 5. Verdict

TRANSFER-CANDIDATE - as representation: per-piece ray-aware modules with a learned non-monotonic combiner are a plausible, cheaply testable teacher architecture, and modular subnetworks already pay Elo at the top (Triumviratus); as objective - local survival or king-protection rewards - it is a dead end, because local rewards redefine the game against the sacrifice, chess's most valuable move type.


### Lane: ml2-representation-theory

Representation-learning theory and geometry — wave-2 lane report

1. What actually happened in the window

The anchor result is chess itself. Litman & Sejnowski, "All Strong Chess AIs Are Alike: Evidence for the Platonic Representation Hypothesis" (arXiv:2612.09309, 6 Dec 2026, https://arxiv.org/abs/2612.09309), compared chess models differing in architecture (square-token transformers, a CNN, a text-reading transformer), objective (imitation, self-play, distillation) and size. Findings: (i) middle layers share nearest neighbours for every model pair; (ii) middle-layer similarity between a Leela CNN and a transformer checkpoint (T82) reached rho = 0.53 when both were trained, versus 0.40/0.42 when one was early in training; (iii) a single learned linear map stitches one model's early layers into another's late layers — CNN into transformer included — and the median stitched hybrid loses only 0.05 points per move more than its weaker parent, while self-stitching costs 0.10–0.30 points: cross-model stitching is within the self-stitch noise floor; (iv) blunder decodability from activations tracks playing strength, not training regime, contrary to the authors' prior hypothesis.

In the home domain, Balestriero & LeCun, "Proving and Improving the Platonic Representation Hypothesis with JEPAs" (arXiv:2610.39302, 29 Oct 2026), turned the hypothesis into a theorem: JEPAs trained on different modalities learn the same representation up to one rotation whenever their positive pairs are two observations of one world state ("good views"), with misalignment otherwise bounded by pair mismatch over a spectral gap. Empirically, good views needed 42x fewer samples than next-token prediction to reach the same alignment, and a 109M-parameter text JEPA aligned with DINOv2/CLIP better than every language model evaluated up to 72B. Cheng, Liu, Yau & Re, "Plato's Key" (Hazy Research, Stanford, 25 Nov 2026, https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key), made convergence functional: a closed-form orthogonal Procrustes rotation plus one global scale, fit on fewer than 5,000 shared facts, lets one LLM use another's hidden states across 12 LLMs from eight families (1.5B–27B) at median transfer accuracy 40.3% versus 56.5% for a self-swap; chained rotations retain a median 97.9% of direct accuracy.

On dynamics, Kataria (arXiv:2609.10657, 9 Sep 2026) fitted a grokking onset law across 384 configurations, T_grok proportional to H^-0.27 D^-2.04 eta^-0.50 lambda^-0.64 (R^2 = 0.732): doubling data accelerates generalisation ~4x, doubling width only ~1.2x. Mehendale & Chopra (arXiv:2610.35112, 26 Oct 2026) showed rank compression follows grokking onset by ~900 steps and imposing low rank delays or prevents it (an embedding rank cap stopped 15 of 20 runs) — geometric signatures can be effects, not causes.

2. The transfer case, steelmanned

Mechanism: at sufficient strength, what a chess network knows lives in a mid-level representation of the position that is approximately unique — shared across architectures and objectives, and related across models by near-linear maps. An NNUE's accumulator (feature-transformer output) is such a middle layer. Three interventions follow. (a) Stitching as an architecture-change tool: when Machete changes NNUE width or feature set, transplant the old net's accumulator into the new head through one learned linear map instead of retraining from scratch; since the stitch penalty is below the self-stitch floor even across architecture families, most of a retrain may be spent re-deriving geometry the old net already has. (b) An alignment auxiliary loss: train the accumulator with a secondary feature-matching objective toward a stronger reference net's penultimate representation. Balestriero & LeCun supply the reason this could beat value-only training rather than match it: training-signal structure changes sample efficiency by orders of magnitude (42x in their setting), so value-only SGD plausibly wastes most of its budget re-deriving universal geometry; anchoring frees capacity for the residual, strength-specific component. (c) Good-views pairing: construct training pairs as multiple renderings of one world state — a position with its principal-variation successors, transpositions, colour-swapped mirrors — the chess analogue of good views.

3. What would have to be true

Preconditions: the NNUE accumulator must participate in the convergence (published evidence is from float transformers/CNNs with far more parameters; an int8-quantised sparse linear accumulator plus small head may be too constrained to express that geometry), and alignment must be partly causal for strength, not purely a shadow of it. Strongest objection: the calibration critique. Groger, Wen & Brbic (arXiv:2602.14486, Feb 2026, just outside the window; ICML 2026) showed that after permutation null-calibration, the global spectral convergence behind the Platonic hypothesis largely disappears — only local neighbourhood structure robustly aligns — and Plato's Key itself found geometric similarity (mKNN) did not predict functional transfer. The honest risk, reinforced by the grokking result that geometric transitions can trail capability, is regularising toward a correlate.

4. Cheapest decisive experiment

Stage 1 (diagnostic, under 1 GPU-day): take two independently trained Machete nets (different seeds or objectives), extract accumulator activations over ~1M positions, compute mutual-nearest-neighbour alignment, fit a linear stitch from net A's accumulator into net B's head, and compare the hybrid's eval error and fixed-node playing strength against a self-stitch control. If the cross-stitch penalty is at or below the self-stitch floor, the premise holds for NNUE. Stage 2 (2–3 GPU-days plus farm time): train two small NNUEs at equal compute, one with the alignment auxiliary loss toward a frozen strong reference, one baseline, and run an SPRT of 10,000–20,000 games. Stage 1 alone falsifies the premise cheaply; Stage 2 tests causality.

5. Verdict

TRANSFER-CANDIDATE — convergent representation is proven functionally in chess itself (cross-architecture stitching at sub-noise cost), and whether it holds for an NNUE accumulator — and can be exploited by stitching or an alignment loss — is decidable for under a GPU-week.

### Lane: ml2-retrieval-memory

# Retrieval-augmented and memory-based prediction — transfer report for Machete

## 1. What actually happened in the home domain, Jul–Dec 2026

**Memory Decoder at Scale** (Wei et al., arXiv:2607.27919, 31 Jul 2026; https://paperlayer.ai/abs/2607.27919v1). A standalone parametric memory is pretrained to reproduce the next-token distribution a kNN retriever over a 300B-token corpus would produce, then interpolated with a frozen backbone — no index at inference. A 6.9B memory beside Pythia-410M lifted the 17-benchmark average from 29.86 to 37.34, beating Pythia-12B (37.24) with 39% fewer total parameters; swappable 1.7B domain memories added >9 points on bio/law/finance benchmarks to every Qwen3 backbone from 0.6B to 14B.

**ResMem — From Lookups to Lessons** (Han et al., arXiv:2611.00450, 30 Oct 2026; https://arxiv.org/abs/2611.00450?context=cs.AI). Instead of training memory to mimic a retriever, an offline teacher reads privileged retrieved evidence and generates targets; the memory learns only an additive logit residual. Storage for teacher construction fell 94.7% versus the kNN pipeline; mean token F1 across five QA datasets rose from 32.83% (frozen LLM) to 34.48%, and ResMem broke 21% fewer of the base model's already-correct answers than a kNN-trained memory.

**Retrieval as a Local Gradient Step** (Bai et al., arXiv:2612.44519, 28 Dec 2026; https://arxiv.org/abs/2612.44519). Local lookups gained 3–5× more than global gradient steps at the same forgetting. Their MoRS mixture obtained 95% of continued-pretraining's gain on unseen 2026 news with no forgetting.

**RAEM** (Chen et al., arXiv:2612.12668, 8 Dec 2026; https://arxiv.org/abs/2612.12668). Episodic memory for robotic policies, with hindsight credit for writes later retrieved in successful segments: 50.0% task success vs 38.5% for the strongest baseline on RoboMemArena (no-memory: 23.5%); raising the recall-credit weight β from 0 to 1.0 alone moved success 37.0% → 50.0%.

Landmark: kNN-LM (Khandelwal et al., 2020; https://ar5iv.labs.arxiv.org/html/1911.00172) cut WikiText-103 perplexity 18.65 → 15.79 with no training, and 100M training tokens plus a 3B-token datastore beat training on all 3B — gains concentrate on rare contexts the parametric model smooths over.

## 2. The transfer case, steelmanned

The mechanism is *non-parametric correction of a parametric predictor, distilled back into parameters*. NNUE is a smoother: it averages over positions, and its largest errors concentrate exactly where language models' do — rare, sharp, long-tail structures (fortresses, specific endgame motifs, unusual pawn skeletons) that are under-represented in self-play data. A datastore of deep-search- or tablebase-labelled positions holds instance-level information a leaf cannot recompute: a neighbour's label may encode a 30-ply search or a proven result; the leaf gets one static forward pass.

The transfer is training-time, not per-leaf runtime lookup (which NPS forbids). Offline, index ~10^8–10^9 positions by NNUE feature-transformer embedding in Faiss on the H200. For each training position, retrieve its k nearest *non-identical* neighbours and let a teacher — deep search run on the query *plus* neighbour labels as privileged evidence, ResMem-style — generate the target; train the deployed NNUE to absorb that residual. Retrieval then exists only in the pipeline, and the shipped engine's speed is unchanged. A second, cheaper slice is gradient-memory-style curation: when self-play produces a position where search overturns the net (a "surprising" episode, RAEM-style), write it and its neighbours into a credited replay buffer, so corrections apply locally instead of being diluted across the whole net — a similarity-generalising successor to correction-history tables, which are keyed almost exactly and cannot transfer a correction from a known fortress to a similar unseen one.

Why beat, not match? Extra self-play data teaches the net more of what it already sees; retrieval targets the residual distribution — where parametric generalisation fails — with deeper labels, at datastore cost rather than parameter or NPS cost.

## 3. What would have to be true

Preconditions: (i) an embedding whose distance tracks *value-relevant* similarity — plausible, since the feature transformer makes value linearly readable, but unproven; (ii) neighbour labels substantially deeper than training labels; (iii) gating by distance/agreement, because kNN interpolation worsens the majority of tokens in language modelling and wins only on a minority — an ungated chess version would corrupt good evaluations.

Strongest objection: chess is adversarial to smooth similarity. One tempo or one pawn move can flip a position's value, so nearest neighbours may be most misleading precisely in the sharp positions where help is wanted — and alpha-beta search is itself a machine for converting compute into position-specific information, with the transposition table already capturing exact repeats. The honest baseline is therefore not "NNUE alone" but "NNUE plus the extra search the same compute would buy." If neighbour information is mostly redundant with a few more nodes, the transfer dies.

## 4. Cheapest decisive experiment

Stage 0 (offline, <1 H200 GPU-day, no games): build the Faiss index over an existing labelled corpus; on held-out positions, test whether a distance-weighted kNN value (k≈16), and an NNUE+kNN residual blend, beat NNUE alone against deep-search labels — specifically on the high-NNUE-error decile. Pre-register the kill criterion: if the blend does not cut held-out error on that decile, stop. Stage 1 (only if Stage 0 passes, ~2–3 GPU-days plus farm time): train two nets identically except that one uses retrieval-privileged teacher targets on the high-error slice; SPRT at fixed nodes, ~20,000 games at 8+0.08, against the control net. That isolates the mechanism for roughly the cost of one ordinary net iteration.

## 5. Verdict

TRANSFER-CANDIDATE — retrieval's in-window gains are real and target the parametric long-tail failure mode NNUE shares, and the training-time/distilled form (not per-leaf lookup) has a sub-GPU-day decisive test with a pre-registered kill criterion.

### Lane: ml2-rl-algorithms

# RL algorithms outside games — wave 2 (ml2-rl-algorithms)

## 1. What happened in the home domain (Jul–Dec 2026)

The window's dominant event was a convergence on one diagnosis: GRPO-style outcome RL broadcasts a single trajectory-level advantage to every action, and that uniform broadcast is now the binding constraint. Four teams hit it within four days (ProVer, 28 Sep 2026; SHARPO and T2SPO, 30 Sep; DARS, 1 Oct).

- **ProVer** (Sep 2026, under review ICLR 2027): an LLM judge compares successful and failed sibling trajectories, picks one pivotal segment of at most four turns, restores the states before and after it, samples K=8 continuations from each, and adds the success-rate difference to that segment's advantage. Reported relative gains over GRPO: 9.91% and 7.12% at Qwen3.5-2B/4B. SHARPO reported +14.32 points on ALFWorld over GRPO (Qwen2.5-7B).
- **FocalRL** (Fan et al., arXiv:2612.37570, 22 Dec 2026, ICLR 2027): an LLM locator finds the consequential error in a failed trajectory, restores pre-error history, samples bounded local continuations scored against a repair rubric. BrowseComp 57.9% vs 43.5% for GRPO (Qwen3.5-9B); SWE-bench Verified 44.0% vs 39.0%, at +7.0% cost and +25% training time.
- **VICT** (EMNLP 2026): it exposes the verifier as atoms and redistributes group advantage only along verifier-backed action-to-atom proof edges. As reported: Qwen2.5-1.5B gained +18.2 points on ALFWorld and +24.9 on WebShop; the 7B model reached 93.7 / 83.6 (+16.1 / +17.5).
- **Off-Policy Hindsight Distillation** (Harne, Pandya, Nambi, Microsoft Research, 4 Dec 2026): a student replays a look-ahead teacher's GRPO batches with importance weighting, getting dense per-token signal in one run. MOPHD beat GRPO by +3.2 points at 1.15x training time (vs 1.99x for multi-teacher distillation); verifier-shaped OPHD added +8.5 points on tau2-bench at 1.19x cost.
- **HE-FastSAC** (Bi, Sferrazza, D'Andrea, arXiv:2612.48879, 30 Dec 2026, ICLR 2027): massively parallel off-policy RL where a population trains under heterogeneous objectives in one run, sharing a replay corpus; it beat strong off-policy baselines across 56 continuous-control tasks with one fixed hyperparameter set (no headline number published).

Context: a matched-budget Lean-prover study (5 Dec 2026) found expert iteration — fine-tuning on your own verified successes, chess's self-play distillation analogue — roughly tied GRPO with step-level rewards at full budget. And "When the Loop Closes" (Kumar, 7 Dec 2026) found RLVR formulations failed to beat their SFT init beyond seed noise when rollouts never visited the failure modes: information, not the objective, was the bottleneck.

## 2. The transfer case, steelmanned

The failure these papers fix exists verbatim in NNUE training. A position's target blends search score with game outcome, and the outcome component is broadcast uniformly: every position in a won game is pulled toward "win," brilliancy or unpunished blunder alike. The outcome is the only signal that knows opponent fallibility and which errors actually cost points — and the pipeline dilutes it via a single global lambda precisely because, per position, it is almost pure noise.

The 2026 mechanism — **counterfactual branch credit** — replaces the broadcast with a measurement. For pivotal positions (large eval swing, or shallow/deep search disagreement), restore the position, play K short continuations after the move actually played and K after the search's preferred alternative, and let the outcome-rate difference set that position's outcome weight. Chess is a better home for this than agentic RL: states restore exactly, continuations are cheap, and the "judge" is not an LLM guessing what mattered but the engine and tablebases measuring it. VICT's lesson transfers too: where a verifier decomposition exists (tablebase status changes, mate-distance changes), credit should flow along those edges, not uniformly. This augments the pipeline: search-score targets stay; lambda becomes measured per position instead of a tuned constant. OPHD-style importance weighting would likewise let older generations and teacher games be reused with correction rather than heuristic mixing.

## 3. What would have to be true

Preconditions: pivotal positions must be identifiable cheaply (eval-swing detection is a proxy that may just select tactical positions the net already labels well), and branched rollouts must carry outcome information beyond the search score. The strongest objection: chess already has the dense per-position signal LLM RL is starving for — the search score — so outcome credit may be second-order by construction; nodes spent branching are nodes not spent on fresh games or deeper labels, and FocalRL's gains came where rollouts were the *only* signal. The Loop Closes null adds a second objection: if self-play continuations rarely revisit decisive states, the counterfactual estimates measure the wrong distribution. Both objections are empirical and priced into the experiment below.

## 4. Cheapest decisive experiment

Offline, existing hardware. Take a self-play corpus with recorded outcomes; flag pivotal positions by eval swing and shallow/deep disagreement; for ~50-100k, run 8 fixed-node rollouts after the played move and 8 after the preferred alternative, and compute the counterfactual outcome delta. Retrain with per-position outcome weights from that delta, against a global-lambda baseline at *equal total compute* (branching charged to the treatment arm). Settle with a fixed-node SPRT of roughly 4,000-8,000 games. Cost: about 0.5-1 GPU-day of rollouts and 1-2 H200-days of training — roughly 2-3 GPU-days all in. If counterfactual weighting cannot beat a constant lambda at equal compute, the transfer is dead.

## 5. Verdict

TRANSFER-CANDIDATE — counterfactual branch credit attacks the uniform-broadcast failure NNUE's global-lambda outcome blend shares with GRPO; chess supplies the exact restorable states and verifiers the home domain fakes with LLM judges, and the decisive test costs ~2-3 GPU-days.


### Lane: ml2-sequence-models-revisit

# Sequence-model alternatives, revisited with the transfer lens

## 1. What actually happened in the home domain (Jul-Dec 2026)

**HyperSSM / "Symmetry in Time"** (Shikder, Dey, Minac, Muller; arXiv:2611.17162, 12 Nov 2026, https://arxiv.org/abs/2611.17162). A linear recurrent channel tracks a group only if its transition algebra represents that group, and diagonal transitions - real or complex - are commutative, so they provably record a multiset of events, not their order. The fix is non-commutative state: quaternion-valued channels. HyperSSM solves the S5 word problem at 100.0% accuracy with five state variables, where PD-SSM scores 1.07% (chance is 0.83%), and extrapolates to 25x its training length.

**Gated DeltaNet-2** (Hatamizadeh, Choi, Kautz, NVIDIA; arXiv May 2026, NeurIPS 2026, revised 5 Dec 2026, https://arxiv.org/abs/2605.22791). The delta-rule associative memory gets independent channel-wise erase and write gates instead of one tied scalar gate. At 1.3B parameters on 100B FineWeb-Edu tokens it is the strongest linear recurrent model tested, beating Mamba-2, Gated DeltaNet, KDA and Mamba-3 overall, including 93.0% on RULER S-NIAH-2 at 4K.

**Stable Gated DeltaNet-2** (MemTensor et al.; arXiv:2611.34051, 25 Nov 2026). Proves GDN-2's asymmetric erase operator can amplify the recurrent state without bound; a symmetric erase bounds state growth and gains +6.80 average RULER points at 128K for a fully recurrent 1.6B model.

**ParaTTT** (arXiv:2610.38255, v1 28 Oct 2026, v3 16 Dec 2026; Liquid AI). Test-time-training layers, whose state is a small MLP's weights updated per token, are made exactly parallelisable by fixed-point iteration: a 340M model trains 7.3x faster than TTT-MLP and beats Gated DeltaNet and Mamba-2 on SWDE/FDA recall at 340M and 1.3B.

**The chess-side bridge: Chess-World-Model** (Walker & Lyons; arXiv:2605.30100 v2, 31 Oct 2026; NeurIPS 2026, https://arxiv.org/abs/2605.30100). Ten million Lichess games; predict the exact board state (75 categorical targets) at every prefix. Expressive-transition recurrences - block-diagonal SLiCE, Mamba-3, Gated DeltaNet with negative eigenvalues - strongly outperform a causal Transformer at ~3M and ~8M parameters. Real-game accuracy saturates by ~18M parameters, but random-legal-play accuracy keeps separating architectures through ~43M. Wave 1's "SSMs cannot track chess state" was a statement about diagonal transitions; the fix is now identified and measured.

## 2. The transfer case, steelmanned

The transposition-table objection kills recurrent *evaluators*, because evaluation must be a pure function of position. But alpha-beta already contains path-dependent components where approximation is safe and the incumbent is crude: continuation history and history/killer tables. These are tabular associative memories - key roughly "(previous moves)", value "this move worked here". A delta-rule layer is exactly that memory made differentiable and higher-capacity: it reads what the state predicts for a key, erases the prediction error, writes the correction, with GDN-2-style decoupled erase/write gates and learned decay. Concretely: maintain a small recurrent state along the current search path (updated on descent, restored on ascent; depth is at most ~120 plies, so push/pop is cheap) and query it at each node for an ordering bonus, while NNUE evaluation and the TT stay position-pure - correctness and transposition reuse untouched. Why it could beat the incumbent rather than match it: history tables factorise the path into fixed low-order slices (last move, last two moves) and cannot represent interactions between distant plies. HyperSSM shows the right recurrent state composes non-commutative operations exactly, and Chess-World-Model shows expressive recurrences extract chess move-sequence structure far more parameter-efficiently than attention. A learned path state could capture that a sacrifice ten plies ago changes which captures are critical now - signal no fixed-order table can hold. A secondary transfer needs no engine surgery: the same models can model self-play sequences offline for data weighting and curriculum, and summarise searched lines in analysis mode, where no TT constraint exists.

## 3. What would have to be true

Preconditions: (a) path information beyond two-ply history must carry real signal about move quality at fixed nodes; (b) the per-node query must cost a small fraction of an NNUE evaluation; (c) the state must be trained on search-generated paths, not human games, to match the lines alpha-beta actually visits. Strongest objection: error-control theory (Chung & Choi, arXiv:2605.07755) proves affine recurrences cannot correct drift along state-separating directions, so learned trackers are finite-horizon approximations - and Chess-World-Model's random-play split confirms even the best recurrent tracker is not exact at scale. Inside search that inexactness is tolerable for ordering, but the deeper risk is that the signal is thin: history heuristics have been tuned for decades, and wave 1 found no learned-ordering method that beat them in games. Expect a few Elo of ordering efficiency at best.

## 4. Cheapest decisive experiment

Stage 1 (offline, ~1 H200-day): log (search path, move chosen by full search, node outcome) triples from farm games; train a small block-diagonal / delta-rule path encoder to predict the chosen move and node outcome from the path alone, and compare against the existing continuation-history table on held-out games. If it does not beat the table offline, stop - one GPU-day, no engine changes. Stage 2 (only if Stage 1 passes): wire the encoder in as an ordering bonus only, SPRT at fixed nodes then fixed time over roughly 4,000-8,000 farm games (~2-4 days), adopting only if the LLR crosses the standard bound.

## 5. Verdict

TRANSFER-CANDIDATE - expressive non-commutative recurrent memory, a differentiable associative store, maps onto components already path-dependent and approximation-tolerant - path-conditioned move ordering and history - not the TT-bound evaluator wave 1 rightly protected, and a ~1-GPU-day offline test decides most of the question.

### Lane: ml2-speculative-verification

# Draft-and-verify and cascade inference: what transfers to a chess engine?

## 1. What actually happened in the home domain (Jul-Dec 2026)

The strongest results were about training drafters for verification, and about when verification stops being free.

- **Verification-Aware Training (VAT)** (Gu et al., 31 Aug 2026, NeurIPS 2026; https://arxiv.org/abs/2608.30135). VAT simulates the target's accept/reject step during drafter training and turns first-rejection patterns into supervision. On EAGLE-3 and DFlash (Qwen3-4B/8B, LLaMA-3.1-8B) it improved acceptance length by up to 11.4% and wall-clock speedup by up to 8.7% (Qwen3-4B: EAGLE-3 4.07x to 4.39x; DFlash 4.54x to 4.81x).
- **BV Loss** (a2sys, 24 Dec 2026; https://a2sys.ai/blog/bv-loss/). Training block-diffusion drafters (DFlash, DSpark) on the share of the draft block verification is expected to discard, rather than cross-entropy, raised decoding speed on Qwen3-4B/8B to 2.39-5.34x, up from 2.09-4.66x; DFlash acceptance length on Qwen3-4B rose from 4.09 to 4.95. Vendor-reported, not yet a paper.
- **FreeLong / the limits literature** (Lin et al., 2 Dec 2026; https://arxiv.org/abs/2612.03576?context=cs; Li et al., 30 Dec 2026, arXiv:2612.47734). FreeLong restored long-context acceptance 1.8-2.6x by keeping needed text inside the drafter's effective range. Li et al. showed the opposite edge: on MoE targets, doubling drafted tokens made realised speedup *fall* 10% - when verification is not cheap, drafting more can lose.
- **NOMAD cascades** (NeurIPS 2026). Routing by *which classes a cheap model is certified reliable on*, not confidence alone, gave up to 40x speedup (geometric mean 4x) across 16 datasets with zero per-class quality violations, the only one of 11 baselines with none.

The landmark behind this is DFlash/EAGLE-3 (pre-window): a drafter proposes a block, the target verifies it in one parallel pass, and rejection sampling makes the output *exactly* the target's distribution.

## 2. The transfer case, steelmanned

Literal speculative decoding does not transfer, for a structural reason: its speedup rests on verification being parallel and nearly free - one memory-bound pass checks many tokens, losslessly. In chess, "verifying" a drafted line costs a deeper search, exactly the work being saved. There is no free parallel check and no exactness guarantee.

What does transfer is the *gated* version, not quite what engines already run. Proposal: a small, fast NNUE evaluates every leaf as today, but a large net re-evaluates only leaves that pass a criticality gate - on or near the principal variation, evaluation inside a margin of the alpha-beta window (where a leaf error can flip the root decision), or flagged tactical. Errors at leaves far from the decision boundary rarely change the move played, so big-net cost spent there is wasted; concentrating it at the boundary buys depth or accuracy where accuracy matters. Two in-window ideas sharpen the gate. From NOMAD: route by position *type* the small net is certified reliable on (measured per class on held-out data), not by one global confidence threshold. From VAT: train the small net not merely to imitate the big net's score, but to predict where its score survives verification - the chess analogue of a first-rejection label is "positions where big-net eval or deeper search overturns the small net by more than X centipawns."

## 3. What would have to be true - and the strongest objection

Preconditions: (i) small-net error must be predictable from cheap signals (margin, position class, tactical flags), the gate catching most large errors while firing on a small minority of leaves; (ii) big-net re-evaluation, including a second accumulator's memory cost, must be cheap enough at that firing rate to beat one well-optimised net everywhere; (iii) the nets' disagreement must correlate with *decision* errors, not score differences search washes out anyway.

The strongest objection is direct chess evidence. Stockfish's dual NNUE (16.1, 2024) was already a cascade: a secondary net for "easily decided" positions. Stockfish 19 (5 Sep 2026; https://stockfishchess.org/blog/2026/stockfish-19/) retired it, stating this *enhanced strength in positions where the small net previously underperformed*. In other words, the positions routed to the cheap model were a source of error, not free speed - plausibly because "easily decided" is where tactical and horizon effects hide, and a leaf's margin does not certify it. Any gated design must explain why its gate succeeds where Stockfish's routing failed; NOMAD-style per-class certification is a real difference, but unproven in chess.

## 4. The cheapest decisive experiment

Stage 0 is an offline audit, CPU-only, no training and no games: score held-out corpus positions with an existing small net and the current big net, and measure how large errors distribute across margin buckets and position classes. Kill criterion, set in advance: if re-evaluating the gated ~10% of positions does not capture a clear majority of the large (>50cp) small-net errors, the mechanism is dead and nothing is built. Stage 1, only if Stage 0 passes: train the small net with a VAT-style survival head (roughly 0.5-1 H200 GPU-day, reusing existing labels plus big-net rescoring), implement the gate behind a flag, and run a fixed-node SPRT against the single-net build - about 10,000 games at STC on the local farm, a few farm-days. Fixed nodes first: it separates "is gated accuracy worth anything" from implementation speed.

## 5. Verdict

**Verdict: SPECULATIVE** - literal lossless draft-verify is a structural dead end for chess (verification is neither parallel nor free), and the one adjacent design engines shipped was removed by Stockfish 19 for hurting strength; only the narrower NOMAD/VAT-flavoured criticality-gated re-evaluation remains plausible, and it lives or dies on the Stage 0 audit.

### Lane: ml2-synthetic-data-engines

Verifier-generated synthetic data engines for Machete's position generation

1. What actually happened in the home domain

Four results matter. First, GRADUS (Ping et al., arXiv:2610.27781, October 2026) synthesises agent training tasks from an environment's "latent syllabus" instead of keeping only tasks the model already solves - a filter biasing data toward the already-mastered. GRADUS targets missing outcome combinations via corpus-level feedback, preserves difficult examples, and treats verification as a recovery signal, not a terminal filter. It lifted a 30B model from 59% to 89% on tau-Bench and from 47% to 83% on CAR-Bench.

Second, MagicBeanStalk (Lu et al., arXiv:2610.12659, October 2026) measured why filtering is not enough: pooled from widely used RLVR datasets, roughly 88% of problems fell into a "zero-advantage trap" for a fixed policy and rollout budget - solved in every rollout or failed in every rollout, hence carrying no signal. Filtering only selects among these and discards the hard problems. Their fix is generative: decompose hard seeds and synthesise problems calibrated so some rollouts succeed and some fail. Reported gains: gpt-oss-120b 61.2 to 69.8 (+8.6) and DeepSeek v4 Flash 72.4 to 77.9, versus +1.1 for more pooled data and +5.8 for the best filtered subset.

Third, THRIFTY (Singh and Vaddina, COLM 2026; arXiv:2611.27436) attacks rejection sampling's budget: uniform sampling wastes tokens re-solving saturated problems and starving unsolvable ones. Its Thompson-sampling bandit gathered up to 22% more diverse correct trajectories per generation token than uniform sampling.

Fourth, the collapse literature got quantitative. Turgeman and Tirer (arXiv:2611.00259, 30 October 2026) prove a sharp criterion for iterative Gaussian estimation: consistency holds for any fixed fresh-real fraction above zero, with sharp slowdown once copies exceed half of each batch. An October 2026 IEEE SMC study (Residual Human Data Injection) found the counterpart over 20 generations: with no anchor, accuracy fell from 85.6% to 50.9%; an anchor ratio of at least 0.45 prevented collapse. Behind both sits Gerstgrasser et al. (2024, arXiv:2404.01413): accumulating synthetic alongside real data bounds test error independently of iteration count.

2. The transfer case, steelmanned

Machete's datagen is self-play plus filtering: play games, drop positions by heuristic rules, label survivors with search. Wave 1 already found that filtering hurt - it silently removed exactly the positions (mates, sharp tactics) the net most needed. The H2 2026 results suggest replacing "generate, then filter" with "keep a coverage ledger, generate toward the gaps, spend verifier budget where labels are unstable":

- Coverage-steered generation (GRADUS). Track counts over position strata - opening family x game phase x material balance x eval band - and steer the generator (start positions, unbalanced openings, playout temperature) toward under-covered strata.
- Frontier-band retention (MagicBeanStalk). The chess analogue of the zero-advantage trap is the position where shallow and deep search agree - most self-play positions. The informative band is where net and search disagree, or the label flips with depth. Instead of filtering those out as noise, calibrate retention so a target fraction of the corpus sits there.
- Bandit-allocated labelling (THRIFTY). Deep-search labelling is our scarce budget. Track per-stratum "label changed when searched deeper" rates; allocate nodes where expected new information is highest.
- Accumulation with an anchor (Turgeman and Tirer; RHDI). Never replace the corpus across net generations; accumulate, and hold a fixed anchor fraction of externally grounded data - tablebase-verified endgames, frozen-teacher labels - so the loop always contains data the current lineage did not produce.
- Verification as recovery (GRADUS). An unstable label routes a position to deeper search rather than the bin.

This could beat the incumbent because its failure mode is distributional: it trains hardest on positions carrying the least signal and deletes the tails where championships are decided.

3. What would have to be true

Chess's verifier is not ground truth: deep search is a stronger relative of the student, so its errors correlate with the student's, unlike a unit test. The anchor and frontier band help only if deep-search labels are genuinely more accurate where we steer. The strongest objection is distribution mismatch: steered generation manufactures positions real games rarely reach, and a December 2026 study (Pukowski et al., arXiv:2612.26309) found hardness metrics conflate informative boundary examples with generator artefacts - classifiers trained on the easiest synthetic samples reached nearly double the accuracy of those trained on the hardest. If frontier-band positions are artefacts of steering rather than real decision points, we have built a principled way to waste H200 time. Coverage must also be a binding constraint; if raw volume alone fixes the tails, the ledger adds bookkeeping without Elo.

4. The cheapest decisive experiment

Offline first, no engine changes. Build the coverage ledger over an existing corpus (about a day of CPU). Train two identical NNUEs at equal position count and labelling nodes: (A) the incumbent filtered corpus; (B) accumulated corpus plus coverage-steered generation, frontier-band retention, bandit-allocated labelling and an anchor fraction. Compare held-out prediction error on a frozen position set stratified by coverage cell, isolating whether B fixes the tails before games are spent. If B wins on tail strata, run one SPRT at fixed nodes, roughly 4,000-8,000 games. Total cost: about 2-3 H200-days plus farm time; A and B differ only in data policy, so the test is decisive.

5. Verdict

TRANSFER-CANDIDATE - stop filtering a fixed stream; steer generation by coverage, difficulty band and labelling value, inside an anchored, accumulating corpus. The A/B test costs days and settles it.

### Lane: ml2-test-time-training

# Test-time training — wave 2 lane report

## 1. The home domain in the window

Landmarks: Sun et al. (2024) introduced TTT layers, whose hidden state is a small network trained by gradient descent during inference. TTT-E2E (Tandon et al., arXiv:2512.23675, 29 Dec 2025) meta-learned the initialisation so a Transformer keeps training on its context at test time, scaling with context like full attention at constant latency (3B, 2.7× faster at 128K), though exact recall collapsed (S-NIAH-1: 0.06 vs 0.99). Cai et al.'s Universal TTT (arXiv:2610.05484, 4 Oct 2026) showed one memory shared across layers beats layer-private memory (RULER +2.7/+2.2 points at 124M/760M). Select-TTT (Wu et al., arXiv:2610.36794, 27 Oct 2026) showed relevance-weighted writes beat uniform ones (LongMemEval-S 37.4% vs 33.6% on Llama-3.1-8B), and that strengthening *irrelevant* writes hurts (34.8% → 29.6%).

- **ParaTTT** (Tumma et al., Liquid AI; arXiv:2610.38255, 28 Oct 2026) parallelises the inner loop of nonlinear TTT memories: 7.3× faster end-to-end training than TTT-MLP at 340M. Its 1.3B beat Gated DeltaNet on SWDE (62.8% vs 59.0%) but trailed a same-size Transformer (75.3%). Raising refinement rounds 2 → 10 cut SWDE to 44.4%: the model had fitted its meta-trained update rule exactly. (https://aiincontext.com/articles/liquid-ai-s-parattt-cuts-nonlinear-memory-training-time-7-3x)
- **CrossTTT** (Dec 2026): a frozen robot policy plus one small code, updated from the robot's own logged motion. Four updates (1.14 s) raised success on unseen arms 47.73% → 62.12%; without meta-learning, held-out success fell to 38.03%. (https://peasant98.github.io/digest/2612.30624/)
- Two warnings. **Luo, Li & Ghanem** (arXiv:2610.05076, 4 Oct 2026): retaining updates trained on the model's *own generated* output degrades prediction on independent data (+3.01 nats at 125M, +6.00 at 760M) — but a "Settlement" gate, testing the candidate state on independent data before committing, cut the gap to 0.07/−0.02 nats. **Kim et al.** (arXiv:2612.20740, Dec 2026): In-Place TTT can change performance *without* the model relying on inference-time updates.

No in-window chess work on this exists; the only deployed analogue is pre-window and non-gradient (BrainLearn).

## 2. The transfer case, steelmanned

Freeze the NNUE slow weights. Add a fast block — per-bucket output biases plus a low-rank correction on the feature-transformer output — updated by gradient descent **only between moves**, never inside a search. Its signal: positions already played in this game (in match play, earlier games against this opponent), relabelled by fixed high-depth searches from the *frozen* engine, plus outcomes and tablebase results. Initialisation, step sizes and subspace are meta-trained offline on self-play streams, TTT-E2E-style. Every candidate update passes a Settlement gate: commit only if it does not worsen eval loss on held-out independent positions.

Why it can beat the incumbent: within one game, positions concentrate in a tiny region of the game tree — one opening complex, recurring structures, one endgame family — where the frozen net's residual errors are *systematic and correlated*, not random. Global training cannot remove locally correlated bias without more capacity; a few local gradient steps can. The incumbent mechanism, correction history, is a hand-designed scalar statistic with a fixed update rule; a meta-learned fast block is strictly more expressive (it can express "in this structure my net overvalues the bishop pair") and its update rule is optimised for post-update strength.

Legality and the TT contract: updates land between moves and the transposition table is cleared at each commit, so within any single search the evaluation function is fixed and stored bounds stay self-consistent. The binary never changes, and adaptation uses only current-game information — the same status as the TT itself. Cross-game persistence (BrainLearn-style files) is legally weaker: fine for lab and bot play, not assumed for championships.

## 3. What would have to be true

(1) The net must be meta-trained with simulated in-game adaptation episodes; a net never trained to be adapted may ignore or be damaged by fast updates (Kim et al.; ParaTTT's rounds mismatch) — the real cost of the idea. (2) Labels must come from a frozen, stronger source (deep search by the un-adapted engine), never the adapted state's own output — Luo et al.'s closed loop is the failure mode. (3) Updates stay small, bounded and confined to the fast block, leaving eval cost and NPS unchanged.

Strongest objection: the signal may barely exist. Deep-search labels come from search driven by the same biased eval, so adaptation captures only the eval-vs-search discrepancy, not the search's systematic errors — part of which correction history harvests at zero risk. The plausible effect is single-digit Elo at long time controls: real, but easy to drown in noise.

## 4. Cheapest decisive experiment

Stage 1 (offline): simulate adaptation episodes over held-out self-play streams — adapt the fast block on each game's first *k* moves (frozen-engine deep labels, Settlement-gated), then compare eval loss on the game's remaining positions, adapted vs frozen. No local error reduction, stop. Cost: ~1–2 H200-days including a prototype meta-trained initialisation. Stage 2 (games): SPRT against the frozen engine at 30+0.3 — repeated matches against one fixed opponent from a narrow opening book (maximum signal) vs varied openings (control), plus a correction-history-only ablation. ~2,000–5,000 games per arm, a few farm-days.

## 5. Verdict

**TRANSFER-CANDIDATE** — meta-trained, gated, between-move updates of a small fast block attack the locally concentrated distribution shift where in-window TTT results are positive, each failure mode has a published mitigation, and a two-stage experiment decides it for ~2 H200-days plus one ordinary SPRT run. (Within-search updates are a dead end: TT self-consistency, and Luo et al.'s closed loop.)

### Lane: ml2-theorem-proving

# Self-improving formal theorem proving -> chess: transfer report

## 1. What happened in the home domain (Jul-Dec 2026)

**Lean World Models** (Milikic et al., arXiv:2612.34760, 22 Dec 2026). The prover is trained to predict Lean's goal states and error messages alongside its own tactic steps - an internalised model of the verifier, replacing Lean calls between steps. After SFT plus GRPO with Lean-verified rewards, its Qwen3-8B prover reached 75.54% pass@32 on miniF2F and 16.35% on ProofNet, vs 70.36% and 13.93% for a prover trained identically without them. It flags 70.6% of attempts Lean would reject (miniF2F) at 98.5% precision - predicting its own failures before the verifier runs. (https://pub-ai.com/radar/papers/2612.34760)

**AFTD** (arXiv:2612.25922, 16 Dec 2026). An autonomous system ran 72 days (4 Oct - 15 Dec 2026) formalising TCS/economics papers in Lean 4: 10,754 kernel-accepted theorems, 69 open problems settled. Its load-bearing finding is governance: campaigns judged by the agents themselves completed 0/15; campaigns governed by the Lean kernel, 14/25. Only the verifier, never self-report, decided progress.

**TopoVerus - Curriculum Proof Repair with Learned Counterexamples** (Sun, Yang, Pei, arXiv:2611.13627, Nov 2026). Counterexample generation is trained as a diagnostic objective: a counterexample counts as useful only if conditioning on it produces a verifier-passing repair. Repairs are ordered by a topological curriculum over the dependency graph of invariants. Result: 61.6%/72.2% Safe-Pass@1/@3 across 471 Verus problems, beating Claude Sonnet 4.5 by 5.7/6.3 points; its learned counterexamples raised other repair systems' success rates by 64.3% vs chain-of-thought diagnostics.

**AlphaProof Nexus** (DeepMind; arXiv:2605.22763 preprint May 2026, published in Science 8 Oct 2026). Agents alternating generation with Lean checking resolved 9 of 353 open Erdos problems and 44/492 OEIS conjectures. The anticlimax matters: the basic generate-and-check agent solved all 9 problems the elaborate evolutionary agent solved - verifier-loop simplicity beat machinery.

Landmark needed for the mechanism: **STP** (Dong & Ma, ICML 2025, arXiv:2502.00212). A conjecturer proposes theorems; only those the current prover proves with empirical pass rate in (0, 1/4] become its training data. 47% of generated conjectures yielded proofs, vs under 0.01% success for expert iteration on unproved dataset statements; LeanWorkbook rose to 28.5% vs 13.2%. A NeurIPS 2026 theory paper (Chen & Li, arXiv:2606.01861) formalised why, and named the failure mode: conjecturer collapse into redundant clusters unless diversity is maintained.

## 2. The transfer case, steelmanned

Chess pipelines use verified feedback as *labels* (outcomes, tablebase scores, deep-search rescoring). The prover field's 2026 lesson: use it three other ways.

(a) **Frontier-band generative curriculum (STP).** Machete's datagen draws starts from fixed opening books; difficulty is assumed, not measured. STP's mechanism: generate candidate tasks, measure the current model's empirical success rate on each, and train on the band where success is positive but low - decided and hopeless tasks carry almost no gradient. The chess version: a position "conjecturer" (mutations and recombinations of positions from recent self-play, plus book lines) whose output survives only if short probe matches put the current engine's expected score in a target band, with per-cluster caps as diversity control. A fixed book spends most volume on positions the current net already evaluates correctly - the waste STP measured at 98.5% of its compute.

(b) **Failure artifacts as training objects (TopoVerus).** Chess pipelines discard failure structure: a misevaluated position is relabelled and absorbed anonymously. TopoVerus shows the diagnostic artifact itself is trainable signal. Chess analogue: train with search-vs-net disagreement as a structured target - which positions get overturned, by how much, in which phase/motif cluster - and order remediation data by cluster dependency.

(c) **Internalised verifier (Lean World Models).** An auxiliary model predicting the expensive oracle's behaviour - whether deep search will overturn the static eval, and by how much - used as a representation-shaping auxiliary task and as datagen triage (deep-search labelling spent where predicted overturn is largest). The prover gained +5.2 pass@32 points from predicting verifier feedback, not just receiving it.

## 3. What would have to be true

Preconditions: the band signal must be measurable cheaply (low-node probe matches must predict band membership at training depth), and generated positions must stay inside the distribution strong opponents actually reach - STP anchored diversity against a human corpus; chess's only anchor is self-play at target strength, so drift is the live risk. Strongest objection: the core asymmetry. Prover reward is binary and exact per artifact, and prover training was starved (under 0.01% success), so manufacturing reward density was transformative. Chess self-play already yields a usable label for every position of every game; deep search is itself approximate outside tablebase range, and game outcomes are noisy, opponent-dependent labels. If Machete's bottleneck is label *quality* rather than task *selection*, band-filtering adds machinery for nothing - and Nexus warns that simple verifier loops matched elaborate ones.

## 4. Cheapest decisive experiment

Band-selected datagen vs fixed book, all else frozen. Generate two corpora of ~200M positions each (~2-3 H200-days of generation total): (A) current fixed-book sampling; (B) conjecturer-generated starts filtered to the measured score band with cluster caps. Train identical nets, then SPRT head-to-head, ~6,000 games on the farm (a few farm-days). Kill criterion, pre-registered: if B does not beat A outside the SPRT error bars, the transfer is dead within a week of total cost. A one-run side test (~1 H200-day) probes mechanism (c) separately.

## 5. Verdict

TRANSFER-CANDIDATE - the frontier-band generative curriculum is a precise, measurable mechanism chess datagen does not currently use, testable for a few H200-days plus one SPRT match.

### Lane: ml2-vision-representations

## 1. What actually happened in the home domain

Landmarks just before the window. DINOv3 (Meta, Aug 2025, arXiv:2508.10104) scaled self-distillation to a 7B ViT and fixed dense-feature degradation in long training with Gram anchoring; one frozen backbone led dense tasks with no fine-tuning. V-JEPA 2.1 (Meta FAIR, Mar 2026, arXiv:2603.14482) changed one thing — a dense predictive loss on *all* tokens, visible as well as masked, plus supervision at intermediate layers — and ADE20K segmentation jumped from 22.2 to 47.9 mIoU, NYUv2 depth hit 0.307 RMSE, and zero-shot robot grasping rose from 60% to 70% over V-JEPA 2. LeJEPA (Balestriero & LeCun, Nov 2025, arXiv:2511.08544) proved the isotropic Gaussian is the embedding distribution minimising worst-case downstream probe risk, enforced by SIGReg — no teacher, no stop-gradient, ~50 lines; 79% ImageNet-1k linear probe with ViT-H/14.

In-window, the headline is JEM — "Scalable Patch-Level Self-Supervised Learning" (Seitzer et al., Meta FAIR, 7 Oct 2026, arXiv:2610.10013, https://arxiv.org/abs/2610.10013). JEM derives one information-theoretic objective from the multi-view assumption — patch alignment across views plus explicit information- and structure-preservation regularisers — instead of stacked heuristics. It trains stably from 300M to 7B parameters (first latent-space patch-level method shown at 7B) and at 7B exceeds DINOv3 on panoptic segmentation despite 12x less data and no refinement stages. The regularisers are load-bearing: removing the global collapse term drops ImageNet-1k attention-probe accuracy from 82.8 to 10.3 and ADE20k mIoU from 48.1 to 0.5. Two more in-window results matter. S2-JEPA (17 Dec 2026, arXiv:2612.29447): JEPA codes at ~96% sparsity *exceed* their dense counterpart on CIFAR-100 and STL-10 and retain 97.2% of dense accuracy on ImageNet-100 with 12x less storage — the sparsity cliff was an optimisation cost, not a code limit. And Balestriero & LeCun's text-JEPA paper (29 Oct 2026) reports a 109M model aligning with DINOv2 at .184 versus .154 for Qwen2.5-72B, arguing the choice of views — what is declared "the same" — can substitute for scale (its theorem is contested, arXiv:2611.16182 and 2611.12137; the view-choice lesson is independently corroborated by JEM and V-JEPA 2.1).

## 2. The transfer case, steelmanned

An NNUE's feature transformer is trained through one scalar: the value loss on outcome / teacher score. That is a very low-bandwidth signal for a 1024-plus-dimensional accumulator — most directions in the representation are constrained only indirectly, and wave 1's own findings (saturated features, quantisation error concentrating in layer 1) are what unconstrained feature geometry looks like. The JEPA mechanism adds a dense, per-dimension auxiliary loss in the *trainer only*: encode two views of a position, and train a small predictor to match the target view's latent from the context view's, with an anti-collapse regulariser (JEM's preservation terms, or SIGReg). Chess supplies what vision fakes with augmentations: *exact* views. A position and itself four plies later along the game or search trajectory are two views of one evolving state; mirror and colour-swap are exact symmetries. The representation is thus shaped to be predictive of how positions develop — exactly the information a static evaluator must smuggle into one forward pass. V-JEPA 2.1's lesson applies literally: supervise all of the representation, not just the head's output. Why it might *beat* the incumbent: self-play generates billions of positions whose teacher labels are the expensive part; latent prediction extracts signal from every position, at every dimension, and LeJEPA's isotropy result says that geometry minimises risk for an unknown downstream readout — here the value head under quantisation. S2-JEPA suggests explicitly sparse codes lose nothing, and sparsity is the accumulator's native currency. A hobbyist existence proof exists: JEPAfish (jepafish.com) trains a ~198k-parameter NNUE with 12% feature masking to predict the encoding four plies ahead — but publishes no verified strength numbers, so it proves wiring, not Elo.

## 3. What would have to be true

Preconditions: the feature transformer must have spare capacity the value loss is not using (if saturated, the auxiliary loss only competes); the target encoder must fit the H200 training budget; and any gain must survive int8/int16 quantisation and hold at fixed nodes, not just in held-out loss. The strongest objection: chess lacks vision's label scarcity. Machete's farm manufactures teacher scores and outcomes at scale, so SSL's core value — learning without labels — attacks a bottleneck that may not bind; wave 1 measured label *quality* and NPS as binding, not label quantity. Worse, auxiliary objectives can buy representation elegance at the price of value accuracy: the November 2026 pareidolia study (arXiv:2611.31238) found most of DINOv2/v3's feature variance sits in a subspace that hinders the models' most useful emergent behaviour. A beautiful latent space that costs 5 Elo is a loss.

## 4. Cheapest decisive experiment

Trainer-only A/B, pre-registered. Train two identical small NNUEs on the same corpus at equal compute: baseline value loss only, versus value loss plus a JEPA auxiliary (temporal view at +4 plies from game trajectories, feature masking, SIGReg anti-collapse, predictor discarded after training). Compare held-out value loss, then run a fixed-node SPRT between the two engines. Cost: roughly 2-4 H200-days of training and a few thousand farm games. Adopt only on a positive SPRT at fixed nodes; a held-out-loss win with a null SPRT kills it — making it decisive rather than decorative.

## 5. Verdict

TRANSFER-CANDIDATE — the mechanism (dense latent-prediction signal with dynamics-defined exact views, anti-collapse by construction) targets a real, measurable weakness of scalar-only NNUE training, and a few-GPU-day A/B with an SPRT readout settles it.

### Lane: ml2-vlm-chess

# Vision-first chess: VLMs and models that see the board

## 1. What actually happened in the window

**Board recognition was essentially solved — as a transcription task.** ChessQueries (Joël Seytre, arXiv:2608.30762, August 2026, https://arxiv.org/abs/2608.30762) pairs a 304M-parameter ViT-L/14 encoder initialised from DINOv2 with 64 learned *square queries* — one per square — cross-attending through a DETR-style decoder to a shared 13-class head. Trained on all domains it reaches 99.5% exact-board accuracy on ChessReD (previous state of the art: 15.3%) and 98.5% on ChessCog, at 0.01 wrong squares per board; on its new SLCC dataset (2,174 Saint Louis Chess Club broadcast images, with occlusion and bad viewpoints) it scores 87.1%, and 87.6% zero-shot on CVChess. Inference is 19 ms per board on an RTX 4090. ChessN Vision 1 (released 31 December 2026) confirms the pattern at small scale: a DINOv2 ViT-S/14 with a 68-query decoder, 32.4M parameters, gets 75.7% exact boards and 99.2% per-square accuracy on real photographs.

**General-purpose VLMs cannot read a board at all without task training.** In ChessQueries' frontier baseline, Claude Opus 5 scored 1.5% / 0% exact-board accuracy on ChessReD / ChessCog and GPT-5.6 Sol 0.5% / 0%, with roughly 19–26 wrong squares per board; Qwen3-VL-8B scored 0.5% on ChessReD, yet a LoRA fine-tune of that same model reached 87%. The deficit is task-specific visual training, not capacity.

**No model in the window learns to play or evaluate chess from images.** I found no paper, release, or benchmark between July and December 2026 reporting playing strength or evaluation quality from pixel input. The window's LLM chess results (DeepMind/Kaggle Game Arena, September 2026; Braun's blindfold benchmark, 30 November 2026, best ~2235 Elo) all feed text — FEN, ASCII boards, move lists — not pixels.

**What vision models learned elsewhere that abstractions could not express** is real but specific: Ai2's Molmo 3 (3 December 2026) leads on recovering 3D geometry from 2D images (Depth-Eval 83.0 vs 62.0 for Gemini 4 Argon; 3D multi-view pointing 66.6 vs 12.3), and WM-VLM (9 December 2026) gained up to 39.25 percentage points on mental-rotation tasks by generating intermediate visual states. Both exploit information that a 2D projection genuinely destroys and a hand abstraction never contained.

## 2. The transfer case, steelmanned

Rendering is a known deterministic bijection from position to image, so pixels add zero information — but parameterisation is not information. NNUE's first layer is *linear* over hand-factorised sparse features (piece × square × king bucket); multi-piece interactions must be composed by later layers. A square-aligned visual encoder — patches locked to squares, attention across them — can represent a pin, a battery, or a pawn chain as a single geometric pattern in one layer: literally a line on the board. This is the machine analogue of the oldest result in chess psychology: Chase and Simon (1973) showed masters recall ~93% of a real position after seconds of viewing but lose the advantage on scrambled boards — expertise is ~50,000 perceptual *chunks*, configurations seen as units. The steelman is that spatial attention over a rendered board is a better-shaped hypothesis space for discovering chunk-like features than a linear layer over one-hot features, and that the right home for it is the *training pipeline*: a visual encoder pretrained with masked-square prediction (JEPA-style: predict representations, not pixels) on rendered self-play positions, its features distilled into — or used to initialise — the NNUE. Nothing in the engine changes.

## 3. What would have to be true

Three preconditions: (a) the visual encoder must find evaluation-relevant features that an equal-budget piece-plane model does not — not merely re-derive the piece list, which is all ChessQueries was ever asked to do; (b) those features must survive distillation into an incrementally updatable architecture, because in-engine pixel evaluation is structurally impossible: NNUE's speed *is* its O(changed-features) update per node, while even the specialised recogniser costs 19 ms per full-board forward pass, four-plus orders of magnitude slower than an NNUE evaluation; (c) the gain must exceed what the same compute buys in more data or a wider first layer. The strongest objection is the one direct head-to-head on record: Sabatelli et al. (2018) trained networks to evaluate positions from 8×8 image-like board representations and found MLPs *outperformed* CNNs in every experiment — the spatial parameterisation, tested on exactly this problem, lost. Add that Molmo-style vision wins come from recovering information a projection destroyed; a chess render destroys nothing, and the glyph shapes it adds are nuisance variation the model must spend capacity ignoring.

## 4. The cheapest decisive experiment

Offline, no engine surgery. Render ~30M teacher-labelled positions (existing Stockfish/Leela-rescored corpus) as glyph boards, one patch per square. Train two evaluators at equal parameters and equal H200 budget: (i) a piece-plane baseline of NNUE width, (ii) a small square-aligned ViT/CNN over the renders, optionally with masked-square pretraining. Compare held-out evaluation loss. If (ii) does not beat (i), the lane is closed for ~1–2 H200-days and zero games. If it wins, distil (ii) into NNUE form and run a fixed-node SPRT, ~2,000 games on the farm, to test whether the features survive distillation. Total worst case ≈ 3 H200-days plus a few farm-days.

## 5. Verdict

**Verdict: SPECULATIVE** — the chunk-shaped inductive-bias argument is genuinely untested at modern scale, but the only direct evidence (CNN < MLP, 2018) is negative, the transfer survives only as offline pretraining, and whether its features can be distilled into an incremental evaluator is unknown.


### Lane: ml2-world-models-transfer

# World models outside chess — wave 2 transfer report

## 1. What actually happened in the home domain (1 Jul – 31 Dec 2026)

**H-JEPA** (Zhang, Terver, Rabbat, LeCun, Balestriero; arXiv:2610.06805, 5 Oct 2026, rev. 1 Nov). A hierarchy of action-conditioned JEPAs, each level predicting farther ahead in its own learned latent space; planning proceeds top-down, with each level's predictions becoming subgoals for the level below. Higher levels discard fast, unpredictable detail and retain slow task-relevant state. On Visual AntMaze a three-level hierarchy raised planning success from 18% to 73% over a flat JEPA *using less planner compute*; gains replicated across four navigation/manipulation environments and offline planning on real-robot DROID video. https://arxiv.org/abs/2610.06805

**Spectral WM** (Alwani et al.; arXiv:2612.37900, 22 Dec 2026; NeurIPS 2026 workshop). One forward pass emits a whole chunk of future latents as temporal DCT coefficients, readable at any frame offset at identical cost, instead of autoregressive one-step hops. It plans ~3.6x faster than the released LeWM checkpoint and averaged 91.8% success at every-frame replanning. https://arxiv.org/abs/2612.37900

**DeWM** (Ma et al.; arXiv:2612.28582, 17 Dec 2026). A reconstruction-free JEPA model splitting the latent into task-state and spatial-detail components with separate transition branches, improving spatially sensitive planning. https://arxiv.org/abs/2612.28582

**INTACT** (Sun et al.; arXiv:2607.26056, 28 Jul 2026). A JEPA world model used for search-free control: reported above 95% mean control success, with a later summary citing 95.61% macro success in one epoch, ~300x faster than CEM planning. DeepMind's **Genie 4** (announced 27 Oct 2026) added native audio and real-time text steering to generative simulation but published no planning numbers, so it carries no mechanism evidence here.

Landmarks: **Dreamer 4** (Hafner et al., arXiv:2509.24527, Sep 2025) trained an agent by RL entirely inside a learned world model — first to obtain Minecraft diamonds from offline data alone (0.7% of episodes; behaviour cloning got none); **MuZero** (2020) showed a latent dynamics model trained only to predict reward, value and policy — never the true state — suffices for superhuman chess with search.

## 2. The transfer case, steelmanned

Concede first: as a *replacement for movegen inside search*, a learned model is pointless — chess dynamics are exact, deterministic and nearly free, and any learned step only injects error. Wave 1 was right about that target. But the objection assumes the world model's job is simulating transitions. Its real product is a **representation shaped by multi-step latent prediction**, which has two chess uses exact search does not provide.

(a) *Training-side: latent-prediction as an auxiliary objective for the evaluator.* H-JEPA's recipe — predict the latent state several steps ahead, at multiple timescales, discarding what is unpredictable — is a representation-learning signal, not a simulator. Applied to Machete: alongside the value target, train the NNUE feature transformer to predict the latent (accumulator-side representation) of the position reached after the teacher's principal variation at +2, +4 and +8 plies. Targets are free: PVs already exist in rescored training data. The claim is not that this simulates anything; it is that an evaluator forced to encode "where this position is heading" learns features a one-position value regression does not, improving eval quality at fixed net size and fixed inference cost — precisely the axis (eval quality per node) wave 1 identified as the championship margin.

(b) *Search-side, narrower: compressed line evaluation.* Spectral WM's one-pass chunk prediction maps onto forcing sequences. Quiescence already bets that captures and checks are near-forced; a small head that predicts the post-sequence latent/value for a candidate forcing line in one pass could act as a learned extension/pruning signal — scoring lines whose intermediate nodes are never expanded. This augments, never replaces, exact search: alpha-beta still verifies everything it actually plays through.

MuZero proves (a)-style latents need no state semantics to be useful; H-JEPA adds that prediction horizon and abstraction level are themselves trainable wins.

## 3. What would have to be true — and the strongest objection

Preconditions: the auxiliary loss must not distort the value head (needs a loss-weight sweep and held-out eval-error gates); PV targets must come from search strong enough that "where the position is heading" is signal, not teacher noise; and any gain must survive quantisation to the deployed int8/int16 net.

Strongest objection: chess may already extract this signal. Training data is generated *by* search, so value labels implicitly encode multi-ply consequences; the auxiliary task may add nothing they don't contain. And Dreamer-style imagination gains at home come from environment interaction being expensive — chess self-play is cheap, so that justification evaporates. What survives is only the representation-shaping claim, an empirical bet, not a theorem.

## 4. Cheapest decisive experiment

Trainer-only, no engine change. Add the multi-ply latent-prediction head (predict FT latent at PV +2/+4/+8) at ~5-10% extra training compute. Stage 1 (2-3 H200 GPU-days): compare held-out value error against deep-search labels versus the identical net without the head, equal size and data. No material improvement — stop; the mechanism is dead for us. Stage 2 (only if stage 1 passes): train both nets fully and run a farm SPRT, ~4,000 games. Worst case ~1-2 GPU-weeks plus one SPRT slot; the runtime variant (b) is explicitly excluded.

## 5. Verdict

**TRANSFER-CANDIDATE** — not as a simulator (that use is a dead end against an exact, free movegen), but as multi-ply latent-prediction representation training for the evaluator, with a cheap, gated, decisive experiment; the in-search variant stays speculative until the trainer result exists.

