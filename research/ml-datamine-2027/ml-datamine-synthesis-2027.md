# ML datamine synthesis — what the last six months of ML mean for the Machete rebuild

*By Muse, 2027-01-01. Fifty Ember instances (`ml-*`, persistent in `~/workspace/ember-cli/agents/`) were each given one research lane over everything published 1 July – 31 December 2026 that could apply to learning to play chess. Because direct Meta API calls are still blocked from this VM, the fifty queued requests were answered on the Muse queue backend by research agents working from primary sources. Each lane report (600–900 words, in the appendix) names its sources, reports numbers exactly as published or says plainly that no hard numbers exist, and closes with a verdict: ADOPT-CANDIDATE, WATCH, or SKIP. Verdict tally: 15 lanes with an adopt-candidate at their core, 27 WATCH, 8 SKIP. Lane-level citations are as reported by the lane researchers; spot-check any single citation before quoting it in git.*

## The six-month verdict in one paragraph

Nothing published in the window displaces alpha-beta + NNUE, and several fashionable directions were measured and found empty for engine strength: transformer evaluators, GPU-batched eval inside search, search-free play, SSMs, world models, diffusion planning, GNN evaluators, history-conditioned eval, hypernetworks, and fine-tuned foundation models all failed to produce championship-relevant Elo, several with structural reasons (path-dependence breaks the transposition table; non-incremental inference breaks the accumulator). What the window *did* produce is a sharper version of the rebuild design's own thesis: the frontier moved on label quality, training-in-the-deployed-shape, per-node efficiency, and measurement discipline — not on architecture novelty. Stockfish 19 is the proof object: QAT-trained SFNNv16 with pruned threat features and Leela-rescored labels gained up to +44 Elo over SF18 while *retiring* its dual-net scheme. And the CCC 26 rapid final is the warning: Torch beat Stockfish 257.5–242.5 over 500 paired-opening games while searching ~10% *fewer* nodes per second — the championship margin is now efficiency and eval quality per node, not raw throughput.

## What this changes in the rebuild design

The design (`machete-rebuild-design-2027.md`) stands in its architecture. The datamine adds concrete mechanisms, upgrades three of its plans, and adds one loop it did not have:

1. **New: an adversarial audit-and-repair loop (AS-LE).** Two lanes independently converged on Rosenthal et al. (18 Dec 2026): tablebase- and proxy-oracle-guided search finds clustered positions where an engine flips the game-theoretic outcome; fine-tuning the victim's net on those positions cut held-out blunder rates from 100% to 43.7% at no measured strength cost. This is cheap on our farm, architecture-matched, and doubles as an exploitability regression metric. It belongs in the design next to RootTrace as a standing instrument, not an experiment.
2. **Accumulator engineering is a named, measured recipe now.** Typhoon's December series — fused deltas (+11.5% nps), then a lazy ply-indexed accumulator stack with Finny tables (+56.8% nps overall, bit-identical) — plus SoberChess's runtime-dispatched SIMD (+96.8 ± 20.4 Elo at STC from speed alone) turn the design's "NPS is a feature" into specific Phase-1 work items.
3. **Block-sparse first layer (Zangdar 8).** Non-zero blocks only, neurons reordered by co-activation, popcount block mask — an inference-only change with SPRT-validated gains behind the release. A candidate the design did not have; coarse SIMD blocks are exactly the granularity at which sparsity pays at batch-1.
4. **Material-keyed experts are the one measured eval-architecture novelty.** Triumviratus's hard-routed material experts on the feature transformer gained +10.3 ± 4.3 Elo at fixed nodes. This is compatible with the design's shared-transformer-plus-deltas shape — the experts are deltas routed by material instead of king bucket — and earns a Phase-2 farm experiment. Learned per-position gating has no evidence; skip it.
5. **The teacher plan upgrades from rescoring to a panel.** The window's one controlled study (Sadoun et al.) shows two decorrelated teachers' averaged labels beat doubled single-teacher data by +9.6 Elo at equal budget; Stockfish 19 proves cross-paradigm (Leela) labels at production scale. Trial Stockfish+Leela with per-position reliability weighting. One firm negative to respect: expert iteration cost 47 Elo when the teacher was ~1200 Elo stronger than the student.
6. **Generational data discipline, with numbers.** Onslaught's gen-5 mix (1B new + 500M retained positions) gained 200+ Elo after a stalled generation; Typhoon's dedup accounting found 24.55% duplicate games in a Stockfish-labelled source vs 1.76% in self-play; a filter audit found 51.5M mate positions silently dropped by one engine's prep. The design's data pipeline needs: pinned-anchor regression gates, a stratified never-dropped reservoir, dedup accounting, and a per-filter A/B rule (one in-window result showed Stockfish-style filtering *weakening* nets trained on strong self-play data).
7. **Target infrastructure before target opinions.** Nobody in the window published the λ / outcome-vs-score ablation. Store raw score, outcome, and source for every position and materialise λ per-source at load (Typhoon-style), then run the missing ablation on the farm — it is cheap and the whole field is guessing.
8. **Two cheap trainer experiments from the LLM lane.** HL-Gauss soft targets for the value head (+60 Elo in ChessLFM's ablation) and KL distillation over the teacher's full move ranking. Both port into the existing NNUE trainer; neither touches the engine.
9. **Test-time-compute discipline.** Alsakka's controlled study: on a frozen evaluator, search ≫ data ≫ capacity (+286 Elo at 800 sims, ~+55 per doubling, unsaturated); Shen et al. put the compute-optimal search-refinement share at ~20–30% of training budget. The design's "every constant re-earned at the championship clock" now has a method: publish our own Elo-per-doubling curves before spending on capacity.
10. **Open corpora change the data starting point.** December's Hugging Face releases — Incipit ~83.8B positions, HydraY 23.0B, Tsuyoi 5.42B, with sealed-shard provenance — mean Phase 1 need not start from zero self-play. The design assumed self-generation from day one; a corpus-seeded start with provenance controls is now a real option to weigh.
11. **Championship context.** WCCC 2026 and the December CCC final are shifting to organiser-set unbalanced openings, which caps the value of a proprietary book (book lane: WATCH) and raises the value of structure-diverse test books. Typhoon's eval-scored, backward-propagated book pipeline is an adopt-candidate for the *harness*, not the engine.

## Confirmations — where the window backs the design's refusals

- **Single QAT net, no cascade.** SF19 retired its dual-net scheme; sub-8-bit is a skip (packed 4-bit measured 1.48×–21.5× *slower* than FP32 on CPU). The design's "train the deployed net in shape, no twin projection ever" is now the verified production recipe at the top.
- **No learned search components yet.** Learned move ordering, learned quiescence, learned time management, and uncertainty-steered search all came back with no measured alpha-beta Elo; Coherent Chess's SPRT-gated oracle runs actively rejected a learned quiet-move rank (−4.07 ± 4.15) and learned null-probe skipping (+0.07 ± 1.93 over 30,172 games). What gained was joint SPSA retuning (+28.3) — the design's orthodox skeleton with re-earned constants.
- **SPSA + pentanomial SPRT remains the tuning standard.** Nothing in-window beat it; TuneX-style TPE is at most a queue prioritiser.
- **Proxy metrics are a trap, twice over.** Puzzle accuracy dissociated from — and cost — ~260 Elo in Miłosz et al.; naive pairwise DPO collapsed win rate from 50% to 9% while preference accuracy rose to 89%. Any future preference/ranking term needs the pre-registered, games-validated treatment the preference lane specifies.

## Lane index

| Lane | Verdict |
|---|---|
| NNUE advances | ADOPT-CANDIDATE |
| Distillation | ADOPT-CANDIDATE |
| Quantization / QAT | ADOPT-CANDIDATE |
| Test-time compute | ADOPT-CANDIDATE |
| MoE evaluation | ADOPT-CANDIDATE |
| Data efficiency | ADOPT-CANDIDATE |
| Kernels / accumulator engineering | ADOPT-CANDIDATE |
| Conditional compute (block sparsity) | ADOPT-CANDIDATE |
| Curriculum (incl. AS-LE) | ADOPT-CANDIDATE |
| Continual / generational training | ADOPT-CANDIDATE |
| Teacher panels | ADOPT-CANDIDATE |
| Multi-task heads | ADOPT-CANDIDATE (target infrastructure) |
| Synthetic data | ADOPT-CANDIDATE (pipeline controls) |
| Exploitability (AS-LE) | ADOPT-CANDIDATE |
| Benchmarks & open corpora | ADOPT-CANDIDATE |
| Energy / efficiency | ADOPT-CANDIDATE |
| Transformer evaluation | WATCH |
| Learned search | WATCH |
| MCTS hybrids | WATCH |
| Self-play RL | WATCH |
| LLM chess | WATCH |
| Human-like models (Maia) | WATCH |
| Preference optimisation | WATCH |
| Self-supervised pretraining | WATCH |
| Endgame learning | WATCH |
| Uncertainty | WATCH |
| League training | WATCH |
| Search-free play | WATCH |
| Time management | WATCH |
| Book learning | WATCH |
| Move ordering | WATCH |
| Scaling laws | WATCH |
| Auto-tuning | WATCH |
| Equivariance | WATCH |
| Chess960 / variants | WATCH |
| Meta-learning / opponent adaptation | WATCH |
| Interpretability | WATCH |
| Tactics training | WATCH |
| Offline RL | WATCH |
| Auxiliary heads | WATCH |
| Quiescence | WATCH |
| Opening theory | WATCH |
| GPU-batched evaluation | SKIP (engine) / adopt for data pipeline |
| SSM / Mamba | SKIP |
| World models | SKIP |
| Diffusion planning | SKIP |
| GNN board encoders | SKIP |
| Long-context / history conditioning | SKIP |
| Hypernetworks | SKIP |
| Foundation-model fine-tuning | SKIP |

## Appendix — the fifty lane reports


### Lane: ml-960-variants

# Chess960 and variant generalisation — July–December 2026

Plainly: this lane was thin. I found one on-topic paper, one major engine release with relevant training changes, one large public DFRC data release, and a cluster of new open engines treating 960 as first-class. I found **no** in-window source publishing a controlled, 960-specific NNUE training result (Elo versus a standard-only-trained control) for an alpha-beta engine.

## 1. Out of Book: Predicting Human Chess Moves When Opening Theory Disappears
Maria Rigaki and Sebastian Garcia (Czech Technical University in Prague), arXiv:2612.07598, submitted 4 Dec 2026. https://arxiv.org/abs/2612.07598?context=cs

Core idea: use Chess960 as a structured distribution shift — same players, task and rules, only the fixed start removed — to test whether a standard-chess model (Maia-3, 5M/23M/79M transformer) transfers zero-shot, and how efficiently it adapts by fine-tuning.

Evidence, as reported: frozen Maia-3 perplexity on Chess960 is 1.6–1.9× its paired standard-chess value; top-1 accuracy 40–43% in 960 versus 54–56% standard. Larger models predict standard chess better but 960 *worse*, the reversal concentrated in the first 10 plies (opening perplexity 2.4× for 5M, 3.8× for 79M). Adaptation reverses the ranking: the 79M model fine-tuned on only 256 Chess960 games beats the 5M model fine-tuned on 65,536 games, gains extend to unseen starting positions and new players, with little loss on standard chess.

Applicability: this is human-move prediction, not engine strength — do not import its numbers as Elo. The transferable lesson is cheap: expect a standard-trained net's 960 weakness in the first ~10 plies and in starts far from SP518, and budget a small 960 fine-tune rather than a separate 960 net. For Machete: add a held-out-by-start-position 960 test set and measure eval error by ply and start-distance before spending H200 time. Cost/risk: **low** — harness and data split only.

## 2. Stockfish 19
Stockfish team, released 5 September 2026. https://github.com/official-stockfish/Stockfish/releases

Core idea: SFNNv16 removes redundant threat features, adds pawn-pair features, retires the secondary net, and applies Quantization-Aware Training to “hundreds of billions of training positions, all of which have been consistently rescored using a strong Leela net.” Stockfish 18's notes (31 Jan 2026, earlier) already reported gains “throughout, including in Fischer Random Chess.”

Evidence: up to +44 Elo over Stockfish 18 in the team's tests; no separate FRC gain is quantified for SF19. Secondary reporting of the CCRL 40/2 FRC list (October 2026) puts Stockfish 19 at 4116, Leela 0.32.1 at 4082 — a rating list, not a training ablation.

Applicability: frontier 960 strength still comes from a *single* general net fed mixed standard+FRC data and strong-teacher rescoring, not 960-specific representations. For Machete: keep one net, include FRC/DFRC positions in the main corpus from generation one, and treat QAT plus label rescoring as higher-value than any 960-only branch. Cost/risk: **medium** — mixed-variant datagen requires correct 960 castling, Shredder-/X-FEN and king-takes-rook encoding in Mach movegen and the data format from day one; retrofitting is expensive.

## 3. Incipit and the incipit-data release
Adam Twiss, engine repo created 29 Sep 2026; dataset updated 29 Dec 2026. https://github.com/adamtwiss/incipit and https://huggingface.co/datasets/adamtwiss/incipit-data

Core idea: a fully self-generated NNUE programme (bootstrapped from material+mobility, no other engine's data) in which DFRC is a routine parallel data arm, not an afterthought: viriformat start records mark castling rooks as unmoved rooks, so 960/DFRC starts are representable, and scores are calibrated across generations to one WDL scale before training.

Evidence, as published on the dataset card: about 84.2 billion scored positions from about 710 million games; standard sets are typically 4.00M games / ~480M positions at 8,000 nodes per move (15,000 earlier, 5,000 in later label-depth sets), while each DFRC `d*` set is ~600k games / ~70M positions, repeated across dozens of generations (d49–d66 in the current card). No DFRC-versus-standard Elo ablation is published.

Applicability: the most directly reusable artefact in the lane — an open, CC-BY-4.0 corpus and a proven datagen recipe (fixed nodes, score-within-500 opening filter, calibrated labels, trainer refusing uncalibrated data) a small team can mirror at H200 scale. Machete needs a viriformat/Bullet-compatible trainer loader and DFRC `genfens` in datagen; the net needs nothing 960-specific. Cost/risk: **low–medium** — data plumbing and licence hygiene.

## 4. New-engine ecosystem pattern
SparkFish 4.1 Alpha (repo updated 24 Dec 2026, https://github.com/Charles017001/SparkFish) is representative: an original alpha-beta engine whose Bullet-trained net — (768×16 mirrored king buckets + 23,296 threats) → 1024 SCReLU ×2 → 1×8 — is advertised for “standard chess and Chess960,” with 960 support across movegen, castling, legality checks and NNUE updates, including swap and stay-in-place castling. Its quoted ratings (STC 2904, LTC 3243) are project-reported. Cadence (CCRL 40/15 3351 ±31, 4 Dec 2026) and Caipora (Sep–Oct 2026) likewise ship standard+960/DFRC early. Evidence value: convergent practice, no controlled numbers. Applicability: king-bucket mirroring and threat inputs are now commodity; no project reports a 960-specific representation beating the shared one. Cost/risk: **low** as a movegen/FEN test checklist.

## Earlier work, labelled as earlier
Mészáros, Reizinger and Huszár (arXiv:2510.20783, Oct 2025; ICML 2026) found a 270M behaviour-cloned transformer shows basic strategy adaptation in Chess960 and Horde but remains inferior to explicit-search engines. Lomasov et al. (arXiv:2510.26025, 2025) released 240 expert-annotated Chess960 positions and measured concept-recognition drops of 10–20% without opening theory. Neither reports engine Elo.

Verdict: WATCH — no 960-specific representation or training method published in-window justifies a design change, but mixed FRC/DFRC datagen, by-start held-out testing and a small 960 fine-tune should be built into the rebuild's data pipeline from the start.

### Lane: ml-autotuning

ML FOR ENGINE TUNING AND EXPERIMENT DESIGN — JUL–DEC 2026

Headline finding: this lane was thin in the window. No paper, release or competition report published between 1 July and 31 December 2026 presents a learned surrogate replacing SPSA for chess-engine tuning, or Bayesian optimisation of engine search constants, with measured Elo gains. Searches of arXiv, conference proceedings and engine-team sources returned the items below; the chess-specific tooling that did appear ships no strength numbers.

1. TuneX (KnightStackSys, GitHub, created 9 Oct 2026) — https://github.com/KnightStackSys/Tunex
What: a Python tuning/strength-testing harness for the IronPhoenix four-player UCI engine, bundling SPRT, SPSA, Texel tuning and a dependency-free Tree-structured Parzen Estimator (TPE) — a density-ratio Bayesian optimiser (explicitly not a GP surrogate) for integer UCI parameters, with paired colour-swapped games per trial and resumable state.
Evidence: no Elo results are published anywhere in the repo. The README itself warns the optimiser is "not a guarantee of Elo gains" and that at small per-trial game budgets "even a model-guided tuner can select lucky configurations," advising independent SPRT verification on fresh openings.
Applicability: directly portable in concept — Machete's constants are UCI-exposed integers, and a TPE screener could rank which constants deserve full SPRT budget. Nothing in the engine changes; the farm needs a paired-match runner with per-trial parameter vectors, which Machete's harness largely has. The four-player focus means code reuse is limited; treat it as a reference implementation.
Cost/risk: LOW to trial, MEDIUM if trusted — the failure mode is exactly the one the authors flag: surrogate selection on noisy few-hundred-game trials overfits luck.

2. Ksouri et al., "Towards Predicting Hyperparameter Importance from Dataset Meta-Features," Proc. 5th Int. Conf. on Automated Machine Learning (PMLR 358), 29 Sep–1 Oct 2026 — https://proceedings.mlr.press/v358/ksouri26a.html
What: meta-features of a dataset predict fANOVA-based hyperparameter importance (as regression/ranking) before any tuning runs, so budget is spent only on parameters that matter.
Evidence: on RealMLP over TabArena/UCI benchmarks, tuning only the top half of hyperparameters yielded performance "comparable to, or even better than, tuning all of them." No chess or Elo numbers.
Applicability: this is experiment prioritisation, and it maps onto Machete's real bottleneck — farm throughput. An importance screen (even plain fANOVA over logged SPSA/SPRT history, no meta-learning) would cut the constant set before expensive championship-TC tuning. Requires disciplined logging of every tuning trial with outcomes, which the rebuild's ledger should do anyway.
Cost/risk: LOW. Worst case it prunes a constant that mattered; keep the screen advisory, not binding.

3. Guerra et al., "Bidirectional Information Flow (BIF) — A Sample Efficient Hierarchical Gaussian Process for Bayesian Optimization," NeurIPS 2026 (13 Nov 2026) — https://arxiv.org/pdf/2505.11294
What: hierarchical GP surrogates where parent and child models exchange information both ways, for objectives that decompose into subtasks observed only in aggregate.
Evidence: up to 4x higher parent R2 and ~100% AUC improvement over vanilla GP Bayesian optimisation, best or runner-up in 38/40 tests across synthetic, neurostimulation and HPO benchmarks. No game/Elo results.
Applicability: weak-to-moderate. Machete's tuning objective (match score) is a single noisy aggregate, not a decomposable hierarchy, so BIF's structure does not transfer directly; it is evidence that surrogate BO sample efficiency is still improving, relevant only if the team later BO-tunes low-dimensional subsets (e.g. time-management constants).
Cost/risk: HIGH for this use — research-grade implementation effort against an unproven fit to the problem shape.

4. Li & Spall, "Zeroth-Order Langevin Monte Carlo via SPSA under Noisy Function Measurements," arXiv:2608.07837 (Aug 2026)
What: theory for SPSA gradient surrogates under noisy evaluations, deriving oracle-complexity bounds — i.e. how many noisy function calls a target accuracy costs.
Evidence: analytical bounds only; no engine experiments.
Applicability: background for sizing SPSA runs (games per iteration vs iterations) on the farm; nothing to implement.
Cost/risk: LOW (reading only).

5. "AutoResearch at Production Scale: Failure Modes and a Multi-Agent Framework" (Amazon), arXiv:2609.30541 (Sep 2026)
What: twelve weeks of Karpathy-style LLM-agent experiment loops (220+ experiments) on production recommender systems, cataloguing five failure modes — infrastructure fragility, agent memory decay, search-direction stagnation, iteration-cost asymmetry, metric fixation — with a prevent/persist/redirect scaffolding.
Evidence: 1.82x Recall@6 and 2.1x coherence lift over hand-tuned baselines, as reported. A December 2026 study summarised by whitecircle.com adds the matching caution for our setting: single-run keep/discard rules cannot separate noise from progress — precisely why engine work uses SPRT rather than agent judgement on one match.
Applicability: if Machete uses agents to prioritise the experiment queue, the failure-mode list (especially metric fixation and memory decay) is a design checklist; the remedy is structural — agents propose, SPRT disposes.
Cost/risk: MEDIUM — process change, no engine change.

Earlier work, labelled as such: Stockfish's Fishtest documentation describes its production SPSA variant (per-axis normalised parameter space giving diagonal quasi-Newton steps, parallel out-of-order updates) — current practice, not a 2026 publication, and still the method to beat.

VERDICT: WATCH — nothing in-window shows BO or learned surrogates beating well-run SPSA + pentanomial SPRT on engine Elo; trial TuneX-style TPE and importance screening as cheap queue-prioritisers, but keep SPSA/SPRT as the promotion standard.

### Lane: ml-auxiliary

# Auxiliary prediction tasks for evaluation learning — Jul–Dec 2026

Headline: almost nothing in-window reports measured Elo gains from auxiliary heads in an alpha-beta + NNUE engine. The one direct NNUE experiment is a near-miss; positive evidence is from adjacent model classes.

## 1. Typhoon NNUE probes (material_probe / score_probe)
- What: Scott Gasch's Typhoon engine, NNUE trainer changelog in its git repo, Oct 2026. https://git.acknak.org/cgit/typhoon.git/tree/nnue/nnue_model.py
- Core idea: small linear heads on the shared HalfKAv2_hm accumulator, trained jointly with the sigmoid-WDL loss and dropped before export — first predicting raw material balance (after a measured failure: WDL-only nets were "magnitude-blind," unable to distinguish a lost pawn from a lost queen), then Stockfish's score.
- Evidence: a controlled comparison (500k positions, ~15 epochs) found the score head gave only a small improvement in the main output's tracking of real scores at losing extremes; compression persisted in both arms. No Elo published. Cause identified by the author: probe gradient reaches only the shared accumulator, never the exported fc1/fc2/fc3 path, so nothing forces the deployed path to widen its range. Both probes were abandoned for a direct unsaturated MSE term on the raw output, MSE(raw, clipped_score), alongside the WDL loss — no auxiliary head at all.
- Applicability: the lane's most transferable result. If Machete's trainer uses a saturating WDL-only loss, add the unsaturated raw-score term on the exported output: trainer-only, zero inference cost. Do not add accumulator-side probes expecting the exported path to follow.
- Cost/risk: LOW for the direct loss term; probe heads are a measured dead end at small scale.

## 2. Representation-Aligned Auxiliary Supervision (Kim et al.)
- What: Kim, Sheng, Hebbar, Xu et al., arXiv:2610.04098, 2 Oct 2026 (v2 24 Oct); NeurIPS 2026 LP4FM workshop. https://arxiv.org/abs/2610.04098
- Core idea: jointly train a language model on optimal-move prediction plus environment-derived auxiliary tasks — surface, static-state, and dynamics tasks (next-state prediction, legal-move identification).
- Evidence: auxiliary supervision consistently improved optimal-move prediction over target-only training at identical target data; dynamics tasks gave the largest gains, "competitive with substantially increasing the amount of target-task data." No Elo; testbed is LLM move prediction, not an engine evaluator.
- Applicability: supports prioritising dynamics-style signals (next position, move consequences) over static ones (material counts) if Machete adds auxiliary targets — consistent with item 1, where the static head was discarded first. Transfer to NNUE is unproven.
- Cost/risk: MEDIUM — new label generation; effect unproven at engine scale.

## 3. Continuation training in "Learning the Next Best Move with Visual Diffusion Models"
- What: Razlighi et al., arXiv:2611.30879, 23 Nov 2026 (unreviewed preprint). https://www.alphaxiv.org/abs/2611.30879
- Core idea: train on full solution lines (future states and opponent replies), not just the first move, although only the first move is used at inference time.
- Evidence: at identical 400,000 puzzles and budget, full-line training scored 24.6% first-move accuracy vs 21.4% for first-move-only; on 1,001 held-out sacrifice puzzles the video model reached 47.9% next-move accuracy vs 16.4% for a nearest-neighbour baseline. No Elo; puzzle accuracy only; the effect did not replicate in their Connect Four control.
- Applicability: the closest in-window evidence that PV/future-state supervision improves the immediate decision. For Machete it maps to PV-outcome or post-search-position targets as auxiliary data — a pipeline change only — with unknown effect size at NNUE scale.
- Cost/risk: MEDIUM — requires storing PVs during H200 data generation.

## 4. Multi-teacher distillation with Jev (Sadoun, Sharif, Banad)
- What: "From Probabilities to Decisions: Search and Multi-Teacher Distillation with Jev," arXiv:2610.09188, 6 Oct 2026. https://arxiv.science/abs/2610.09188
- Core idea: distil pairwise position judgments into a compact evaluator cheap enough to run at every position inside Stockfish search; study how to split a fixed labelling budget between two teachers (Jev, Qwen3-32B).
- Evidence: averaging both teachers' labels beat spending the whole budget on Qwen alone by 9.6 Elo (95% interval 4.3 to 14.9), replicating on fresh openings; a second label from the same judge was no substitute. The resulting bot exceeded 2200 Lichess bullet.
- Applicability: not an auxiliary task, but relevant to Machete's label pipeline: with multiple label sources (own search plus a Leela-style net), blending teachers beats doubling down on one, at equal budget.
- Cost/risk: LOW–MEDIUM — pipeline change only; needs a second teacher worth blending.

## 5. Negative/contextual evidence: Stockfish 19
- What: Stockfish 19 release announcement, stockfishchess.org, 2026. https://stockfishchess.org/blog/2026/stockfish-19/
- Core idea: the reference NNUE programme gained "up to 44 Elo" over Stockfish 18 via SFNNv16, Quantization-Aware Training, pawn-pair features added, redundant threat features removed, the secondary small net retired, and hundreds of billions of positions rescored with a strong Leela net. No auxiliary heads mentioned.
- Applicability: the world's strongest programme still invests in input features and label quality, not auxiliary output tasks — weak but real evidence about where the marginal Elo sits.
- Cost/risk: n/a (context).

## Earlier work (outside the window, labelled)
RePAIR (Koller, Fürnkranz, Bertram, arXiv:2606.11860, June 2026, IEEE CoG 2026) learns representations by predicting masked future positions in latent space (JEPA-style); it reports concept clustering, no playing-strength results, and no in-window follow-up. Lc0's moves-left head remains the canonical production auxiliary head, with no new in-window results.

## Verdict
WATCH — in-window evidence does not justify auxiliary heads in the rebuild; the one cheap exception is Typhoon's replacement (an unsaturated raw-score loss term on the exported output), worth A/B testing, while dynamics/PV-style targets stay on the watch list pending any engine-scale Elo result.

### Lane: ml-benchmarks

# New chess ML benchmarks, datasets and competitions, H2 2026

Headline: the engine-relevant action was not papers but (a) one championship result that resets the target, and (b) a December wave of large, openly licensed NNUE self-play corpora on Hugging Face. arXiv benchmark output was almost entirely LLM-facing. No new engine tactical suite (STS/WAC successor) appeared in-window; searches found only the older 325-position ShashChess suite and 2025's CCET.

## 1. CCC 26 Rapid final — Torch beats Stockfish (Chess.com, 18–27 Dec 2026)
The Computer Chess Championship 26 rapid final: 500 games at 10+3, paired openings (colours swapped per pair). Torch won 257.5–242.5 (119 wins to 104, 277 draws), ending Stockfish's CCC reign dating to April 2020. All 223 decisive games were won by White; Torch won 28 opening pairs to Stockfish's 13. Chess.com reports Torch ran at 201M positions/sec vs Stockfish's 222M (10% fewer) yet spotted forced mate about five moves sooner on average and mate-first in 33 of 39 mate games. Independent lists stay near-tied: CCRL 40/15 (24 Dec 2026) has Stockfish 19 first at 3649, Torch v4d seventh at 3639; COPE blitz had them 3886 vs 3885. In the CCC 26 Bullet final (Sept 2026) Stockfish won 547.5–452.5, so the edge is time-control dependent. Link: https://www.chess.com/news/view/torch-wins-computer-chess-championship-over-stockfish
Applicability: this is the de facto 2027 championship benchmark format — long paired-opening matches at rapid, decided by pair outcomes and White conversion, not raw NPS. Machete's farm should replicate the protocol (paired books, pair-score tracking) and treat eval quality per node, not node rate, as the metric. Torch also claims training on "tens of billions of games and trillions of positions" — a scale marker, not a recipe.
Cost/risk: LOW to adopt the protocol; no engine change needed.

## 2. Open NNUE self-play datasets (Hugging Face, December 2026)
- Incipit data (adamtwiss, 29 Dec 2026, CC BY 4.0): ~83.8 billion scored positions from ~700M self-play games of the Incipit engine, viriformat, bootstrapped from a handcrafted material+mobility eval with no other engine's data. https://huggingface.co/datasets/adamtwiss/incipit-data
- Tsuyoi self-play data (GemOfLife, 11 Dec 2026, CC BY 4.0): 5.42B positions, 174 GB, bullet (bulletformat) files per generation (gen18–gen23 plus blends), every position labelled with search score and game result, including a 20M-position held-out validation slice. https://huggingface.co/datasets/GemOfLife/tsuyoi-selfplay-data
- HydraY (ThomasGhione, 23 Dec 2026): 23,000,122,862 positions in bulletformat with published generation recipe (8,000 nodes/move, quiet-best-move and |cp|<=3000 filters, Syzygy 5-man adjudication, 1-in-8 games seeded from 3–6-man endgames) and explicit 20M holdouts per pool; includes threat-input-labelled data generated from 17 Nov 2026. https://huggingface.co/datasets/ThomasGhione/hydray
- brtzsnr/chess-positions (27 Dec 2026): small curated kreisx self-play set, 3,487,824 train / 202,188 validation positions with search scores, results and a quiet mask — a ready-made clean train/val split. https://huggingface.co/datasets/brtzsnr/chess-positions
Applicability: directly usable. Machete's trainer would need a bulletformat/viriformat importer (both are simple fixed-record formats) and a score-scale normalisation step (each corpus uses its own eval unit; HydraY documents its x1.00527 / x0.771892 factors). These corpora let a small team bootstrap or augment self-play data at H200 scale without generating billions of positions first, and their generation-labelled structure (Tsuyoi) and holdouts (HydraY, Tsuyoi) are templates for Machete's own data pipeline. One caution from the related adamtwiss/t91-binpacks-filtered release (data Jan–May 2026): its matched-control experiment found Stockfish-style filtering made T91 nets weaker, not stronger — filtering recipes should be A/B-tested, not copied.
Cost/risk: LOW–MEDIUM. Download and conversion are cheap; the risk is label-distribution mismatch with Machete's own search, mitigated by fine-tuning rather than training from scratch on foreign data.

## 3. Epoch AI Chess Puzzles v2 (14 Oct 2026)
What: 100 procedurally generated positions, each with a single best move verified by Stockfish; models answer from FEN, scored by exact match. V2 replaced the LLM judge with deterministic exact-match grading and re-ran all models; scores are not comparable with v1. Frontier accuracy climbed steeply through the window (GPT-5.6 Sol 68% in July to GPT-Ada 92% on 21 Dec 2026, per Epoch's published record table); two 2400/2035-rated humans scored 75% on a harder 20-puzzle sample. https://epoch.ai/benchmarks/chess-puzzles
Applicability: it measures LLM move-finding, not engine strength — but its generator (random opening plies, Elo-throttled Stockfish play, keep only unique-best-move positions) is a proven recipe for a contamination-free tactical regression suite. Machete could generate a private, much larger suite the same way for search regression testing. Cost/risk: LOW.

## 4. LLM-facing benchmarks (in-window, low engine relevance)
- Benchmarking Prompt Optimization of LLMs With Chess (Lesort et al., arXiv:2610.00416, 30 Sep 2026): 1,118 Lichess puzzles as a renewable, contamination-resistant APO benchmark; best model (Gemini 3.5 Flash as meta-model) solves ~55%; full study ~$800. https://arxiv.org/abs/2610.00416
- Chess-World-Model (Walker & Lyons, arXiv:2605.30100; v1 May 2026, v2 31 Oct 2026, NeurIPS 2026 Evaluations & Datasets): exact board-state tracking from move sequences over 10M Lichess games; recurrent architectures (Mamba-3, Gated DeltaNet) beat Transformers at 3–8M parameters. Interesting only if Machete ever experiments with sequence-model state tracking. https://arxiv.org/abs/2605.30100
- Kaggle Game Arena Chess Suite v2 / Chess Leaderboard (evaluated 21 Dec 2026, 48 LLM models, Bradley–Terry ratings) and ChessDS comparison-scores-2026-12 (14 Dec 2026; move and outcome prediction scored on 1,850,351 positions from held-out 2400+ classical games): both measure LLM or human-move prediction, not engine play. No hard numbers from these transfer to NNUE training.

## Verdict
ADOPT-CANDIDATE — adopt the December open self-play corpora (HydraY/Tsuyoi/Incipit) as bootstrap and A/B data for the trainer, and the CCC paired-opening protocol as the farm's championship benchmark; the H2 2026 LLM benchmarks are SKIP for engine purposes.

### Lane: ml-book-learning

# Learned opening books and repertoires — Jul–Dec 2026

Headline finding: this lane was quiet. Nothing in the window reports a machine-learned opening book or repertoire method with a measured Elo gain for engine play. What appeared: one ML paper on how move-prediction models behave when memorised theory runs out, one structural analysis of opening space usable for book-exit selection, two small engine releases shipping self-learned books with candidly weak numbers, and commercial human-prep tooling going agentic. The strongest signal is a rules trend, covered at the end.

## 1. Out of Book: Predicting Human Chess Moves When Opening Theory Disappears
Maria Rigaki & Sebastian Garcia (CTU Prague), arXiv:2612.07598, 4 Dec 2026. https://arxiv.org/abs/2612.07598
The authors test whether move-prediction models generalise beyond memorised openings by comparing the same Lichess players in standard chess and Chess960. Maia-3's perplexity is 1.6–1.9x higher in Chess960, and larger models predict standard chess better but Chess960 worse, with the reversal concentrated in the first 10 plies; yet larger models adapt faster — the largest, fine-tuned on 256 Chess960 games, beats the smallest fine-tuned on 65,536 games. No Elo numbers; the metrics are perplexity and move-matching on held-out sets the paper introduces.
Applicability: indirect but real. If Machete uses a learned policy prior (book-exit scoring, root ordering, opponent model), this is evidence such priors encode memorised theory and degrade exactly where a book ends — so book exits should be chosen and tested by search, not prior confidence. Cost/risk: low — it changes how we validate, not what we build.

## 2. Slow structures, fast degrees of freedom, and the morphology of chess openings
Marc Barthelemy & Manlio De Domenico, arXiv:2611.09710, 6 Nov 2026. https://arxiv.org/abs/2611.09710v1
From 3,810 named variations, 1,749 reach 10 plies, giving 619 positions and 435 joint pawn structures. A network over White pawn structures (edges = one pawn move or capture) puts 139 of 149 observed structures in one connected component with eight communities matching familiar pawn formations. No strength numbers are published.
Applicability: a cheap, principled way to diversify a test/repertoire book — select book exits to cover distinct pawn-structure communities rather than ECO codes, so a small book samples genuinely different middlegames. This is an offline data-pipeline change only (cluster candidate exits, sample across clusters). Cost/risk: low.

## 3. Simorgh (self-explaining engine, learned book)
never-loser/simorgh, listed on OpenDeer 9 Dec 2026. https://opendeer.net/en/repo/never-loser/simorgh
A C++17 UCI engine whose finished games are folded back into an opening book: a move needs a minimum number of sightings and is scored by a Wilson lower bound, and the book declines positions where every known move scores badly. The README reports the book at +6.9 Elo over 100 games and states plainly this is "not yet a measurable improvement."
Applicability: this is the classic self-play book-learning loop (results-weighted statistics, confidence-bounded selection) in miniature, and it is the only in-window artefact that implements one end-to-end. For Machete it would be a small offline tool over farm self-play PGNs, not an engine change. Cost/risk: low to build, high risk of fooling ourselves — at top-engine draw rates, book statistics need tens of thousands of games to move beyond noise, as the author's own caveat shows.

## 4. Revolution 6.70-261226 (BrainLearn experience as book)
Jorge Ruiz Centelles, Stockfish derivative, released 26 Dec 2026. https://raw.githubusercontent.com/jordiqui/revolution/main/README.md
Integrates BrainLearn persistent learning: an experience.exp file of scored positions, loadable as an opening book (Experience Book option) with a Q-learning mode for self-play, alongside BIN/CTG books with priority BIN -> CTG -> live book. No Elo or match numbers are published for the learning features in this release.
Applicability: proof the experience-file-as-book pattern is still actively shipped, but it is a Stockfish fork's feature, not new research, and nothing measured in-window shows it gains at championship level. Cost/risk: medium (a persistent-learning subsystem in the engine), benefit unproven.

## 5. ChessBase 27 — agentic repertoire and opponent prep
ChessBase, released 16–17 Nov 2026. https://en.chessbase.com/post/chessbase-27-all-new-functions
"Ask ChessBase" (LLM agent over engine, LiveBook and a ~2,000-entry opening catalog) builds annotated repertoires and prepares against a specific opponent; "Practical Engine Moves" flags near-equal moves that leave the opponent only one satisfactory reply; the ichess tree draws on 8+ billion Lichess games. No Elo or controlled measurements are published; this is human-facing commercial software.
Applicability: opponent-specific prep (mine a known opponent's games, target lines where they have one reply) is what a championship team does by hand; an LLM-agent wrapper over our farm and databases could cut that labour before a known-field event. It does not change the engine. Cost/risk: low as tooling.

## Earlier work that frames the lane (pre-window, labelled)
Maia-3 / Chessformer (ICLR 2026; released 24 May 2026, arXiv:2605.19091): 57.1% human move-matching at 79M parameters, and Chessformer reportedly raised Leela's strength by over 100 Elo in its configurations — the nearest measured learned-policy result, but May 2026, outside the window. The WCCC 2026 report (event 25–26 June 2026, Maastricht) records the first WCCC where predefined imbalanced opening positions were used throughout the regular rounds, explicitly reducing the book author's role; the December 2026 Chess.com CCC final likewise used organiser-set unbalanced 8-move openings (Torch beat Stockfish 257.5–242.5 over 500 games at 10+3).

## Verdict
WATCH — nothing in-window offers a measured book-learning gain worth engine changes; spend only on the cheap parts (pawn-structure-diverse test books, confidence-bounded self-play book statistics offline), because championship formats are shifting toward organiser-set openings, which caps the Elo value of a proprietary book.


### Lane: ml-conditional-compute

# Sparse and conditional compute in evaluators — Jul–Dec 2026

Framing: almost nothing in this window is chess-specific; the one directly applicable item is an engine release, not a paper. The general ML lane is GPU/LLM work whose economics (large batches, tensor cores) do not transfer to batch-1 CPU SIMD evaluation. Two in-window results are valuable mainly as warnings.

## 1. Zangdar 8 — block-sparse NNUE first layer (the on-lane item)
- What: Zangdar 8 release notes, published 11 Dec 2026, covering Jul–Dec 2026 development. http://chessengines.blogspot.com/2026/12/zangdar-8-new-version-chess-engine.html
- Idea: The int8 first layer of its multi-layer NNUE ((768×16kb → 1024)×2 → 16 → 32 → 1, eight output buckets) is computed on non-zero blocks only. Neurons are reordered by co-activation so more blocks are entirely zero and skippable; non-zero blocks are found with popcount; the accumulator refreshes in a single pass. Input-dependent compute inside a production NNUE: sparse-accumulator positions cost less than dense ones.
- Evidence (SPRT-validated, normalized Elo, 8+0.08 or 10+0.1 unless noted): accumulator widened to 768 gave +8.1 nElo STC / +12.9 LTC; 1024 neurons +12.3 nElo; a from-scratch net on 15.8B positions +7.5 nElo; vectorising hidden layers in the SSE4.1 build gave ×2.2 NPS. CCRL blitz estimate 3723 (v8) vs 3666 (v7) from 5,000-game gauntlets. No isolated nElo figure is published for the block-skip itself; it is bundled into the release's speed work.
- Applicability: Directly portable. Machete's quantised, clipped activations leave whole accumulator blocks at zero, especially in quiet and endgame positions. Inference-only in Mach: reorder FT output neurons by measured co-activation over a position corpus (a trainer-side export step), then skip all-zero blocks in the first hidden-layer matvec via a popcount block mask. No change to search, data or topology; block size must map to our AVX-512 VNNI tiles.
- Cost/risk: LOW–MEDIUM. Days of inference work plus an export permutation. Risk: at championship time controls eval is a smaller share of node cost than at blitz, shrinking the gain — measure NPS and SPRT at the target clock, per our clock law.

## 2. Park et al. — intra-expert activation sparsity (v1 May 2026, earlier; v2 30 Nov 2026, in window)
- What: Park, Kim, Gu, Stoica, Cheung (UC Berkeley / AMD), arXiv:2605.08575. https://arxiv.org/abs/2605.08575
- Idea: Inside already-sparse MoE layers, up to 90% of neurons in an activated expert are near-zero for a given input and can be skipped with no retraining, using threshold tables and a fused sparse kernel in vLLM.
- Evidence: 56–90% activation sparsity retaining ~95% accuracy across eight MoE models (1B–400B); up to 2.5× MoE-layer and 1.2× end-to-end speedup (v2: 2.3×/1.37×). The win is batch-dependent: on an H200 at 4 requests/s, median time-per-token fell 11.8→8.3 ms; at 1 request/s it rose 6.8→7.3 ms — selection overhead eats the gain at batch 1.
- Applicability: Theoretical backing for item 1 — trained nets produce mostly-dead activations — and its caution: sparsity pays only when the skip is cheaper than the compute. A NNUE's "batch" is one position, so granularity must be coarse (whole SIMD blocks), never per-neuron. Cost/risk: LOW as evidence; already counted in item 1.

## 3. WIDE — token-level dynamic width pruning (30 Jul 2026)
- What: Hu, Wu, Yin, Han, Ma, Shen, arXiv:2607.28418. https://arxiv.org/abs/2607.28418
- Idea/evidence: Each token selects attention-head groups and FFN channel groups via lightweight routers, co-designed with GPU kernels. At 50% target sparsity: +20.26 average zero-shot accuracy points over the strongest dynamic-depth baseline; 1.68× prefill / 1.55× decode speedups (Llama-3.1-8B, 3.2-3B).
- Applicability: Weak for us. The wins need GPU kernels and per-token batching; a NNUE hidden layer is evaluated once per node, so a router costs about as much as the layer it gates. Only the co-design principle transfers: dynamic compute the instruction set cannot execute densely is worthless. Cost/risk: HIGH if attempted in the evaluator; no chess evidence exists.

## 4. Laroche & Miccini — "Does per-frame early exit pay?" (Sep 2026) — the warning
- What: arXiv:2609.29867, a compute-matched study of dynamic depth for on-device speech enhancement. https://arxiv.org/pdf/2609.29867
- Idea/evidence: One model trained with supervised exits at every depth plus monotonicity fine-tuning yields a static family beating from-scratch training (+0.11 PESQ at equal compute; best quality at 30% less compute) — but the dynamic early-exit policy itself sits on the same latency–quality frontier as the static models, not beyond it. Policy overhead was small (26 µs/frame).
- Applicability: The strongest in-window evidence against an eval cascade in Machete ("cheap net first, escalate when uncertain"). Compute-matched, routing bought nothing over the right fixed size — and alpha-beta already allocates compute adaptively: hard positions get depth, easy ones get pruned. Koyuncu's ICML 2026 theory paper (PMLR 306, "Theoretical Guarantees for One-Shot Magnitude Pruning and Compute-Adaptive Early Exit") proves early-exit error decays as a power of the compute gap, but offers no empirical result contradicting Laroche. Cost/risk: MEDIUM to test, likely negative; deprioritise.

## 5. Context: where the frontier moved
Stockfish 19 (5 Sep 2026, per Edgepedia) shipped SFNNv16 with quantization-aware training, at 3650 on CCRL 40/15 in Oct 2026 — the leader's in-window eval advance was QAT, not conditional compute. Machete already has one static form of input-dependent compute (piece-count output buckets); nothing in-window supports replacing that with learned routing.

## Verdict
ADOPT-CANDIDATE — adopt Zangdar-style block-sparse first-layer inference with co-activation neuron reordering (proven in a production NNUE, inference-only, low risk), and skip early-exit cascades and dynamic width, which in-window compute-matched evidence does not support for batch-1 evaluators.

### Lane: ml-continual

# Continual learning in self-play loops — Jul–Dec 2026

Honest headline: no chess-specific continual-learning paper with Elo results appeared in the window. What did appear is strong game-domain self-play evidence, two NNUE/engine data points, and a NeurIPS 2026 continual-RL cluster whose replay results transfer to a generational pipeline like ours.

**1. SpireZero — what an RL agent relearns when its world is patched.** Wang et al., arXiv:2611.37737, 27 Nov 2026. https://arxiv.org/abs/2611.37737
A small self-play agent learning Slay the Spire 2 is tracked across real game patches (documented, revertible rule edits). Evidence: 73% win rate at the highest difficulty, matching a more heavily engineered agent; small learning steps kept it improving over billions of decisions "without loss of plasticity"; a one-card patch was repaired within hours with no loss of earlier skill, a 40-card patch only slowly. Applicability: the closest published analogue to our generational loop — each new Machete net trains into a "patched world" of new search behaviour and data distribution. It argues for small-step fine-tuning between generations over full retrains, plus a regression suite measuring retention per position class, not just headline Elo. Cost/risk: LOW.

**2. Self-play drift in a live game.** "Self-play duelling agents trained inside a live Hytale server," fowdar.dev; work 14–24 Oct 2026, measurements to 25 Nov 2026. https://fowdar.dev/hytale-rl/
Plain self-play cycled: by update 8,666 the agent lost 30–70 to its own checkpoint from update 4,251 while its pool rating stayed flat. Fixes: roll back to the best checkpoint, pin it permanently in the pool, add AlphaStar-style exploiters (57 freezes, only 4 on win rate). A plateau unmoved by wider or deeper networks moved when the learning-rate schedule, rollout size and remembered-opponent set changed (0.74 win rate vs the plateau checkpoint, 95% CI 0.65–0.82). Applicability: data from the latest net alone can silently forget lines nobody punishes while internal metrics look flat; pin past-net anchors and a fixed reference set in every generation's gate. Cost/risk: LOW for anchors; MEDIUM for exploiters.

**3. Kaggle self-play synthesis and the Pokémon TCG AI Battle.** Hiep Tran, "Self-play, leagues and opponent pools," 9 Dec 2026, https://halleywiki.com/blog/machine-learning/learn-from-kaggle/game-agents-self-play-leagues-and-opponent-pools/ ; competition Jun–Sep 2026.
Across 30 documented self-play teams in eight competitions, five tools recurred: frozen checkpoint pools (20/30), sampling opponents by how often they still win (9), a KL anchor to a past model (11), leagues (6), and a champion gate (5). A pool or anchor appeared in every RL winner; two teams measured a full league and dropped it. In Pokémon TCG (6,807 teams; all eight $30,000 Strategy winners used self-play RL), one published scheme weights opponents w = 0.15 + (1 − winrate)² and retires opponents beaten 76% of the time, on one RTX 4090. Applicability: our "opponents" are the past nets and data slices the new net trains and is tested against; PFSP weighting maps to prioritising positions the current net still mishandles, and the champion gate is an SPRT promotion rule. Cost/risk: LOW–MEDIUM; skip the full league.

**4. PFSP in competitive multi-agent RL.** AgilePE, arXiv:2608.14135 (Aug 2026); Gavin et al., arXiv:2607.05939 (7 Jul 2026). Both report naive self-play collapsing or oscillating and prioritized fictitious self-play — sampling frozen past policies by how hard they still are — preventing it. No Elo-style numbers were published in the sources read. Applicability: corroboration for item 3. Cost/risk: LOW.

**5. Generational NNUE data mixing — Onslaught.** Kai Chung, "Zero-Bootstrapping a NNUE from Scratch," 29 Jul 2026. https://kaichung.dev/blog/posts/zero-bootstrap-nnue.html
An engine NNUE built generation by generation from a random net. Generation 4 gained only about 10–15 Elo over generation 3; generation 5 trained on 1.5 billion positions — 1 billion from generation 4 plus 500 million retained from generation 3 — and gained over 200 Elo over generation 4 (author's SPRT figures; early numbers flagged as rough). Applicability: the most transferable data point in the window — retaining a substantial slice of the previous generation's data is a cheap anti-forgetting measure for our trainer, and the stalled generation 4 shows generational gains are not automatic. Cost/risk: LOW.

**6. NeurIPS 2026 continual-RL replay cluster.** ARROW (poster published 29 Sep 2026, https://neurips.cc/virtual/2026/loc/sydney/poster/156771) extends DreamerV3 with short-term plus diversity-preserving long-term buffers, reporting substantially less forgetting than same-size FIFO replay on Atari. HERD (25 Sep 2026, https://neurips.cc/virtual/2026/loc/paris/poster/150468) adds quality-stratified "elite" replay reweighting, reporting consistent outperformance on Continual World, Continual Bench and DM Control; no hard numbers in the abstracts read. Applicability: a stratified long-term position reservoir (by game phase, material, opening family) no generation may drop, plus quality weighting of old data. Cost/risk: LOW for the reservoir; MEDIUM for elite reweighting.

**7. Incumbent practice — Stockfish 19.** Stockfish team, 2026 release announcement, https://stockfishchess.org/blog/2026/stockfish-19/
Up to +44 Elo over Stockfish 18 in the team's tests; training applied Quantization-Aware Training to "hundreds of billions of training positions, all of which have been consistently rescored using a strong Leela net." The lesson: the leader fights generational drift by rescoring the whole corpus with one consistent teacher each cycle, removing label-distribution shift rather than patching it afterwards. For Machete, that argues for a smaller, fully rescored corpus over a larger stale one. Cost/risk: MEDIUM.

Verdict: ADOPT-CANDIDATE — generational data mixing, pinned-anchor regression gates and a stratified never-dropped position reservoir are cheap, multiply corroborated in-window, and attack exactly the failure mode (silent generational forgetting under flat internal metrics) a self-play NNUE rebuild will meet first.

### Lane: ml-curriculum

# Curriculum learning & automatic task/opening generation — Jul–Dec 2026

Headline finding: one directly chess-specific, high-value paper (adversarial position discovery + repair); strong in-window evidence that generational self-play with randomised starts works as an automatic curriculum; and one transferable mechanism (learnability-prioritised replay) validated at scale elsewhere. No paper on automatic *unbalanced-opening* (UHO-style) generation appeared in the window; searches returned only pre-2026 practice and hobbyist book-building.

## 1. Discovery of Adversarial Endgame Chess Positions (AS-LE)
- Rosenthal, Shreekumar, Song, Muller, Lei, Celik; arXiv:2612.31237, 18 Dec 2026 (extended version of a KDD 2027 paper). https://arxiv.org/abs/2612.31237
- Idea: use endgame tablebases as ground truth to find positions where an engine's chosen move changes the game-theoretic outcome. Such errors form dense local clusters. AS-LE (Adversarial Search via Local Exploration) alternates global sampling with local exploration around known errors, then closes the loop: fine-tune the victim's eval net on the discoveries.
- Evidence (as reported): near a known Stockfish error, another adversarial position is 13x–46x more likely than base rate; AS-LE finds 1.65x–4.1x more unique adversarial positions than the strongest adapted baselines; no tablebase is required — a proxy oracle from the target engine's own per-move WDL labels at a larger search budget "retains most true errors at usable precision" (a secondary summary reports 75–80% retention at 66–77% precision); fine-tuning Winter's net on AS-LE discoveries cut its blunder rate on held-out discoveries from 100% to 43.7%, and AS-LE then found 16–26% fewer positions against the repaired engine, at no measurable cost in playing strength. Errors transfer between Winter and Floyd but not from Stockfish.
- Applicability to Machete: a data-pipeline addition, not an engine change. Add a farm audit stage: mine positions where Machete's move flips the tablebase outcome, cluster-expand around hits, fine-tune the NNUE on the mined set mixed with ordinary replay positions. The proxy-oracle result matters more: it lets us mine middlegame positions where a big-budget search disagrees with the move played at championship budget, no TB needed. The trainer needs a small-set fine-tune mode.
- Cost/risk: LOW–MEDIUM. Mining is farm CPU plus existing TBs; risk is overfitting to rare endgames, mitigated by verifying with normal SPRT testing, as the paper did.

## 2. Generational self-play as automatic curriculum — Lozza "zero" and Incipit
- Lozza zero-data, op12no2, Hugging Face; experiment 17 Nov – 17 Dec 2026. https://huggingface.co/datasets/op12no2/lozza-zero-data
- Incipit self-play data, adamtwiss; ~83.8B scored positions from ~700M games, released 29 Dec 2026. https://huggingface.co/datasets/adamtwiss/incipit-data
- Idea: no hand-designed curriculum. Start from a random (Lozza) or handcrafted-eval (Incipit) net; each generation self-plays from randomised starts (Lozza: a noob_4moves.epd position plus 4–5 random plies; Incipit: 9 random plies or DFRC starts), trains the next net on pooled generations, and difficulty rises automatically with the net.
- Evidence: Lozza produced 1,024,261,208 positions over nine generations (data doubling most generations; 5,000 soft nodes/move; (768→256)x2 nets, bullet trainer). As reported, a net trained on this data alone is level with the net shipped in Lozza 11.0 at the same size, ahead with output buckets, and more than 100 Elo ahead when made wider. Incipit publishes no Elo claim; it documents the same recipe at far larger scale, 15,000 fixed nodes/move.
- Applicability: validates the rebuild's cheapest curriculum — generation-stamped self-play with randomised/DFRC starts instead of a curated opening book, earlier generations pooled against forgetting. Version data by generating-net identity, as both do, and treat the start distribution (book / random plies / DFRC mix) as a tunable knob. Trainer-side only.
- Cost/risk: LOW — the incumbent NNUE workflow with disciplined bookkeeping; the only cost is datagen compute.

## 3. Prioritised level replay inside batched self-play — CL4AD
- Koprulu et al. (UT Austin / Bosch), "Scaling Curriculum Learning For Autonomous Driving", arXiv:2608.22549, 23 Aug 2026, under review at NeurIPS 2026. https://arxiv.org/abs/2608.22549
- Idea: integrate unsupervised environment design into a batched GPU self-play simulator: a scheduler samples training scenarios by regret/learnability-style utilities (a success-rate-based "Learnability-Hard" score, plus a realism term) instead of uniformly, reserving budget for unseen scenarios.
- Evidence: in GPUDrive, curriculum sampling reached 99% success one billion steps earlier than domain randomisation, cut wall-clock by 77%, and improved sample efficiency by 67% under a limited-compute ablation.
- Applicability: driving, not chess, but the mechanism ports to datagen: keep a pool of start positions, score each by the current net's learnability (outcome variance across repeated self-play games, or |search score − net eval| disagreement), sample starts proportionally with a staleness/uniform floor. This is PLR (Jiang et al., 2021, earlier work) inside a large batched self-play loop — the shape of our H200 datagen.
- Cost/risk: MEDIUM. Needs per-start outcome tracking in the harness and a mandatory uniform-exploration reserve against PLR's known distribution-collapse pathology.

## 4. Brief mentions
- SPADE (Liu et al., arXiv, 19 Aug 2026): an LLM alternately designs executable game environments and trains on them, steered by a hint-based regret signal; games-domain gains over base rose +5.2 (4B) to +8.1 (30B) points vs ~+1.2 for fixed environments. Confirms regret-guided *generation* beats fixed task sets, but the generator is an LLM writing Python games — no chess transfer.
- Beyond Search-Imitation: Prior-Directed Exploration for Searchless Chess (Miłosz, Duch, Grabowski; arXiv:2608.27757, Aug 2026): self-play RL fine-tuning of Lc0's Chessformer with an entropy-adaptive sampling temperature set by the value head's outcome uncertainty; puzzle accuracy 93.9%→94.9%, mate-in-four 77%→81% in ~2,000 steps. Searchless, not our architecture, but uncertainty-adaptive sampling is the same learnability signal as item 3, available free from our WDL outputs in datagen.

## Verdict
ADOPT-CANDIDATE — adopt the AS-LE audit-and-repair mining loop and learnability-prioritised start-position sampling in the datagen pipeline; both are trainer/harness changes with in-window measured payoffs, and neither touches the search.

### Lane: ml-data-efficiency

# Data and sample efficiency for game learning — Jul–Dec 2026

Honest headline: no paper in the window demonstrated a large, measured data-efficiency Elo gain for chess NNUE. What appeared is strong pipeline practice from engine projects (Stockfish, two small open-source engines), plus transferable principles from adjacent ML.

## 1. Stockfish 19: Quantization-Aware Training and full-corpus rescoring
- What: Stockfish 19, Stockfish team, 5 September 2026. https://stockfishchess.org/blog/2026/stockfish-19/
- Idea: SFNNv16 was trained with Quantization-Aware Training (QAT) — the trainer simulates quantisation so the deployed int net loses less accuracy — and "hundreds of billions of training positions" were "consistently rescored using a strong Leela net": label quality raised corpus-wide rather than the corpus enlarged.
- Evidence: Officially "an Elo gain of up to 44 points" over Stockfish 18, winning "more than three times as many game pairs as it loses". No per-technique breakdown was published.
- Applicability: Add QAT to Machete's trainer (fake-quantise weights in the forward pass in final training) — effective capacity at fixed inference cost. Rescoring's lesson applies at our scale: relabelling our existing pool with deeper search or a stronger teacher likely beats generating fresh positions per H200-hour.
- Cost/risk: Medium — interacts with our quantisation scheme; needs a farm A/B.

## 2. Luminex: disagreement oversampling and search-distribution sampling
- What: "Luminex training data", changcheng967/Luminex, dataset live on Hugging Face, counts as of 29 December 2026. https://huggingface.co/datasets/changcheng967/luminex-training-data
- Idea: The corpus is built from (a) "own-searches" — positions the engine's own search actually asks the net about, sampled from 60,000-node searches of its test games; (b) "own-steps" — one random quiet move off its own games; (c) oversampling of classes where "our network was farthest from Leela" (positions with >12 men taken with certainty) — disagreement mining against a teacher. Its luxpack format stores a position with provenance in ~10 bytes/row vs ~34 for binpack.
- Evidence: Corpus as of 29 Dec 2026: 137.2M own-steps, 92.0M own-searches, 9.1M own-games, 1.1M held-out. No Elo numbers published — a documented recipe, not a measured result.
- Applicability: Very high conceptually — training on the distribution the search actually visits, oversampling where our net disagrees most with a teacher/deeper search, is the active-learning loop our pipeline lacks. Log evaluated positions during farm self-play, score disagreement offline, bias the sampler, keep a uniform fraction against skew.
- Cost/risk: Low–medium. Pipeline work only.

## 3. Typhoon: deduplication accounting in an NNUE pipeline
- What: NNUE tooling commits, Scott Gasch's Typhoon engine, 16–22 December 2026. https://git.acknak.org/cgit/typhoon.git/commit/nnue?id=22c3657130a57df1ff5ac1a1ff6f0f316c80a39b
- Idea: A persistent dedup database owns every training game by source file; run records log games_in, games_duplicate, duplicate percentage and kept positions-per-game per source, so duplicate waste is measured, not assumed away.
- Evidence: In Typhoon's nnu5_v7 run the Stockfish-labelled source had 24.55% duplicate games vs 1.76% in its own self-play. No Elo figures published.
- Applicability: Direct — a quarter of a corpus being duplicates means a quarter of its labelling/training compute wasted. Add dedup counting (exact-game and canonical-position keys) before any large Machete training run.
- Cost/risk: Low. Bookkeeping only.

## 4. Synapse: filter audit before targeted data (designed, not yet run)
- What: GitHub issue "Synapse: targeted endgame and mating data for an Empyrean successor", coeusyk/chess-engine, 20 December 2026. https://github.com/coeusyk/chess-engine/issues/546
- Idea: An audit found the previous net's prep filters had dropped every mate-labelled position (51.5M), positions in check (25.1M) and positions whose best move is a capture (81.8M). The project now tests targeted enrichment at fixed architecture, with matched fine-tune controls, two seeds for a noise band, and frozen holdout validation sets.
- Evidence: None yet — a pre-registered plan that explicitly accepts "a measured null result". The audit numbers are the hard content.
- Applicability: The audit is immediately applicable: count what Machete's filters discard by material class and compare with positions occurring in play. Their controlled design is a template for our farm experiments.
- Cost/risk: Low for the audit; medium for acting on it (targeted data can skew general strength — hence their controls).

## 5. Sample-Efficient Self-Training and Self-Play for LLMs (transferable principle)
- What: Deep Shah, Nehal Kathrotia (Google), arXiv:2612.10086, 6 December 2026. https://arxiv.org/abs/2612.10086
- Idea/evidence: Decomposes self-training efficiency into task selection, rollout pruning, credit assignment and verification, tested on ~600 competition math/coding problems. Medium-difficulty items are near-optimal under variance-per-token curricula; easy items cost only 1.5–2.6x fewer tokens than mixed ones, so filtering mastered items saves less than counts suggest. LLM domain; no game results.
- Applicability: Prefer positions of intermediate difficulty (eval near the decision boundary, moderate teacher/student disagreement); do not expect large savings from dropping "easy" positions. Supports item 2's mining, with a difficulty band, not max-disagreement only.
- Cost/risk: Low as a heuristic; unproven in chess.

## 6. FPDou: efficiency from algorithm design (peripheral)
- What: "FPDou: Mastering DouDizhu with Fictitious Play", Hongming Zhang et al., arXiv:2612.39450, 23 December 2026. https://arxiv.org/abs/2612.39450
- Idea/evidence: Generalised weakened fictitious-play self-play with an alternating on/off-policy schedule "maximizing data efficiency"; a model 3x smaller, no handcrafted features, beat DouZero and PerfectDou and ranked first among 452 Botzone bots.
- Applicability: Low — imperfect-information card game; only the point that opponent-distribution design beats raw self-play volume transfers. Cost/risk: High; not recommended.

Borderline/earlier: "Active Learning with Low-Rank Structure for Data Selection" (Cohen-Addad et al., arXiv:2606.16045, June 2026, revised in-window) proves loss-preserving coresets of size O~(k + 1/eps^2) — theory only, no game experiments; a possible basis for coreset-selecting positions by accumulator embedding, untested near chess.

## Verdict
ADOPT-CANDIDATE — adopt the pipeline practices now (dedup accounting, filter audit, disagreement/difficulty-banded sampling of search-visited positions, QAT, relabel-before-regenerate): cheap, and they attack Machete's known waste directly; but with no measured in-window breakthrough, expect incremental, farm-verified gains, not a step change.

### Lane: ml-diffusion-planning

# Diffusion and generative models for planning and move generation — Jul–Dec 2026

Headline: no diffusion or flow-matching system in the window reported chess playing strength near engine level — no Elo against Stockfish-class opposition at any time control. What appeared: two chess-adjacent diffusion papers, general planning work in continuous control, and one mechanistic result explaining why diffusion planning gains may not transfer to adversarial games.

## 1. Conditional Generation of Creative Chess Puzzles with Diffusion Models
Selkee, Rissanen, Feng, Zahavy, Malmi, 29 Sep 2026, arXiv:2609.38577 — https://arxiv.org/abs/2609.38577v1
A masked (discrete) diffusion model generates chess *positions* conditioned on tactical theme and partial boards; an auxiliary simultaneous best-move task and DDPO-style RL fine-tuning push outputs toward unique-solution, on-theme puzzles. Open weights released. Evidence, as reported: auxiliary task improves solution uniqueness by 11.6% and theme-conditioning accuracy by 2.5%; RL increases yield of unique, theme-matching positions by 89.1%. No playing-strength or speed numbers published.
Applicability: a data-pipeline tool, not an engine component. Machete could generate targeted training/test positions (conversions, fortresses, zugzwang) where self-play data is thin, conditioned on theme/material — with search verification before NNUE use. Cost/risk: LOW–MEDIUM; cheap to train on an H200, risk is distribution drift polluting labels.

## 2. Learning the Next Best Move with Visual Diffusion Models
Razlighi, Mahdavi Amiri, Chrysanthou, Voynov, Cohen-Or (SFU, Cyprus/CYENS, Google DeepMind, Tel Aviv Univ.), Nov 2026, arXiv:2611.30879 — https://arxiv.org/html/2611.30879v1
Pretrained image/video diffusion models (Qwen-Image, Wan2.2-TI2V-5B, LoRA, rectified flow) are fine-tuned to *draw* the next best move on a board image — no symbolic board, no search; a video variant draws a whole continuation, replies included. Evidence: on 1,001 held-out Lichess sacrifice puzzles the video model finds the next best move 47.9% (57.3% with voting) vs 16.4% for nearest-neighbour recall; training on the full line vs first move only improved first-move accuracy, 24.6% vs 21.4%, on 400,000 puzzles. The authors state explicitly this is not a competitive chess player; no Elo published.
Applicability: runtime use is impossible — image generation is far too slow and inaccurate for championship controls. The transferable result: predicting the continuation improved the immediate decision, supporting a cheap trainer experiment — a PV-line auxiliary head for the NNUE. Cost/risk: HIGH as an engine component; LOW as that experiment.

## 3. ViDecide
Zhang et al., 19 Nov 2026, arXiv:2611.26389 — https://arxiv.org/abs/2611.26389
Video diffusion emits one causal state transition at a time with a learned stop decision, emphasising high-noise timesteps where decisions are made; Corrective Fine-tuning (CFT) maps failed decisions' noise onto the model's own successful continuations, avoiding policy-gradient RL. Evidence: 83.8% average strict success across abstract games, planning tasks and a new RoboTwin-Plan robot benchmark, vs 23.3% standard fine-tuning and 67.8% strongest prior method; per-benchmark models, rule verifiers in post-training.
Applicability: CFT is the portable idea — analogous to expert iteration in Machete's self-play pipeline: fine-tune on positions where search overturned the net's choice, toward the search-approved continuation. No diffusion machinery needed. Cost/risk: MEDIUM as stated; LOW as data curation.

## 4. Generative Trajectory Planning (GTP)
Balim, Du, Li (Harvard), NeurIPS 2026, arXiv:2610.18677, code https://github.com/haldunbalim/GTPlanning
A diffusion model is a *proposal distribution* over whole action sequences, not the policy: beam search branches prefixes, re-noises and re-denoises suffixes, scores with an ensemble of learned dynamics/reward/value models, and distils winning trajectories back into the prior. Evidence: matches or exceeds model-free, diffusion-policy and model-based baselines on MuJoCo locomotion (1M interactions, 5 seeds) and Fetch/PushT manipulation, per the paper. No game or Elo results.
Applicability: conceptually closest to engine practice — prior proposes, search disposes, winners retrain the prior — but Machete already has exact dynamics and a far stronger scorer, so the learned-dynamics ensemble is dead weight. Cost/risk: HIGH at runtime (iterative denoising cannot meet championship controls); MEDIUM offline, weak payoff.

## 5. Flow Matching Reinforcement Learning via SDE Inference
Su et al., 30 Nov 2026, NeurIPS 2026 spotlight, arXiv:2611.40316 — https://arxiv.org/abs/2611.40316v1
Uses diffusion–flow duality to run RL with stochastic (SDE) inference for exploration while deploying the deterministic (ODE) flow, with proofs that improvement transfers. Evidence: theory plus synthetic/continuous-control experiments; no games. Relevant only if Machete fielded a flow policy — it should not. Cost/risk: HIGH, no chess evidence.

## 6. Discrete Diffusion Models Exploit Asymmetry to Solve Lookahead Planning Tasks
Trainin, Ravfogel, Abend, Feder, NeurIPS 2026 (25 Sep 2026) — https://neurips.cc/virtual/2026/loc/paris/poster/151112
On Star-Path graph traversal, discrete diffusion models do not learn forward lookahead; they learn *reverse decoding* — goal end first, unmasking backwards — because reverse paths are deterministic while forward paths branch (~100M-parameter models, up to 50M online samples).
Applicability: a caution for the whole lane. Chess continuations are not reverse-deterministic — opponent replies branch both ways — so the mechanism behind diffusion's planning advantage is absent in adversarial play. This predicts diffusion planners look better on puzzles and single-agent planning than in games, exactly the pattern items 1–2 show. Cost/risk: none — an argument, not a component.

Earlier, labelled as such: DiffuSearch (Ye et al., arXiv:2502.19805, Feb 2025) remains the strongest pre-window chess result — 41.3% action accuracy vs 22.1% one-step and 27.3% MCTS baselines, +540 Elo in its own internal tournament at ~1728 Elo — far below engine level; nothing in-window superseded it.

Verdict: SKIP — no in-window diffusion/flow work offers measured playing strength or a runtime component compatible with alpha-beta + NNUE at championship controls; only the offline position generator (item 1) and two training-side analogues (items 2–3) merit watching.


### Lane: ml-distillation

Lane report: distilling large teachers into small fast networks (1 Jul - 31 Dec 2026)

The window's headline is a production release, not a paper: the strongest engine now trains its small fast net exactly this way - quantization-aware training on data rescored by a Leela-class teacher. Chess-specific distillation papers were otherwise thin.

1. Stockfish 19 - Stockfish team, 5 September 2026. https://stockfishchess.org/blog/2026/stockfish-19/
Core idea: the new SFNNv16 architecture was trained with Quantization-Aware Training (QAT), newly added to the pipeline, on "hundreds of billions of training positions, all of which have been consistently rescored using a strong Leela net" - the deployed integer net is a QAT student of an Lc0 teacher at full scale. The secondary small network (present since Stockfish 16.1) was retired.
Evidence: up to +44 Elo over Stockfish 18 in Fishtest self-play, winning more than three times as many game pairs as it loses. No per-technique Elo split (QAT vs rescore vs architecture) was published.
Applicability to Machete: validates the rebuild's planned shape - teacher as label source, never weight source; QAT inside the trainer from the start. Our trainer needs fake-quantisation in the loop and a rescore stage where an Lc0-class teacher relabels our corpus on the H200s. Cost/risk: medium (trainer engineering), low technical risk.

2. Stockfish development nets, October-December 2026 - official regression page / Fishtest, summarised at https://bistroresearch.com/gallery/chess-engine-strength
The SFNNv18 update (13 October 2026) passed at +10.96 +/- 1.29 Elo (1 thread, short time control) against Stockfish 19; the default net was then swapped three times in eight days (23, 25, 30 December), each passing long-time-control tests at roughly +1.2 to +2.5 Elo (Bistro Research's arithmetic from published win/draw/loss counts; self-play SPRT). Lesson: at the frontier each rescore generation is worth single-digit Elo - budget farm time for many small verified steps. Cost/risk: low.

3. Agy v2: a 4-teacher ensemble distilled into a 459 KiB browser NNUE - playchessonline.eu blog, December 2026. https://playchessonline.eu/blog/compact-browser-chess-nnue
Core idea: train diverse large float/BF16 teachers offline (king buckets, residual MLPs, FiLM conditioning), blend them with fitted convex weights, cache the ensemble's soft win-probability targets once over the corpus, then distill small single-layer students on targets blended alpha = 0.70 teacher / 0.30 ground truth, with QAT on for the final epochs (from epoch 48 of 65).
Evidence (self-reported, 80-game matches, wide intervals): ensemble 0.05274 RMSE / 62.81 cp MAE on held-out data vs 0.05817 / 68.72 for its best single teacher; a distilled student beat an identically sized non-distilled net by +44 Elo; the chosen H=384 student scored +157.7 Elo at equal 50,000 nodes vs the project's previous baseline. On-clock gains collapsed (+39.3 Elo) until a lazy accumulator stack restored NPS (0.822x to 0.945x), converting the same weights to +102.8 Elo.
Applicability: the most concrete small-team recipe in the window - train 2-4 diverse float teachers on H200s, cache soft targets over tens of millions of positions, distill into the deployed shape. But gains are NPS-conditional: measure students on the clock, never at fixed nodes alone. Cost/risk: medium cost, medium risk (single hobbyist source).

4. From Probabilities to Decisions: Search and Multi-Teacher Distillation with Jev - alphaXiv:2610.09188, 6 October 2026. https://www.alphaxiv.org/abs/2610.09188
Two teachers (the Jev judge model and Qwen3-32B) answer pairwise "which move is better" questions; their averaged probabilities train a tiny 443-weight evaluator (piece-square plus hand-written features) inside Stockfish's search. Evidence: the combined-teacher evaluator beat the Qwen-only one by +9.6 Elo (95% interval 4.3 to 14.9), pooled across two 2,000-game matches; the headline bot rise (1753 to 2268 Lichess bullet) is a whole-system figure confounded by book, tablebases and live judge calls, as the authors note. Applicability: at most an auxiliary loss for Machete; LLM judges are not Lc0-class evaluation teachers. Cost/risk: low-medium cost, medium distraction risk.

5. Tiny Chess Networks Without Explicit Search - Akrit Woranithiphong, arXiv:2612.45989, 28 December 2026. https://arxiv.org/abs/2612.45989
Searchless policy networks built by policy distillation with transformer-block looping and pruning with regrowth, at 5k-979k weights. Evidence: at 8,499 weights (~20.9 KB fp16) the net plays toe-to-toe with Stockfish's lowest skill setting (1320); at 16,498 weights it decisively beats that setting and matches Maia 1900. Applicability: the ceiling is far below championship class - no playing-strength route - but pruning with regrowth could trim Machete's output heads or bucket tables. Cost/risk: low to trial, high if mistaken for a strength path.

6. Guided On-Policy Distillation - Li et al., arXiv:2606.15912 v3, revised 9 November 2026 (LLM agents, not chess). https://arxiv.org/abs/2606.15912
Names distillation's distribution failure - student errors push visited states off the teacher's distribution, where supervision is least reliable - and fixes it by mixing teacher turns into student rollouts on a decaying curriculum: +21.1% score, +25.5% success rate over vanilla on-policy distillation on agent benchmarks. Chess translation: label positions from Machete's own search and self-play distribution (the states our net actually evaluates), not only teacher-generated games. A data-pipeline change. Cost/risk: medium, medium risk (cross-domain evidence only).

7. TinyNeRV - Akhtar and Amer, IEEE Access 2026, DOI 10.1109/ACCESS.2026.3735991 (video, cross-domain). INT8 post-training quantisation nearly lossless; INT6 degradation largely recovered by QAT; INT4 needs retraining-aware adaptation, where teacher supervision (distillation-assisted QAT) adds a further gain - support for treating QAT and distillation as one combined stage.

Verdict: ADOPT-CANDIDATE - QAT plus Lc0-class teacher rescoring is now the verified production recipe at the very top (Stockfish 19), and ensemble distillation plus on-policy labelling are cheap, concrete upgrades to Machete's trainer and data pipeline.

### Lane: ml-endgame-learning

# Neural endgame play and tablebase compression, 1 July – 31 December 2026

Headline finding: no in-window chess work was found presenting a neural WDL/DTZ predictor to replace Syzygy probing, or a learned tablebase compressor with playing-strength results. Searches for those terms returned none. The window instead produced: one major engine release simplifying its endgame-relevant network setup, one rigorous audit-and-repair method using tablebases as ground truth, one clean negative result on DTZ-style auxiliary training, one exact (non-neural) compression scheme, and one data release with tablebase-corrected labels.

## 1. Stockfish 19 — Stockfish team, 5 September 2026
https://stockfishchess.org/blog/2026/stockfish-19/
Core idea: SFNNv16 removes redundant threat features, adds pawn-pair features, and retires the secondary small network introduced in Stockfish 16.1, because the single large net proved stronger in positions where the small net underperformed — the easily-decided, low-material positions closest to this lane. Training adds Quantization-Aware Training (QAT); hundreds of billions of positions were rescored with a strong Leela net.
Evidence: up to +44 Elo versus Stockfish 18 in project tests, winning over three times as many game pairs as it lost; no endgame-only split was published.
Applicability: directly relevant. Machete should not build a separate small "endgame net" or piece-count-switched evaluator without beating a single-net baseline, and QAT belongs in the H200 trainer from the start, not as post-hoc quantisation. Leela-rescoring is already Machete's data pattern, confirmed here at far larger scale.
Cost/risk: low for QAT and single-net discipline (trainer changes only); medium for feature-set churn, needing full SPRT at championship controls.

## 2. Discovery of Adversarial Endgame Chess Positions — Rosenthal et al., arXiv:2612.31237, 18 December 2026
https://arxiv.org/abs/2612.31237
Core idea: use tablebases as ground truth to find positions where an engine's chosen move changes the game-theoretic outcome. Such errors cluster locally: near a known Stockfish error, the probability of finding another is 13x to 46x the base rate. Their AS-LE sampler mixes global exploration with local search around known errors; a proxy oracle (the target engine's own per-move WDL labels at a larger budget) can substitute when no tablebase exists.
Evidence: AS-LE finds 1.65x to 4.1x as many unique adversarial positions as the strongest adapted baselines. Fine-tuning Winter's evaluation network on the discoveries left AS-LE finding 16–26% fewer against the repaired engine, at no measurable strength cost. No Elo gain was claimed.
Applicability: a cheap audit loop for Machete: probe our NNUE with local 6/7-man Syzygy, mine clustered conversion errors, add those positions and neighbourhoods to the fine-tuning set, then re-audit. It targets exactly the failure class — won endgames thrown away — that average-case data underweights. It changes the data pipeline, not the engine.
Cost/risk: low–medium. Needs a TB-probing harness and fine-tune stage; overfitting risk is controlled by re-measuring playing strength after repair.

## 3. The DTC-head experiment — Brainwagon (polonius engine), 17 July 2026
https://brainwagon.org/blog/2026_07_17_the_lesson_it_had_already_learned.html
Core idea: bolt on a temporary third head, trained only on six-piece positions where the tablebase gives exact distance-to-conversion (DTC), then delete it before play — hoping the shared trunk internalises conversion progress at zero inference cost.
Evidence: a clean null. Over 400 paired games per arm against the reference engine claudius, control scored −9.6 Elo, treatment −30.5 Elo; paired gap −3.00 points, 95% CI [−6.96, +0.96]. A 600-game mirror match agreed (−9.8, CI straddling zero). Diagnostics explain why: a linear probe already read DTC from the untreated trunk at R² 0.852 (0.890 with the head), the gain existed only at ≤6 pieces and was zero in the 7–12-piece conversion band, and the value output already correlates 0.974 with DTC.
Applicability: the most transferable negative result in the window. A DTZ/DTC auxiliary head in Machete's trainer is likely redundant — a mature value head already encodes conversion distance — and endgame-only signal did not travel upward.
Cost/risk: low to implement, low expected value; do not spend H200 time on it without first running the cheap probe test on our own trunk.

## 4. Certified Compression of Game-Value Tables — Mantis Discovery, September 2026
https://mantis-discovery.vercel.app/papers/compression.pdf
Core idea: not neural. Store signed distance intervals on part of a game arena and reconstruct exact values by certified local search. The chess implementation stores 26 complete pawnless classes (165,964,170 positions) in 7,585,632 bytes, 61.64% below their published Syzygy WDL/DTZ inventory, preserving all five outcome categories and exact fresh-clock values.
Evidence: as published, near-threshold p99 query latency is 133 milliseconds despite a seven-ply quiet-depth bound — far too slow for in-search probing.
Applicability: storage is not Machete's bottleneck (full 6-man Syzygy, ~150 GB, fits locally), and that latency disqualifies it at championship controls. Relevant only if a future format restricts tablebase size.
Cost/risk: high (new decoder, certification tooling) for no playing benefit. Skip as an engine component.

## 5. Lc0 test91 binpacks — jshriver, Hugging Face dataset, 29 December 2026
https://huggingface.co/datasets/jshriver/t91-binpacks-raw
Core idea: Lc0 test91 self-play converted to Stockfish .binpack format for NNUE training (8,108 files planned), with game results corrected using Syzygy where a tablebase position was reached — WDL only: all 510 tables for 3–6 pieces, plus 30 seven-piece tables.
Evidence: no strength numbers published; it is a data release, not a result.
Applicability: production-scale confirmation of a label-hygiene step Machete should treat as mandatory: never train on an endgame result the tablebase contradicts. Cheap to mirror in our datagen. Cost/risk: low.

Verdict: WATCH — no learned endgame mechanism in the window demonstrated Elo, but adopt the cheap pipeline practices now (tablebase-corrected labels, AS-LE audit-and-repair, QAT, single-net discipline) and skip neural tablebase replacement and DTZ auxiliary heads.

### Lane: ml-energy

# Energy-efficient and edge chess engines, Jul-Dec 2026

Framing first: no paper or release in this window published explicit strength-per-watt measurements for a top engine. What the window produced was (a) the strongest engine getting stronger partly by *shrinking* its network, (b) a championship won on lower node throughput, (c) small-team evidence that quantisation-aware training and accumulator engineering are where the cheap Elo lives, and (d) microcontroller/searchless toys whose ceilings (~1300-2600) are irrelevant to a championship engine except as quantisation case studies.

## 1. Stockfish 19 (Stockfish project, 5 Sep 2026)
https://stockfishchess.org/blog/2026/stockfish-19/
SFNNv16 *removes* redundant threat input features (smaller binary) while adding pawn-pair features, retires the secondary small network introduced in 16.1 (it underperformed where it was used), and adopts Quantization-Aware Training (QAT), so the deployed int-quantised net is the net that was trained. Evidence: up to +44 Elo vs Stockfish 18 in the project's own tests, winning more than three times as many game pairs as it lost; training used hundreds of billions of positions rescored with a strong Leela net. December dev builds (per the Brainlearnjrc 4.10 changelog, 28 Dec 2026) continued the direction: unified accumulator updates, extended weight-row prefetching, nets loaded into shared memory. Applicability to Machete: direct. QAT belongs in our trainer from day one - post-hoc quantisation is exactly the silent accuracy leak the rebuild exists to eliminate - and the feature-pruning lesson applies to our banked feature set, where 256 banks x 768 x 2048 parameters compete for ~25M unique positions. The secondary-net retirement warns against multi-net schemes unless each net proves itself. Cost/risk: LOW for QAT (trainer change); MEDIUM for ablation studies (farm time).

## 2. Torch wins CCC 26 Rapid (Chess.com, final 18-27 Dec 2026)
https://www.chess.com/news/view/torch-wins-computer-chess-championship-over-stockfish
The window's most relevant fixed-hardware result: Torch beat Stockfish 257.5-242.5 over 500 games at 10+3, ending Stockfish's CCC run since April 2020. As reported by Chess.com, Torch needed about 10% fewer nodes per second (201M vs 222M) and found forced mate first in 33 of 39 mate games, on average about five moves sooner - the win came from strength per node, not throughput. COPE's independent blitz list had them 1 Elo apart (3886 vs 3885), so the margin is small and hardware/control-specific. Applicability: this is Machete's target regime - fixed championship hardware, rapid control - and it validates optimising Elo per node over raw NPS. Cost/risk: n/a (evidence, not a technique).

## 3. Engineering Efficient Self-Play Chess (Bertil Braun, arXiv, 27 Sep 2026)
https://arxiv.science/abs/2609.37447
An AlphaZero-style loop engineered end-to-end for limited compute: search allocation, replay and restart-state selection, progressive model sizing, quantised inference, with failed alternatives documented. Evidence: a 6.32M-parameter model trained from scratch on one eight-GPU node in 2.5 days (3.25M games, ~100 billion simulations, 836.6M training presentations) reached 3,251 Elo [3,206, 3,297] at 100,000 searches per move against a fixed-node Stockfish 13 ladder. Applicability: far below championship strength and MCTS rather than alpha-beta+NNUE, but progressive sizing (grow the net only when the loop can feed it) and in-loop quantised inference transfer directly to sizing Machete's net against an H200 budget, and the negative results are free SPRT avoidance. Cost/risk: LOW.

## 4. Onechess 1.0 (ovnice-dev, TalkChess, 15 Nov 2026)
https://www.talkchess.com/viewtopic.php?t=86980
A one-developer alpha-beta engine with its own NNUE (1024 per side, 4 material experts, 4 output buckets) trained on public Stockfish self-play data on free Kaggle TPUs, every change gated by time-control SPRT. Evidence: the author's 1,500-game gauntlet estimates ~3570 CCRL 40/15 (explicitly unofficial); version 1.2 then gained about 30% speed on identical hardware and network purely from inference engineering - specialised accumulator updates, fusing the last update with the output layer, earlier TT prefetch, Clang PGO - plus an ARM64 Android build. Applicability: Machete's closest in-window analogue (small team, own trainer, commodity compute). That 30%-from-accumulator-engineering figure is this lane's most actionable number: in Mach, budget serious effort for fused accumulator/output kernels, prefetch and profile-guided builds before considering a bigger net. Cost/risk: LOW.

## 5. The quantisation/edge cluster (Dec 2026)
Chesster (JoshChomps, 13 Dec 2026, https://huggingface.co/JoshChomps/chesster): 768->1024->32->32->1 net with *ternary* (-1/0/+1) hidden layers trained quantisation-aware, 3.2 MB net, 40M positions, 8 epochs on one T4; about 2600 on a Stockfish-19 UCI_Elo scale. Ternary QAT trains cleanly but its ceiling sits ~1000 Elo below championship relevance - SKIP for the main net. TinyPawn (Xavier Tardy, Dec 2026, https://github.com/Xtardy/tinypawn): int8 searchless transformers on ESP8266/ESP32-S3 at ~1700-1840 Lichess; a demonstration of bit-exact int8 C inference, nothing more. Woranithiphong, "Tiny Chess Networks Without Explicit Search" (arXiv:2612.45989, 28 Dec 2026): Lc0-BT4 distillation plus pruning-with-regrowth matches Stockfish's 1320 setting with 8,499 weights - mildly interesting for feature-transformer sparsity, silent at our scales. Alsakka's "Efficient Thinking" white paper (Jul 2026, https://efficientthinking.ai) measured +286 Elo from adding MCTS at 800 simulations to a frozen 3.45M evaluator, dwarfing capacity gains - small-compute regime only, but consistent with items 2 and 4: on fixed hardware, search and inference efficiency beat parameter count.

## Verdict
ADOPT-CANDIDATE - adopt QAT in the trainer, Stockfish-style feature ablation/pruning, and Onechess-class accumulator/prefetch engineering; Torch's CCC win says the top-end margin is now efficiency per node, while ternary nets and searchless edge models are a clear SKIP at our strength target.

### Lane: ml-equivariance

Symmetry and equivariant architectures — datamine report, window 1 July – 31 December 2026

Headline finding: this lane was quiet in-window for its core ask. No paper, release or competition result published between 1 July and 31 December 2026 reports measured Elo gains from equivariant architectures or symmetry augmentation in chess or a chess-like game. What appeared was one strong interpretability study (Go), one diagnostic study (LLM chess evaluators), and one symmetry-by-construction write-up (draughts). The lane's one concrete measured chess gain predates the window and is flagged as earlier work below.

1. "How Symmetric Are the Insides of a Go Network?" — David Wu (KataGo), published 1 August 2026. https://lightvector.github.io/katagostudies/202607-symmetry/
Core idea: KataGo's networks are given no architectural symmetry at all; training simply shows each position in a random one of the board's eight orientations. Wu measures, channel by channel inside four released networks (convnets b28 and b40; transformers b10 and b11), whether internal features rotate/reflect with the board.
Evidence: about 94% of trunk channels score above 0.9 worst-case equivariance, and the trunk stays 92–94% equivariant at every measured depth; output policy maps are more than 99% identical under rotation, with the top move agreeing roughly 90–95% of the time. No strength experiment was published: there is no Elo comparison of enforced versus learned symmetry, and the Elo figures in the study's network table (e.g. b40 at +400 Elo equal-evals over b28) measure network scale, not symmetry.
Applicability to Machete: this is the strongest adjacent evidence that augmentation alone buys most of the symmetry, at zero inference cost — and Go's group is the full 8-element dihedral group, while chess offers far less: rotations are not chess symmetries (pawn direction, castling), leaving left–right reflection (clean only when castling rights are absent or symmetric) and colour swap, which NNUE perspective already hard-codes. The concrete change for Machete is trainer-side: mirror-flip augmentation in the data pipeline, with castling rights and en-passant squares transformed correctly. Adoption cost/risk: LOW — one feature-transform in the trainer; the real risk is silent label poisoning if mirrored castling rights are mishandled.

2. "Beyond Accuracy: A Geometric Stability Analysis of Large Language Models in Chess Evaluation" — Qingya Hu, Ruifeng Cao, Weiqi Wang, Sutong Li, Xidan Song; arXiv:2512.15033, v1 17 December 2025, revised v2 12 November 2026 and v3 11 December 2026 (in-window revisions of a 2025 paper). https://arxiv.org/abs/2512.15033
Core idea: metamorphic testing of six commercial LLMs as chess evaluators against Stockfish 16.1, using 180-degree rotation of pawnless positions, left–right mirroring and colour swapping as consistency probes.
Evidence: only 1.6% to 10.6% of rotated pairs received evaluations within 300 centipawns of each other; across mirroring, colour swapping and format conversion, 13.0% to 40.9% of non-mate pairs had consistency gaps over 300 cp; the best mean stability error was GPT-5.1's 186.17 cp. No engine NNUE was tested and no gains are claimed — it is a failure catalogue for LLMs.
Applicability to Machete: the test design, not the models, is the takeaway. A mirror/colour-swap consistency suite over a fixed position set is a cheap pre-SPRT diagnostic for a newly trained net: large evaluation deltas on mirrored pairs flag undertrained board regions before farm games are spent. Adoption cost/risk: LOW, offline diagnostic only, no engine change.

3. "How NNUE works for checkers" — Marjon Cajocon, 28 August 2026. https://marjoncajocon.github.io/blog/nnue-for-checkers/
Core idea: in draughts NNUE, enforce antisymmetry by construction — evaluate the position and its mirror and take the difference, so the symmetry is exact rather than approximately learned.
Evidence: no hard numbers were published — no Elo, loss or speed figures; the claim is qualitative, on small draughts nets (128 inputs).
Applicability to Machete: colour symmetry is already structural in chess NNUE via dual perspectives, so only left–right inconsistency remains. A mirror-difference at inference doubles evaluation cost (or needs a second accumulator), which cuts directly against NNUE's nodes-per-second economics at championship time controls; a trainer-side consistency loss is cheaper but unproven anywhere in-window. Adoption cost/risk: MEDIUM, with the inference variant risking a permanent NPS tax for an unmeasured gain.

Earlier work, labelled as such. The lane's one measured chess result is the Leorik devlog (TalkChess, 27 December 2025, just before the window): canonicalising NNUE inputs by horizontally flipping the board whenever the own king sits on the e–h files was reported at +20 Elo for a 10% NPS cost, and roughly +30 Elo combined with king/output buckets. https://www.talkchess.com/forum/viewtopic.php?t=79049&start=490&sid=3505087816fcd3c1b1b503484461a474&view=print This is already standard practice in Stockfish-style horizontally-mirrored king buckets; if Machete's rebuild lacks king-file canonicalisation, this — not equivariant layers — is the item to implement, and it belongs in the feature transform, not the search. The architectural route itself traces to Carroll and Beel, "Finite Group Equivariant Neural Networks for Games" (arXiv:2009.05027, 2020), which improved checkers play; six years on it still has no top-level chess result. December 2026 also brought representation-convergence evidence (Litman and Sejnowski, arXiv:2612.09309, 6 December 2026) that strong chess networks converge to similar internal board representations across architectures, which mildly argues against exotic symmetry architectures paying off at the top level.

Verdict: WATCH — nothing in-window demonstrates measured chess gains from equivariant architectures; adopt only the cheap proven slices (mirrored king-bucket canonicalisation if absent, trainer-side flip augmentation, mirror-consistency diagnostics) and re-scan this lane in six months.

### Lane: ml-exploitability

# Robustness and exploitability in game AI — Jul–Dec 2026

**Headline finding.** This lane was quiet in the window. Across arXiv, conference and team sources, exactly one substantial, directly on-lane item appeared: a chess-specific adversarial-audit paper in December. No new adversarial-policy attack on a superhuman board-game AI, and no new defensive-training method for game engines, was published in Jul–Dec 2026 that my searches could find. The canonical earlier work is covered briefly at the end, labelled as such.

## 1. Discovery of Adversarial Endgame Chess Positions (in window)

Jonathan Rosenthal, Ananth Shreekumar, Ruoyu Song, Raymond Muller, Zengxiang Lei, Z. Berkay Celik (Purdue University / PurSecLab). arXiv:2612.31237, v1 18 Dec 2026; extended version of a KDD 2027 paper. https://arxiv.org/abs/2612.31237 — code: https://github.com/purseclab/adversarial-endgames

**Core idea.** Treat an engine as a black box to be audited: an endgame position is "adversarial" if the engine's chosen move changes the game-theoretic outcome versus tablebase truth. The authors show such errors are not scattered uniformly — they form dense local clusters — and exploit that with AS-LE (Adversarial Search via Local Exploration), which alternates global sampling with local exploration around known errors. They then close the loop: fine-tune the victim's eval net on discovered positions and re-audit.

**Evidence, as reported.** Near a known Stockfish error, a neighbouring position is 13×–46× more likely to be adversarial than base rate; clustering also holds for an MCTS engine (Monty) and in Draughts and Xiangqi. AS-LE finds 1.65×–4.1× more unique adversarial positions than the strongest baseline in each setting (e.g. 127,841 positions for 5-piece Stockfish at 6,400 nodes vs 31,301 for random-restart hill climbing). Transfer: Winter→Floyd 54%, Stockfish-derived 41% — the strongest engine's errors are the most idiosyncratic. No tablebase is required: a proxy oracle from the target engine's own per-move WDL labels at a larger budget retains 75–80% of true errors at 66–77% precision. Repair: fine-tuning Winter's eval net on AS-LE discoveries cut its blunder rate on held-out discoveries from 100% to 43.7%, and AS-LE then found 16–26% fewer positions against the repaired engine, at no measurable cost in playing strength (their match testing; no Elo figure published).

**Applicability to Machete.** This is the rare robustness paper written for exactly our architecture class: alpha-beta + NNUE, tablebase-equipped, small team. Concretely: (a) add an AS-LE-style audit stage to the test farm — Machete already probes Syzygy in search, so generating ≤7-man positions, checking the engine's move against TB truth, and clustering around hits is a Python/UCI harness job, no Mach changes; (b) the proxy-oracle result matters more than the TB result — it lets us audit *middlegame* positions too, using Machete at high node counts as its own oracle against Machete at championship-clock budgets, which is precisely the budget regime where our pruning stack has historically flipped sign; (c) the repair loop plugs into the existing trainer as an extra data shard: discovered adversarial positions, TB- or proxy-labelled, mixed into fine-tuning, gated by the normal SPRT so any strength cost is caught. It also gives the rebuild a *regression metric* Elo cannot provide: adversarial positions found per fixed query budget, tracked per net release.

**Cost and risk: low–medium.** Audit tooling is cheap and offline. The fine-tune is one extra training run per cycle. Risk is that repair trades strength for robustness — the paper reports none measurable for Winter, but our own SPRT gate must confirm it for Machete; and endgame-only TB auditing does not cover middlegame blind spots unless the proxy-oracle extension works as advertised on our engine.

## 2. Earlier work (pre-window, brief)

The lane's reference results remain Wang, Gleave, Russell et al., "Adversarial Policies Beat Superhuman Go AIs" (2023): a trained adversary beat KataGo >97% at superhuman settings, transferred zero-shot, and survived adversarial training of the victim. Tseng et al., "Can Go AIs Be Adversarially Robust?" (AAAI 2025, FAR.AI) tested three defences — positional adversarial training, iterated adversarial training, and a vision-transformer victim — and found all brittle: after nine iterated rounds the final victim still lost 42% of games to a fresh adversary at 65,536 visits, and the ViT victim fell at a 78% adversary win rate. Two cautions for us: those attacks exploit a *policy* victim whose search can be steered; alpha-beta search over an NNUE eval is a different, harder target, and the 2026 chess evidence above is about position-level errors, not exploitable policies. Nobody has published a KataGo-style policy exploit of a top chess engine — in or out of the window.

## Verdict

ADOPT-CANDIDATE — the Rosenthal et al. audit-and-repair loop is cheap, TB/proxy-oracle based, architecture-matched, and gives the rebuild an exploitability regression metric and a proven repair path; the broader adversarial-policy literature is a WATCH only, as no chess-engine policy exploit exists.

### Lane: ml-foundation-finetune

# Fine-tuning foundation models for chess — Jul–Dec 2026

The lane produced real work this window, but the pattern is consistent: fine-tuning buys format, legality and controllability, not championship strength. The strongest results either bolt a real chess encoder onto the LM or add external search and legal-move masking — i.e. the chess comes from outside the foundation weights.

## 1. QUEEN — Bhaskar, Cheng, Chen (Princeton), arXiv:2610.03695, 2 Oct 2026, v2 6 Dec 2026
https://arxiv.org/abs/2610.03695
A 4B-parameter chess-language model: a silent Lc0 encoder is fused into an instruction-tuned LM through Flamingo-style cross-attention (pretrained parameters frozen during adaptation), trained with a QA curriculum, then improved by an iterative self-distillation loop the authors frame as a natural-language Bellman update — the model analyses positions after its top candidate moves, consolidates the analysis, and distils it back. Evidence: v1 claimed 1782 → 2697 Elo over seven iterations ("Grandmaster level"); the December v2 abstract revises this to 1724 → 2514 Elo ("International Master level") — treat the lower, current figures as operative and the headline claim as unsettled. Either way, playing strength originates in the Lc0 encoder, not the LM. Applicability to Machete: the transferable piece is iterative self-distillation (analyse candidates, consolidate, retrain), which maps onto our existing self-play/distillation pipeline for NNUE data; the architecture itself — a 4B LM in the move loop — is inference-incompatible with alpha-beta at championship time controls and would mean replacing, not upgrading, the engine. Cost/risk: high.

## 2. ChessLFM — Maxime Labonne, blog + Hugging Face model card, autumn 2026 (public and cited as prior work by mid-October 2026)
https://lichess.org/@/mlabonne/blog/chesslfm-2000-elo-in-230m-params/YURmfWXq ; https://huggingface.co/mlabonne/LFM2.5-230M-Chess
The cleanest genuine foundation-model fine-tune in the window. LFM2.5-230M-Base (a general decoder) gets vocabulary surgery: +2,106 tokens — one token per each of 1,968 geometric moves, 64 win-probability value tokens, control tokens — with new embeddings initialised from the existing embedding distribution. SFT distils Stockfish over 126M positions (Lichess evals/puzzles plus synthetic endgames, re-annotated with Stockfish 17.1 MultiPV-10), with losses on the value token, the best-move token, and a KL term matching the teacher's full move ranking; GRPO RL follows. The host masks logits to legal moves and a shallow search (top 12 root moves, top 6 thereafter, depth 3) plays the game. Evidence: ~1450 Elo after SFT (raw one-pass policy ~1500), 2004 Elo (95% CI 1972–2039) with search, on a Stockfish-anchored ladder. Applicability: this is the ceiling demonstration for the approach — even with an ideal action-token interface, full-ranking distillation and RL, a fine-tuned general checkpoint lands ~1,500 Elo below championship class, and a 230M decoder forward pass per node is orders of magnitude too slow for our search. The reusable ideas are in our trainer, not our engine: KL distillation over full move rankings (richer than best-move-only targets) and GRPO-style policy RL are directly testable as NNUE policy-head training signals at trivial cost. Cost/risk: high as an engine route; low as a source of trainer techniques.

## 3. CHSM8 — Ilia Badanin, arXiv:2610.25356, 18 Oct 2026
https://arxiv.org/abs/2610.25356
Mostly a from-scratch comparator: a 210M chess transformer pretrained without search on 1.07B filtered Lichess games (1837 Elo vs strength-limited Stockfish; best plain-decoder variant 1890), then fine-tuned — frozen text encoder attached via gated cross-attention, SFT plus DPO — to follow natural-language style prompts. Evidence: style adherence rose on every tested prompt after DPO (e.g. early queen trades 53% → 67%), while unprompted strength stayed within noise (1792 vs 1797 Elo). Applicability: a controlled data point that fine-tuning a strong chess checkpoint adds controllability, not Elo; and note the from-scratch 210M (~1890, no search) vs fine-tuned-general 230M (2004, with search) comparison — no fine-tuning advantage is visible once search and interface are accounted for. Nothing here changes our engine, trainer or data pipeline. Cost/risk: medium if pursued; value low.

## 4. MoE-LoRA player adaptation — Sogliuzzo, Rautureau, Piette (UCLouvain), BNAIC 2026
https://gametable.network/Documents/Papers/Sogliuzzo-Rautureau-Piette-BNAIC-2026.pdf
Mixture-of-LoRA adapters (8 rank-8 experts, gated, acting on logit space) adapt a frozen chess policy backbone to 14 elite human players, coupled with budget-limited MCTS. Evidence: top-1 move accuracy on recurring positions 43.61% → 61.95%, mean centipawn-loss gap 10.49 → 2.03 — behavioural fidelity, not strength. Applicability: niche — the same adapter trick could in principle personalise an opening book or opponent model for championship preparation, but it optimises for imitating humans, the opposite of our objective. Cost/risk: medium, payoff speculative.

## 5. Negative control: ChessDrive, "Fine Tune an LLM to Play Chess: A Measured Run", December 2026
https://chessdrive.io/blog/fine-tune-llm-to-play-chess
A LoRA fine-tune of a 1B Llama on 3,000 engine-labelled positions: parseable replies 82.3% → 100%, but legal moves only 8.0% → 13.7% and zero matches with the engine's choice. Small adapters teach notation, not chess — consistent with the survey figures the post compiles (ChessLLM needed 0.5B tokens for 99.11% legality; RL puzzle accuracy plateauing at 25–30% in Hwang et al.).

Earlier, for context: Dionisopoulos et al., "How Reasoning Evolves from Post-Training Data" (arXiv Apr 2026; ICML 2026) fine-tuned Qwen2.5-7B with SFT then RL and found best-move SFT gives the strongest downstream play but unfaithful reasoning, while multi-move-trajectory SFT is comparable and more stable — a data-design lesson, again about the trainer, not the engine.

Verdict: SKIP — no in-window work shows a fine-tuned foundation model within ~900 Elo of championship strength without importing that strength from an external encoder, teacher or search; adopt only the trainer-level techniques (full-ranking KL distillation, policy RL, iterative self-distillation) inside the existing NNUE pipeline.

### Lane: ml-gnn-board

# Graph neural networks on board states — Jul–Dec 2026

**Headline finding: the window was thin.** In Jul–Dec 2026, one engine project published GNN evaluation work, with no measured playing-strength gain. The other in-window items are an adjacent-task course project and an interpretability study. The year's strongest relational result (Chessformer) appeared just before the window and works through attention, not message passing; it is covered at the end, labelled as earlier.

## In-window items

**1. Bermuda: a GNN residual on top of NNUE** — Stephen Akpan, dev.to engineering post, 12 December 2026 (updated 24 December); open-source engine Bermuda (GitHub: Stephen-Akpan/Bermuda). https://dev.to/ubitronix/why-i-tried-a-graph-neural-network-for-chess-evaluation-1064
Core idea: the position becomes a graph — one node per square (piece present, control counts, en-passant flag), directed edges for attacks and defences between occupied squares — and a small message-passing network outputs a single scalar added to the NNUE score. The GNN only corrects the evaluator; it never replaces it.
Evidence: in one saved run, validation MAE improved from about 0.19555 (NNUE alone) to 0.19253 at the best epoch, over roughly 292,000 validation positions — a ~1.5% relative error reduction. No Elo: the author states the strength evidence is weak, that earlier matches ran about 200 games per opponent without isolating the GNN, and that both networks trained on HCE-derived data, so the gain may re-express handcrafted knowledge. The GNN is optional and disabled by default; the graph is rebuilt per position rather than maintained incrementally, and the author reports inference stayed slow despite optimisation.
Applicability to Machete: the only in-window design shaped like our engine — a residual head beside the NNUE, trainable on our labelled positions with no change to search. The warning is in the author's numbers: a small offline error gain, unproven in play, bought with a non-incremental per-node cost.

**2. TactiGraph: what makes a chess puzzle hard?** — Yikun Wang, Yuchen Wang and Xinyu Li, Stanford CS224W course project report, 18 December 2026. https://medium.com/stanford-cs224w/tactigraph-what-makes-a-chess-puzzle-hard-bec5a1676cc7
Core idea: a graph-of-graphs GNN — a piece-interaction graph for the position, further graphs over the solution line and over tempting wrong moves, frozen Maia-2 predictions fused in as move-edge features — regresses Lichess puzzle difficulty.
Evidence: RMSE 194.6 ± 0.9 rating points on 500k+ unseen puzzles, vs 212.5 for a strong pretrained reference, 448.3 for predicting the mean; trained on 300k puzzles. Ablations: mobility counts carried most signal; explicit rule edges contributed modestly.
Applicability: not evaluation for play; no strength numbers exist. Its lesson is feature-level: explicit attack and mobility structure adds signal a flat model misses — input features for an NNUE, not a new evaluator.

**3. Right Board, Wrong Move: a STAR reading of a small chess transformer** — preprints.org, submitted 9 December 2026. https://www.preprints.org/manuscript/202612.1122
Core idea: an interpretability audit of Pawn, a 0.94M-parameter searchless transformer in the Chessformer design (8 blocks, width 96, one token per square), asking whether its blunders are board misreadings.
Evidence: the network constructs attack, defence, pin and hanging-piece relations in layers 1–3 and uses them — ablating attack relations in layers 3–8 makes it lose material more often; its errors trace instead to a weak representation of the opponent's reply. The preprint publishes no Elo or benchmark scores for Pawn.
Applicability: evidence that strong evaluators compute exactly the relations a GNN would hard-code — but attention learns them without hand-built edges. That argues for richer relational inputs to a fast evaluator, not a separate message-passing network.

## Earlier work (outside the window, labelled)

**Chessformer: a unified architecture for chess modeling** — Monroe et al., ICLR 2026 (arXiv:2605.19091, May 2026). https://proceedings.iclr.cc/paper_files/paper/2026/file/3d167db04a90885ad5208fe8b273668b-Paper-Conference.pdf
Square-token transformer with Geometric Attention Bias — a learned, geometry-conditioned bias on attention between squares: learned pairwise piece interactions. Integrated into Leela Chess Zero it added, in the paper's words, over 100 Elo and produced tournament victories over Stockfish. This is the real relational result of 2026 — but it lives in a GPU batch-evaluation MCTS engine, with nothing incrementally updatable on CPU inside alpha-beta.

**AlphaGateau** — Rigaux & Kashima, NeurIPS 2024. A graph-attention layer with edge features (GATEAU): squares as nodes, legal moves as edges, policy read off the edges. At small scale it learned far faster than a parameter-matched CNN AlphaZero — Elo 2105 ± 42 versus 667 ± 38 after 500 self-play iterations (1.0M vs 2.2M parameters) — and a 5-layer bot reached 1991 Lichess bullet. It was never scaled toward the strong-engine regime, nor combined with alpha-beta.

## Adoption cost and risk for Machete: HIGH

A GNN evaluator breaks NNUE's defining property — cheap incremental accumulator updates as moves are made and unmade. Bermuda's author hit precisely this wall: per-position graph construction and message passing at every search node, and inference that resisted optimisation. At championship time controls that cost lands directly on nodes per second. In Mach we would additionally need a from-scratch sparse message-passing inference path (no dense SIMD-friendly layout) plus a new trainer pipeline — for a lane whose entire published strength evidence is one 1.5% validation-MAE improvement with no Elo behind it. The one low-cost spin-off is a Bermuda-style residual trained offline on frozen positions, to test whether the gain survives contact with search — a small experiment, not an architecture commitment.

**Verdict: SKIP** — no GNN evaluation work in the window, or earlier, demonstrates a playing-strength gain inside an alpha-beta engine; inference is fundamentally non-incremental; and 2026's relational wins came from attention inside GPU/MCTS stacks Machete is not building.

### Lane: ml-gpu-batch-eval

# Batched GPU evaluation inside alpha-beta search — Jul–Dec 2026

Headline finding: almost nothing in the window demonstrates GPU-batched evaluation *inside* alpha-beta gaining strength. The serious work is (a) Lc0's MCTS batching infrastructure, (b) one hybrid-search paper, and (c) one well-measured self-play report whose key result cuts *against* batching within a search. No Stockfish or Torch GPU-evaluation work appeared.

## 1. Lc0 v0.33.0-rc0 (Lc0 project, 5 Sep 2026)
https://raw.githubusercontent.com/mooskagh/lc0/master/changelog.txt
Core idea: keep the GPU fed and reduce batching friction in MCTS: CUDA-graph support and CUTLASS fused multihead attention in the CUDA backend; "preferred batch step selection" in the CUDA, ONNX and XLA backends (batches snap to efficiently executed sizes); a demux refactor cutting lock contention; DAG-search improvements with concurrent task workers.
Evidence: the changelog publishes no Elo or NPS figures for these changes — they are listed as infrastructure, not measured strength gains.
Applicability: this is MCTS batching, not alpha-beta. The transferable pieces are generic: batch-step snapping and lock-contention removal matter for any eval server Machete builds (e.g. a self-play fleet), but nothing here changes Machete's in-search evaluation.
Cost/risk: low to borrow the ideas, high to imitate the stack. Lc0's batching works because MCTS can defer and group leaf evaluations; alpha-beta's sequential cutoffs cannot.

## 2. ChessTransformer self-play optimisation (Thibaut Chauffier, autumn 2026)
https://thibautchauffier.substack.com/p/optimize-mcts-engine-for-chess-self
Core idea: an MCTS self-play pipeline on one RTX 5070 Ti that first batched *within* a search via virtual loss (16 leaves per call), then abandoned that for batching *across* games: 256 games in flight, one leaf each, asynchronous queue dispatching fixed batches of exactly 128.
Evidence (as reported): virtual loss cost real strength — one-leaf-at-a-time search beat the 16-leaf version by +49 Elo at equal evaluations per move (400 games, 95% CI +32 to +67), with shallower search (6.3 vs 6.8 plies/simulation). GPU throughput peaked at batch 128 (16,500 eval/s) and was *lower* at 1,024 (15,200 eval/s); CUDA graphs captured at fixed sizes padded lockstep calls averaging 556 real positions up to 1,024, wasting about half the GPU work. The async queue held 20,100 eval/s at 384 games where lockstep fell to 14,700. Positions searched/sec rose 81 → 157 (~2,700 → 4,600 games/hour).
Applicability: directly relevant to Machete's *data pipeline*, not its playing search. If the rebuild generates self-play or distillation data on the H200, batch across many concurrent games/searches, never within one search; pick batch sizes empirically (the sweet spot was small); avoid fixed-shape CUDA-graph padding waste by queueing to exact batch sizes.
Cost/risk: low — it is a data-generation architecture choice, testable offline on the local farm.

## 3. Hybrid Chess Search on Unified Memory Architectures (Nripesh Niketan, IntelliSys 2026, first online 14 Aug 2026)
https://link.springer.com/chapter/10.1007/978-3-032-32726-0_39
Core idea: on Apple Silicon's unified memory (no PCIe round trip), run an alpha-beta + NNUE engine, a transformer MCTS engine via Metal Performance Shaders, and a hybrid coordinating both through lock-free shared state.
Evidence (as reported): alpha-beta achieved 7.6M NPS on 8 threads; in a 322-game tournament at 300+0.1 s on M1 Ultra, alpha-beta scored an estimated ~4048 Elo (zero losses in 110 games) and the hybrid ~3724, roughly level with Berserk and Lc0 on that hardware; both solved 20/24 Bratko-Kopec positions, matching Stockfish. Ratings are estimates from a small sample on one machine.
Applicability: the pure alpha-beta engine *beat* the hybrid — extra GPU machinery did not pay even where unified memory removes the transfer-latency objection. Machete targets discrete-GPU/CPU servers, where the latency case is worse. This is evidence for keeping evaluation on-CPU in the playing engine.
Cost/risk: high to pursue hybrid search; the paper itself is the cautionary result.

## 4. Particle MCTS (Oren et al., arXiv:2605.08982; submitted May 2026 — before the window — v4 revised 6 Oct 2026)
https://arxiv.org/abs/2605.08982
Core idea: a parallel MCTS reformulated for GPU batch-parallel evaluation that retains an approximate policy-improvement interpretation, replacing virtual-loss-style heuristics.
Evidence: the abstract reports it "scales well with parallel compute and consistently outperforms or compares well" to heuristic baselines across domains including chess and 19x19 Go; no chess Elo or NPS figures are given in the abstract.
Applicability: MCTS-only. Relevant only if Machete ever adds an MCTS analysis mode; irrelevant to the alpha-beta core.
Cost/risk: medium; watch only.

## 5. NIKOLA chess engine (vendor site, undated, crawled Dec 2026)
https://nikolachess.com/
Claims GPU-batched HalfKAv2 NNUE across Lazy SMP threads, "500M+ NNUE evaluations/sec on a single RTX 5090", batches of 32–256 positions per kernel. No games, benchmarks, source or downloadable build are published (downloads "paused"), so none of this is verifiable. Reported only as the window's sole claim of exactly this lane's technique; it carries no evidential weight.

## Context (earlier, labelled)
The standing physics argument, restated in a June 2026 CPU-inference study (https://andr01d-1.github.io/cpu/inference/nn/2026/06/19/studying-cpu-inference-techniques.html): CPU NNUE evaluates in under a microsecond per thread, while a PCIe GPU round trip costs roughly 1–5 µs before any compute — which is why Stockfish-class alpha-beta stays on CPU, and why batching inside alpha-beta must either speculate (wasted evals) or stall (added latency). Nothing in Jul–Dec 2026 overturned this.

## Verdict
SKIP for the playing engine — no in-window evidence shows GPU-batched evaluation helping alpha-beta, the one hybrid test lost to plain alpha-beta, and the best-measured batching result (virtual loss, −49 Elo) shows in-search batching costs strength; the transferable win is cross-game batching in the H200 self-play/data pipeline, which is an ADOPT-CANDIDATE there.

### Lane: ml-human-models

**Lane: Human-like play models (Maia lineage) — window 1 Jul–31 Dec 2026**

Headline: no new Maia generation appeared in the window (Maia-3 landed in May 2026, just before it). Four works build on Maia-3/Maia-2: an architecture paper (MATILDA), a transfer study, an interpretability study, and an independent engine (Toby 2). None targets raw playing strength; all concern predicting human decisions.

**1. MATILDA: Engine-Agnostic Search with Human Policy Guidance** — Jason Carlson, arXiv:2606.25176, dated 30 Jul 2026. https://arxiv.org/pdf/2606.25176v3.pdf
Core idea: freeze rating-conditioned Maia-3 (23M) as a human prior; take its top-16 candidate moves (the played move is in the top-16 on 99.9% of 2500–2800 decisions, 99.7% at 3000+); feed per-candidate features from any UCI engine (eval, loss vs best, rank) into a 1.7M-parameter Set Transformer learning residual logit corrections, plus a 32-d player-style embedding disentangled from strength.
Evidence: on temporally held-out verified-human 3000+ Elo Lichess blitz, NLL −18.5% and top-1 accuracy 60.1%→66.1% vs Maia-3 alone; style embeddings add a further 1.8% NLL reduction and +0.2pp. On a 2500+ benchmark (1.56M held-out decisions), gains grow with rating: +0.46% relative at 2500–2600, +21.9% at 3000+; below 2500 Maia-3 performance is preserved. Seed-paired ablations attribute the 2800+ gain to the search features, not extra data. Released as a modular UCI engine.
Applicability: the reusable lesson for Machete is the decomposition, not the model — a cheap learned re-ranker over a small candidate set, fed by search features, captures most of the signal. A Machete analogue (policy prior + shallow-search features re-ranking root moves) is a move-ordering research experiment; the human prior itself adds nothing against engine opposition.
Cost/risk: medium — needs Maia-3 inference in the loop (AGPL-3.0) and engine-annotated elite human games; championship benefit is speculative.

**2. Out of Book: Predicting Human Chess Moves When Opening Theory Disappears** — Maria Rigaki, Sebastian Garcia, arXiv:2612.07598, 4 Dec 2026. https://arxiv.org/abs/2612.07598
Core idea: test whether Maia-3's human prediction generalises beyond memorised openings by evaluating the same Lichess players in Chess960.
Evidence: frozen Maia-3 perplexity is 1.6–1.9× higher on Chess960 than standard chess; top-1 accuracy 40–43% (960) vs 54–56% (standard). Larger models predict standard chess better but transfer worse (first-10-ply perplexity ratio 2.4 for the 5M model, 3.8 for the 79M). Adaptation reverses this: the 79M model fine-tuned on only 256 Chess960 games reaches 47.3% top-1 on unseen starts, beating the 5M model fine-tuned on 65,536 games (46.9%).
Applicability: a warning label for any human-data use in our pipeline — human models lean heavily on standard-start regularities, and benchmarks excluding the first 10 plies flatter them. If Machete trains or evaluates on human games (e.g. book building), hold out by starting position and expect fine-tuning, not zero-shot transfer, to do the work.
Cost/risk: low to heed; it is a benchmark paper, no code adoption implied.

**3. Playing Dumb: How a Chess Transformer Simulates Users Across Skill Levels** — Difan Jiao, George Eilender, Zhenwei Tang, Ashton Anderson (University of Toronto), arXiv:2611.03439, Nov 2026. https://arxiv.org/html/2611.03439v1 — code: https://github.com/CSSLab/maia2-skill-adaptation
Core idea: probe Maia-2 to ask whether weak conditioned play means less knowledge or less use of it. Linear probes for 172 chess concepts stay near-constant across skill conditions and transfer across levels; fine-tuning only the final output layer raises best-move accuracy in the lowest skill band from 14.4% to 82.8%, and sparse-autoencoder feature steering partially recovers strong decisions too.
Evidence: as above; no Elo or playing-strength numbers — it is a mechanistic result.
Applicability: indirect but cheap — a skill-conditioned net's strength dial lives mostly in its head, so one Maia-2/Maia-3 instance can serve Machete's test farm as a whole ladder of calibrated human-like sparring opponents (opening-prep realism; NNUE sanity checks in human-reachable positions), no per-band nets needed.
Cost/risk: low — inference only, external tool.

**4. Toby 2** — Yosha87, Lichess blog, 2026 (in-window). https://lichess.org/@/Yosha87/blog/how-to-build-a-near-perfect-human-like-chess-engine/ZZt1emaK
Core idea: a Leela network fine-tuned on real over-the-board games, conditioned on both players' ratings, time control and venue, which reads engine (Stockfish/Leela) evaluations while it predicts — MATILDA's intuition-plus-calculation decomposition from the practitioner side.
Evidence (author-reported, unaudited): on 2,201 held-out classical OTB games, Toby 2 matches the played move 65.8% (Toby 1: 64.7%; Maia-3: 58.7%), ahead at every level to 2700+; on a shared November tournament test, 67.5% vs HumanFish's 65.9%. Free, open source (AGPL v3), standard UCI.
Applicability: the strongest reported human predictor for elite OTB-style play; a candidate farm opponent/prep tool where Lichess-blitz-trained Maia-3 is off-distribution. No change to Machete's engine or trainer needed.
Cost/risk: low as an external UCI tool; medium trust risk — single author, self-reported numbers.

**Earlier background (outside window, labelled): Maia-3 / Chessformer** — Monroe, Eilender, Chalmers, Tang, Anderson, ICLR 2026; repo created 22 May 2026, released 24 May 2026. https://github.com/CSSLab/maia3 — encoder-only transformer with Geometric Attention Bias and a source-destination policy head; 5M/23M/79M models trained on Lichess games Jan 2023–Jul 2025, ratings 600–2600. The 79M model reaches 57.1% move-matching vs 52.0% (Maia-2) and 51.6% (Maia-1); per the paper, the same architecture inside Leela gained ~100 Elo with search off. AGPL-3.0 — fine as an external UCI opponent; do not embed its weights or code in an original championship engine. MATILDA also cites Maia4All (Tang et al., 2026), per-player embeddings from ~20 games; I found no separate in-window release to verify.

Verdict: WATCH — good science and two usable farm tools (Maia-3, Toby 2), but nothing adding championship playing strength; revisit only if opponent modelling becomes a goal.

### Lane: ml-hypernetworks

# Dynamic and hypernetwork evaluation — datamine report (window: 1 Jul – 31 Dec 2026)

## Headline finding

No hypernetwork or dynamically-generated-weight evaluator for chess, shogi, or any board game was published or released in the window. Eight searches returned nothing in-lane and in-window; all in-window hypernetwork work is in LLMs, abstract reasoning, or multi-agent RL. The closest chess-adjacent item, M2CTS (Helfenstein et al., IEEE Transactions on Games, June 2026 — just before the window), routes MCTS decisions between phase-specialised networks for up to +122 Elo over single-model MCTS baselines; that is coarse phase routing, not weight generation.

## In-window items

**1. On-the-fly Weight Generation: A Hypernetwork Proof of Concept on ARC-1D** — Fabio J. Fehr, Philip Torr (Oxford), arXiv:2610.00820, submitted 30 Sep 2026; spotlight at a NeurIPS 2026 workshop. https://arxiv.org/abs/2610.00820v1
A hypernetwork reads a few demonstrations and generates the complete parameters of a tiny specialist network (a three-layer transformer), which then runs standalone. Generated specialists showed partial compositional generalisation and some generalisation to unseen transformations. Evidence: proof-of-concept only — no Elo, no benchmark scores comparable to engine evaluation, no inference-speed numbers. This is the purest in-window statement of "generate the evaluator from context," and it is nowhere near game-evaluation scale.

**2. Infinite-Parameter LLMs: Generating and Adapting Weights from Live Data** — Jinli Hu, Ross M. Clarke, Yichuan Zhang, José Miguel Hernández-Lobato, arXiv:2609.18842, 16 Sep 2026 (v2 21 Sep). https://arxiv.org/abs/2609.18842
A compact hypernetwork converts live interaction data into low-rank modulations of a shared base network; a Bayesian belief over the generator's latent state is updated online, so effective weights are re-derived as the session evolves, at constant memory footprint. The authors label their own results preliminary; no game results and no hard strength numbers. The transferable idea is the form factor — never generate full weights, generate low-rank deltas on a shared base.

**3. Scaling Laws for Hypernetwork-Based Knowledge Injection in LLMs** — Nischay Dhankhar, Dos Baha, Abulhair Saparov, arXiv:2607.19604, July 2026. https://arxiv.org/abs/2607.19604
A hypernetwork reads fact sets and generates LoRA adapters for frozen Qwen2.5 targets (0.5B–14B), trained on MegaWikiQA (1.25M multi-hop QA pairs). Loss and OOD accuracy follow power laws on every axis; target-model size scales steepest (validation exponent −0.226) versus hypernetwork width (−0.096) and depth (−0.088); the hypernetwork beat LoRA and full fine-tuning by roughly 3–4% on OOD settings, with the gap widening at scale; LoRA rank scaling saturates. Lesson for us: generation buys generalisation on distribution shift, not raw accuracy — and distribution shift is not the binding problem inside a chess search tree.

**4. Neural Manifold Diversity (event-based hypernetwork for MARL)** — Hannes M. Büchi, Manon Flageat, Eduardo Sebastián, Amanda Prorok, NeurIPS 2026. https://jalammar.github.io/neurips_2026/p/153421/
An event-triggered hypernetwork generates LoRA adapters over a shared team policy so multi-agent RL agents switch behaviours/roles on the fly. Game-adjacent, but conditioning is on discrete events and switching happens between steps, not per node evaluation; no Elo-style strength numbers published.

**5. The Override Gap** — Shuaizhi Cheng et al., NeurIPS 2026, arXiv:2604.23750 (preprint April 2026, presented in-window). https://arxiv.org/pdf/2604.23750
A cautionary result: hypernetwork-generated LoRA adapters systematically fail to override strong priors because the generated update is too small in magnitude — baseline accuracy on deep knowledge conflicts was 46.4%, raised to 71.0% only by post-hoc amplitude boosting (Selective Layer Boosting). Generated weights can be silently under-powered relative to directly trained weights; a generated evaluator would need its output magnitudes audited, not assumed.

**6. Incumbent-engine reality check (in-window).** Stockfish development builds through 28 Dec 2026 (tracked in IJCCRL's BrainlearnJRC changelogs, e.g. https://ijccrl.com/download/brainlearnjrc-4-10-281226/) kept the static SFNNv20 / K32H3 architecture with FullThreats features: new weights, same architecture, gains from data (piece-count filtering of training data) and search. No leading alpha-beta engine adopted dynamic or generated weights in the window.

## Applicability to Machete

The conflict is structural. NNUE's speed advantage is the incremental accumulator: a move changes a few features, so the feature transformer updates by adding/subtracting a few int16 rows, giving millions of evaluations per second per thread in int8/int16 SIMD. If the weights themselves are a function of the position, every node needs the hypernetwork forward pass plus a full transformer recompute — the accumulator trick dies, and per-node cost rises by orders of magnitude at championship time controls where NPS is decisive. The only survivable form is conditioning on coarse, slowly-changing state (king zone, game phase, pawn structure) with low-rank or FiLM-style modulation of a shared base net — but that is a continuous generalisation of what NNUE already does discretely with king buckets and piece-count output buckets, and no in-window paper shows it beating a directly trained static net on accuracy, let alone accuracy per node-second. On the trainer side, hypernetwork training optimises the evaluator at one remove (harder optimisation, the Override Gap's magnitude pathology, and no published work on quantising *generated* weights to int8 — a hard requirement for our Mach inference path). Engine and trainer changes would be a rewrite of the evaluation core.

## Cost and risk

High. New trainer architecture, new inference path in Mach, loss of incremental updates in any full-generation variant, zero in-domain evidence, and the strongest in-window results are LLM knowledge-injection papers whose benefit (OOD generalisation) does not map to in-search evaluation.

**Verdict: SKIP — no hypernetwork or generated-weight evaluator appeared for any board game in the window, the mechanism conflicts head-on with NNUE's incremental-update speed advantage, and the in-window evidence shows generation buying generalisation in LLMs, not evaluation strength or speed.**

### Lane: ml-interpretability

# Interpretability and concept learning in chess networks — Jul–Dec 2026

The window was thin: no paper in Jul–Dec 2026 reported an Elo gain for an alpha-beta + NNUE engine from an interpretability-derived feature or architecture change. What appeared is diagnostic science on transformer/policy networks, plus one small-net feature-engineering result. Items are in-window unless labelled earlier.

## 1. All Strong Chess AIs Are Alike (Platonic Representation Hypothesis)
David Litman & Terrence J. Sejnowski (Salk / UCSD), arXiv:2612.09309, 6 Dec 2026. https://arxiv.org/abs/2612.09309
Core idea: strong chess models — square-token transformers, a CNN, a text-based transformer; imitation-, self-play- or distillation-trained — converge on a shared internal board representation. The authors probe activations with a linear "tempting blunder vs good move" classifier trained on 12,500 human blunders (each losing ≥3 points near equality, Stockfish depth-12 checked).
Evidence: maximum probe AUC tracked playing strength with rank correlation +1.00 across eight models, but did not separate by training regime — the authors' prediction (outcome-trained models would encode blunders better) failed. Middle-layer nearest neighbours are shared across pairs (Maia 2400 vs Leela T82 Early, ρ = 0.64 vs raw-board 0.42/0.46); one learned linear map stitches a model's early layers into another's late layers, CNN into transformer included, and stitched models stay strong (CNN-early/T82-late lost 0.19 points/move vs 0.20 standalone). No Elo for any engine change; strength, training time and scale are confounded, per the authors.
Applicability to Machete: indirect but real. If representations converge, exotic input features are unlikely to be where Elo hides; search and data quality bind harder. The probe is portable: blunder-decodability probing of our NNUE accumulator is a cheap pre-match diagnostic for comparing candidate nets — with the paper's caveat that probes show decodability, not use.
Cost/risk: LOW as a diagnostic (offline, on saved activations); HIGH if used as a selection metric without match validation.

## 2. Right Board, Wrong Move: A STAR Reading of a Small Chess Transformer
Preprints.org 202612.1122, submitted 9 Dec, posted 10 Dec 2026 (not peer-reviewed). https://www.preprints.org/manuscript/202612.1122
Core idea: linear probes plus causal layer edits decompose what the searchless net "Pawn" (0.94M parameters, Chessformer design, trained on 180M Lichess-eval positions) computes. Pawn builds attack/defence/pin/hanging relations in layers 1–3 and uses them (ablating attack relations in layers 3–8 increases material loss), but barely represents the consequence of its own move — the opponent's reply.
Evidence: on 20,016 Lichess puzzles, ~2,100 puzzle rating on motifs readable from the current board vs ~1,870 on consequence motifs; adding an external exact rules model for three half-moves of look-ahead raised solve rate from 55% to 81% and brought 72% of bad moves within 10 points of best, vs 20% fixed by material-count search. Pawn also lacks game-history state and underpromotion.
Applicability to Machete: it validates our architecture rather than changing it — explicit search supplies exactly the action→consequence link a single-pass net lacks. Transferable method: a probe suite over exact labels (attacked, pinned, hanging, SEE-losing) against our accumulator could localise eval blind spots by position class and expose under-represented training-data classes.
Cost/risk: LOW–MEDIUM. Needs an activation-dump path in the trainer and labelled probe sets; zero runtime cost. Risk: probe accuracy is not causation — the paper insists on causal edits, harder for an incremental NNUE.

## 3. The Algorithm Is Not the Behavior (Sandmann, Lapuschkin, Samek)
arXiv:2508.21380 (Aug 2025, earlier); NeurIPS 2026 oral, in-window. https://en.papernotes.org/NeurIPS2026/interpretability/the_algorithm_is_not_the_behavior_learned_priors_override_look-ahead_in_a_chess-/
Core idea: a Post-LN Logit Lens reads layer-wise move distributions from Leela's T82 policy net (no MCTS). Some puzzles are solved by intermediate layers but "forgotten" by the output; concept-preference analysis (Stockfish 8 eval terms as proxies) shows late layers drifting conservative, and steering against that preference recovers solutions.
Evidence: steering recovered 61.7% of forgotten puzzles in the general set; the best non-selective setting newly solved 510 puzzles but broke 127 the baseline solved. Puzzle-set gain only — no Elo published.
Applicability: low direct transfer — NNUE has no residual stream to steer and no policy head. Generic lesson: internal computation can beat the output head, so head/quantisation checks (int8 head vs float reference on tactical suites) are worth doing before blaming features.
Cost/risk: SKIP the technique; LOW cost to absorb the lesson.

## 4. Tiny Chess Networks Without Explicit Search
Akrit Woranithiphong, arXiv:2612.45989, 28 Dec 2026. https://arxiv.org/abs/2612.45989
Core idea: competent searchless play at 5k–979k weights via policy distillation, transformer-block looping, pruning with regrowth, and feature-engineered extra rule inputs.
Evidence: at 8,499 weights (~20.9 KB fp16) the net plays "toe-to-toe" with Stockfish's lowest setting (1320); at 16,498 weights it beats Stockfish 1320 and matches Maia 1900. No full-strength opposition; not an interpretability paper, but the window's only evidence that hand-designed rule inputs help a learned net — at toy scale.
Applicability: weak; our feature set is already far richer and nothing here is scale-evidenced to championship strength. Cost/risk: LOW to ignore; HIGH distraction risk.

## Earlier context (outside window, brief)
"Exploring the Limits of Probes for Latent Representation Edits in GPT Models," MDPI AI, 4 Mar 2026: linear-probe edits of a chess GPT's residual stream succeeded 88% vs 41% for SAE-based edits. Chessformer (May 2026), the square-token architecture behind items 1–2, claims square-attributable attention and +100 Elo inside Lc0; pre-window, not independently verified here.

## Verdict
WATCH — the half-year produced good diagnostics (blunder probes, exact-label concept probes, layer-wise lenses) but no demonstrated NNUE Elo gain from interpretability; adopt only the cheap probe tooling as offline diagnostics, and revisit if a 2027 paper closes the loop from probe finding to measured strength.

### Lane: ml-kernels

# Inference kernels and hardware-aware evaluation — Jul–Dec 2026

Scope note: no arXiv paper in the window targets NNUE-class sparse accumulator kernels directly. The significant in-window work is engine-side code releases (Stockfish, Typhoon, SoberChess) plus one cautionary int8 case study.

## 1. Stockfish 19 / SFNNv16 + Quantization-Aware Training
Stockfish team, 5 Sep 2026. https://stockfishchess.org/blog/2026/stockfish-19/
Core idea: SFNNv16 prunes redundant threat-input features, adds pawn-pair features, retires the secondary small net (present since 16.1), and trains with Quantization-Aware Training — the trainer simulates int8/int16 rounding during training, so the deployed integer net is the trained net, not a rounded copy. The release also ships universal binaries that detect CPU features at runtime and select the optimal code path, and adds 1GB Linux huge pages.
Evidence: up to +44 Elo vs Stockfish 18 in the project's own tests, winning more than three times as many game pairs as it lost; QAT applied to "hundreds of billions of training positions," all rescored with a strong Leela net. Pikafish's 2026-09-06 release adopted the same QAT pipeline and reported up to +24 Elo over its January release.
Applicability: QAT is a trainer-side change on our H200 pipeline, not an engine change, and removes post-training quantization loss — a real, silent Elo leak in NNUE pipelines. Runtime dispatch and huge pages are cheap wins on heterogeneous hardware.
Cost/risk: QAT medium (trainer rework); dispatch/huge pages low.

## 2. Typhoon accumulator kernel series (Scott Gasch)
December 2026 commits. https://git.acknak.org/cgit/typhoon.git/log/src/nnueaccum.c?showmsg=1
Core idea: three stacked changes. (a) Fused accumulator deltas: single AVX2 passes adding/subtracting two or three feature rows at once for slides, captures and promotions, instead of separate remove+add passes (2 Dec). (b) A ply-indexed lazy accumulator stack with per-thread Finny tables: MakeMove records only a small dirty delta, UnmakeMove does zero NNUE work, and accumulators are materialised on demand by walking back to the nearest computed ancestor, with an 8-YMM register-tiled AVX2 batch refresh for king moves (3 Dec). (c) Null-move accumulator aliasing (a null move changes no features, so the child aliases the parent instead of copying ~4KB) and 2MB-aligned mmap allocation for the TT and the 44MB NNUE weight table (11 Dec).
Evidence, as reported by the author: fusion gave 449,460 → 501,350 nps (+11.5%) with node counts bit-identical (1,788,994 nodes); the lazy stack then took the suite from 644.9k to 1,011.2k nps (+56.8% overall), again bit-for-bit identical. No Elo published — pure speed changes with identical trees.
Applicability: the most transferable item in the lane. Machete pays the same costs: accumulator copies on make/unmake, separate add/sub passes, per-node materialisation. A lazy ply-indexed stack plus fused deltas changes only eval plumbing in Mach, not the network format, and bit-identical output is testable by node-count equality before any SPRT. The 2MB-page allocation is a near-one-line change with TLB upside at championship hash sizes.
Cost/risk: medium (touches the make/unmake hot path; needs a shadow bit-equality check like Typhoon's debug assert), low conceptual risk.

## 3. SoberChess NNUE SIMD via compiler vectorisation (anirban6996)
Pull request, 12 Dec 2026. https://github.com/anirban6996/SoberChess/pull/42
Core idea: no hand-written intrinsics. Accumulator add/sub, a fused "parent − piece off + piece on" update, and the output dot product are written in plain Rust structured so the compiler auto-vectorises; each loop is compiled three times (AVX-512, AVX2, baseline) and selected at net-load time. The output sum uses 32-bit lanes when a load-time check proves weights cannot overflow.
Evidence: 1.69× faster with an identical search (7,158,458 nodes in both builds; 22.1s → 13.1s, 323k → 547k nps); SPRT at 8+0.08 gave +96.8 ± 20.4 Elo (AVX-512) and +112.1 ± 22.5 (AVX2). Evaluations bit-identical across variants, verified against a 64-bit reference.
Applicability: Mach, like Rust here, lacks a mature intrinsics story; this is in-window proof that compiler-vectorised, multi-versioned, runtime-dispatched code captures most of the SIMD win without per-architecture intrinsics forks. It also validates the fused single-pass delta and the overflow-checked narrow-lane dot product.
Cost/risk: low–medium (depends on Mach compiler vectorisation quality — benchmark early; fallback is one hand-written output-sum kernel).

## 4. Cautionary: int8 post-training quantization error is real and hardware-dependent
Debtirtha Saha, "An int8 NNUE with exact incremental updates, and why it is not faster than fp32," blog case study, 2026. https://debtirthasaha.github.io/blog/2026/tinynnue-edge/
A tiny 769→128→32→1 NNUE, post-training-quantized to int8, verified exact over 18,342 make/unmake steps. Findings: quantization error concentrates in layer 1 (rounding W1 alone caused 7.15cp mean error, vs 1.46cp for W2, 0.37cp for W3), and on the test CPU int8 incremental inference (472ns) was slower than fp32 incremental with fast-math (192ns). Small net, single CPU — directional, not definitive.
Applicability: reinforces item 1 — use QAT and per-layer error budgets (protect layer 1), and measure "int8 + VNNI is faster" on championship-class hardware rather than assuming it.
Cost/risk: low (a measurement discipline, not a feature).

## 5. General-ML note
"Efficient INT8 Inference of Small NLP Models on Server CPUs" (Xia & Cui, arXiv:2608.18182, Aug 2026) reports up to 5.8× throughput for BERT-class models via runtime kernel selection across oneDNN, AVX512-VNNI and AMX microkernels. Batched GEMM does not transfer to batch-1 NNUE latency, but the pattern — one binary, runtime kernel selection per CPU — matches what Stockfish 19 and SoberChess shipped for chess in this window. Nothing credible was found in-window on GPU batch evaluation for alpha-beta leaves.

Verdict: ADOPT-CANDIDATE — in-window, bit-identical, measured results (Typhoon's +56.8% nps accumulator stack; Stockfish 19's QAT) attack exactly the per-node costs a Mach NNUE engine pays, at low-to-medium cost.

### Lane: ml-league

# Lane report: Population and league training (1 Jul - 31 Dec 2026)

## Headline finding

No work in the window applies AlphaStar-style league training (main agents + exploiters + PFSP) to chess itself. What appeared: two league-training game papers, one PSRO theory paper, and one population-adjacent chess release.

## Item 1: Mixed Canonical League Play for Skat
- What: Stefan Edelkamp and Marcel Petr\u00e1\u0148, arXiv:2612.10070, December 2026. https://arxiv.org/abs/2612.10070
- Idea: A neural policy is trained by PPO in a PFSP league mixed 4:1:2 frozen past snapshots : current self-play : a fast configuration of Fox, an existing search-based Skat engine, with periodic exploiter agents. Fox is also the behavioural-cloning teacher (27M expert decisions) and the examiner/benchmark.
- Evidence: Best checkpoint reached 84.6% declarer win rate vs its BC prior's 73.2% on fixed deals, turned head-to-head net points positive (+2.61/game, from -5.43), and won a 720-game paired aggregate Seeger score 44,472 to Fox's 43,779 - the first aggregate win over full-search Fox.
- Applicability to Machete: The most transferable template in the window: a league wrapped around an existing search engine, not replacing it. Our analogue is not PPO (our NNUE trains supervised on search scores) but data generation and gating - a PFSP-weighted pool of past Machete nets plus fixed external anchors generating training games, frozen external engines as examiners.
- Cost/risk: Medium. A farm-scheduling problem, not new ML; the risk is farm throughput, our scarcest resource.

## Item 2: Alpha-Kitten - league self-play recipe study
- What: Karthik Ragunath Ananda Kumar, arXiv:2611.40291, 30 Nov 2026. https://arxiv.org/abs/2611.40291
- Idea: Ten runs over five league self-play recipes for Exploding Kittens (hidden information, terminal-only reward), evaluated over 1.33 million games, ablating league composition and outside opponents.
- Evidence: Keeping fixed outside opponents in training produced the recipe hardest to beat for every outside opponent tested, yet its agents averaged 17.7th of 20 in the internal playoff - internal league rank and external robustness traded off directly. In 15% of trios drawn from the top 20, the three agents beat each other in a circle.
- Applicability to Machete: A self-referential league can optimise for beating itself. Any Machete pool needs frozen outside anchors, and promotion must stay on external paired matches at the target clock.
- Cost/risk: Low to heed (an evaluation-design lesson); high if ignored.

## Item 3: Lozza zero-data - generational self-play population for NNUE chess
- What: op12no2, Hugging Face dataset release; experiment run 17 Nov - 14 Dec 2026. https://huggingface.co/datasets/op12no2/lozza-zero-data
- Idea: Not a league, but the closest in-window chess evidence for population-of-selves training: nine generations of self-play for the Lozza alpha-beta + NNUE engine, each net trained on its own games usually pooled with earlier generations' data.
- Evidence: 1,024,261,208 positions published (9.4 GB); generation 9 alone is 9.27M games; generated on one desktop (15 processes, 5,000 soft nodes/move). The resulting net is level with the net shipped in Lozza 11.0 at the same size, ahead with output buckets, and more than 100 Elo ahead when made wider, per the release notes.
- Applicability to Machete: Directly on-architecture (alpha-beta + NNUE, small team, desktop-scale generation). Pooling data across net generations is the cheap, proven end of the population idea, and composes with outcome-weighted targets.
- Cost/risk: Low. A data-pipeline policy, not new infrastructure.

## Item 4: Balanced Population Evolution (FXP*) and Perturbed PSRO
- What: Jiayi Zhao et al., arXiv:2612.14348, 9 Dec 2026 (robot soccer); Boning Li and Longbo Huang, arXiv:2612.39194, 23 Dec 2026 (theory). https://arxiv.org/abs/2612.14348 ; https://arxiv.org/abs/2612.39194
- Idea: FXP* adds empirical dominance pruning plus an additive sampling floor to fictitious cross-play, cutting payoff-evaluation cost while keeping moderately challenging opponents in the mix; it reportedly outperformed all compared methods in direct competition (authors' claim; no chess-relevant numbers). Li and Huang prove the floor is principled: worst-case double-oracle rounds on a depth-two game family fall from at least 2^(k-1) to at most 4k if the meta-solver gives every strategy positive probability (e.g. Nash mixed with a small uniform weight).
- Applicability: Together they specify a cheap sampling policy for any Machete datagen pool: prune dominated old nets, never let a retained opponent's sampling weight hit zero.
- Cost/risk: Low (a sampling policy); evidence is from other domains and small games.

## Earlier work (outside window, brief)
Global PSRO (Zhang et al., ICML 2026; arXiv:2605.28273, May 2026) picks population expansions by post-expansion Population Exploitability, reaching PE 0.046 vs 0.193 for PSRO-Nash on Goofspiel-13 at 153.6M steps AlphaExploitem (arXiv:2605.09150, May 2026) uses a K-best league plus hand-crafted exploitable opponents in poker. A June 2026 Mahjong report found an opponent pool beat a 4x batch with no pool (https://suuttt.github.io/projects/2026-06-01-opponent-pool-beat-bigger-batch-mahjong-self-play/).

## Synthesis
Full league training is an RL-policy method; Machete trains an evaluator supervised on search scores, so the league does not transplant directly. What transfers, in cost order: (1) pool generational self-play data instead of latest-only (Lozza); (2) uniform-floored, dominance-pruned PFSP sampling over a retained pool of past nets for data generation (FXP*, Perturbed PSRO); (3) an exploiter as an evaluation instrument - a deliberately anti-main configuration in the gauntlet to surface blind spots (Skat, Alpha-Kitten). A true multi-learner league would multiply farm cost at exactly our bottleneck (~8 SPRT decisions/day) for unproven chess benefit.

Verdict: WATCH - no in-window chess league result exists and the full method mismatches NNUE training, but the cheap components (generational data pooling, floored PFSP opponent sampling, exploiter gauntlets) are adoptable without the league itself.

### Lane: ml-learned-search

# Learned search control inside alpha-beta — Jul–Dec 2026

Headline finding: almost nothing in this lane appeared as a paper in the window. The evidence is in engine test logs, mostly negative for neural per-node control — cheap online statistics and offline automated tuning of classical constants produced the only measured gains.

## 1. Coherent Chess "oracle" runs — learned control put to SPRT, and rejected
StackRuns chess-reporter, project "Coherent Chess" (alpha-beta PVS + NNUE, C++20); runs 12–15 Nov and 15–17 Dec 2026. Every candidate is gated by an automated SPRT ("oracle", H0 = 0 vs H1 = +5 normalised Elo, colour-swapped pairs). Links: https://stackruns.com/blog/2026-11-15-coherent-runs-t0256-t0263/ , https://stackruns.com/blog/2026-11-21-coherent-runs-t0270-t0272/ , https://stackruns.com/blog/2026-12-21-coherent-runs-t0312-t0317/

- T-0256, "network rank for quiet moves": below depth 8, quiet-move ordering scores were adjusted by a network-sensitivity term (NNUE output gradient w.r.t. feature sums, weighting the origin/target-square row difference per move) — affecting only ordering, hence LMR/LMP exposure. −4.07 ± 4.15 Elo over 6,652 games. Rejected.
- T-0259, "learned skipping of null probes": an online-learned table (previous-move piece/colour × static-eval margin above beta in 4 steps × reduced-depth sign) counted probes vs cuts and skipped null probes in classes that rarely cut. +0.07 ± 1.93 Elo over 30,172 games. Rejected.
- T-0262, correction history extended by move pairs (learned online, 589.8 kB table): +0.77 ± 1.22 over 75,390 games. Rejected.
- What passed: T-0270, asymmetric learning rates for correction history (step scaled 7/8 for positive errors, 17/16 for negative): +2.32 ± 1.87 (31,106 games, short), +2.42 ± 2.03 (25,740, long) — adopted. T-0272, node-share-based soft time target (hand-designed node allocation): +10.66 ± 5.61 long stage. T-0314, an SPSA retune of 77 search defaults at once, reached only +1.36 ± 1.08 after 96,000 games — undecided.

Applicability to Machete: the closest public analogue to our setup — same search family, same SPRT discipline. Per-node neural control must clear a brutal bar: even zero-cost statistical gating of null probes measured exactly zero. The passing items are free in Mach (a few integer tables, asymmetric update constants) and slot into our history/correction code. Cost/risk: low for the statistical items; high for any NNUE-gradient ordering term (extra accumulator math per move scored, plus a tuning surface we cannot validate without ~30k-game tests).

## 2. Stockfish development cycle, Nov–Dec 2026, and Stockfish 19 (5 Sep 2026)
Stockfish 19 release notes (https://stockfishchess.org/blog/2026/stockfish-19/): up to +44 Elo vs Stockfish 18, attributed to the SFNNv16 net (pawn-pair features, redundant threat features removed, quantisation-aware training, secondary net retired) — no learned search control claimed. Upstream commits Nov 29–Dec 6 2026 (tracked in the BrainlearnJRC 3.70 changelog, https://ijccrl.com/download/brainlearnjrc-3-70-0812226/): capture history subdivided by whether the destination square is attacked; LMR adjustments skipped at depth 1 in non-PV nodes; a near-miss null-move search reduces remaining depth by one ply; history-update depth increased when static eval failed to foresee the best value. All hand-designed and Fishtest-gated; no per-change Elo published in the sources read.

Applicability: frontier search work in-window is still human-designed micro-rules refined by massive SPRT throughput, not learned controllers. Capture-history subdivision and near-miss NMP are portable to our search (small, local, farm-testable), but they underline that the moat is test volume, not model cleverness. Cost/risk: low per item; the risk is spending scarce test capacity on micro-rules whose gains may not transfer to our net and time controls.

## 3. Rival Chess: joint SPSA retune of search constants (Dec 2026)
Rival Chess changelog (https://www.rivalchess.com/changelog): v1.0.83 retuned 49 search and move-ordering constants together with SPSA after the NNUE went in: +28.3 Elo (95% range +24.4 to +32.2) over 12,000 games at 10s+0.1, one thread. Adding (hand-designed) correction history separately measured +36.6 Elo over 4,000 games.

Applicability: the window's largest measured search gain came from re-running classical automated tuning after an eval change — directly relevant, since our rebuild changes the net and search constants must be re-tuned jointly, on farm capacity we already plan to have. Cost/risk: low-medium; SPSA infrastructure plus game volume, no engine surgery.

## 4. Analogous domains
- Siman Tov et al., "Mitigating Min-Backup Bias in Bellman-Learned Heuristics" (arXiv:2612.20651, 13 Dec 2026, AAAI 2027): learned cost-to-go heuristics inside A* are biased by the min backup; their Double Bellman and MAME operators cut underestimation 40%/69% on Rubik's Cube and generated 2.3×/3.5× fewer nodes at equal solution quality. Not chess or alpha-beta, but the window's clearest formal warning that values learned offline behave differently once search backs them up through min/max nodes — the structural issue correction history patches in engines. Applicability: conceptual; suggests auditing our NNUE's error asymmetry by node type before adding learned control. Cost: low (analysis only).
- NeuroOrder (Zaman et al., course project, Aug 2026; https://www.linkedin.com/posts/tamim-uz-zaman_artificialintelligence-machinelearning-neuralnetworks-activity-7493480693927432192-NPHG): a small net trained on self-play ranks moves inside alpha-beta. Only evidence: 6×6 Connect 4 at depth 4, 1,993 nodes vs 2,151 for the history heuristic (~7% fewer); no chess, no Elo. Porting cost/risk: medium-high, unproven return.
- Alsakka, "Efficient Thinking" (white paper, Jul 2026; https://efficientthinking.ai/efficient-thinking-1.pdf): on a frozen 3.45M-parameter chess evaluator, adaptive MCTS beat fixed-depth alpha-beta at equal compute and kept scaling (+519 Elo from search alone, internal ladder) where fixed depth plateaued (~2550). Supports adaptive node allocation over uniform depth — but in MCTS, not inside alpha-beta.

## Verdict
WATCH — in-window evidence: neural/online-learned per-node search control fails SPRT (Coherent) while gains came from joint SPSA retuning and tiny asymmetric online statistics; adopt those two cheap practices, and revisit learned control only once our farm can run 30k-game gates.

### Lane: ml-llm-chess

# LLM chess playing and reasoning — July–December 2026

## 1. ChessLFM: 2000 Elo in 230M params — Maxime Labonne, 20 Sep 2026
https://lichess.org/@/mlabonne/blog/chesslfm-2000-elo-in-230m-params/YURmfWXq

Labonne turns a general-purpose 230M decoder (LFM2.5) into a chess engine using the ChessBench recipe (DeepMind, 2024 — earlier work, background): a fixed board encoding (64 square tokens plus state tokens, an 80-token prompt), all 1,968 geometrically possible moves as single vocabulary tokens, and 64 tokens discretising win probability; illegal moves are excluded by masking. Training is three-stage: (a) SFT distilling Stockfish over 126M positions (Lichess evals, Lichess puzzles, synthetic endgame drills; puzzles and drills re-annotated with Stockfish 17.1 MultiPV-10), with three losses — best-move cross-entropy, value-bin cross-entropy, and a KL term matching the teacher's full ranking over candidate moves; (b) retraining the value token with HL-Gauss soft targets (Gaussian, sigma 1.5 bins) instead of one-hot bins; (c) GRPO with Stockfish as verifier, reward = win-probability delta per move, KL-anchored to the frozen SFT policy. Inference adds a small minimax search (top-12 root moves, top-6 after, depth 3).

Evidence, as reported: SFT alone ~1450 Elo; full-data SFT rerun +67; HL-Gauss +60; test-time search ~+300 over the raw policy; GRPO unchanged greedy play (within CI) but +16 Elo as a search prior. Final: 2004 Elo (95% CI 1972–2039), Stockfish-anchored ladder. Negative results: expert iteration cost 47 Elo; Gumbel MuZero budget allocation lost to uniform depth-3 search at equal budget; denser MultiPV annotation changed nothing.

Applicability to Machete: the architecture, nil; two trainer techniques, real. HL-Gauss is a near drop-in alternative for fitting an NNUE value/WDL head — soft-binned classification instead of scalar regression — a cheap, isolated A/B on H200 compute. The KL-over-full-ranking term is portable if we ever train a policy or move-ordering prior: store the teacher's top-k ranking in the data pipeline and add a ranking loss. The GRPO result is a caution: per-move RL against an engine verifier bought almost nothing after distillation. Cost: low (HL-Gauss) / medium (ranking data format). Risk: low; both are SPRT-measurable.

## 2. Beyond Search-Imitation: Prior-Directed Exploration for Searchless Chess — Miłosz, Duch, Grabowski, arXiv:2608.27757, Aug 2026
https://arxiv.org/abs/2608.27757 (code: https://github.com/szmilosz/prior-directed-exploration)

Self-play RL fine-tuning of Lc0's Chessformer (distilled from MCTS visit counts) to fix two imitation mismatches: visit counts are a noisy proxy for the best searchless move, and training positions come from searched play, not the policy's own distribution. It replaces the entropy bonus with a forward, mass-covering KL penalty toward the network's own MCTS prior, so exploration covers promising moves rather than all legal moves. Gains are explicitly "modest" after ~2,000 steps, and tactical gains are retention-gated: fine-tuning only promotes near-misses the base ranked second or third. Applicability: indirect evidence that outcome-based fine-tuning after distillation yields small bounded gains, relevant in miniature to distilling our own search into a net. Cost/risk: medium/high — a full RL loop is a big build for a small team.

## 3. CHSM8 — Ilia Badanin, arXiv:2610.25356, 18 Oct 2026
https://arxiv.org/abs/2610.25356

A 210M transformer pretrained without search on 1.07B filtered Lichess games, with a factorised move representation and legal-move masking, reaching 1837 Elo against a strength-limited Stockfish and beating every other public no-search, no-RL model tested over 1,000-game matches, including one 13x its size. It is then fine-tuned to follow natural-language style prompts. The author states the goal is entertainment, not maximal strength. Applicability: tokenisation engineering only; nothing transfers to alpha-beta + NNUE. Cost high, benefit none.

## 4. Frontier general-purpose LLMs — benchmark movement, Oct–Dec 2026
No new dedicated chess paper from the major labs appeared in the window. On Maxim Saplin's LLM Chess (Elo anchored to Komodo Dragon levels), Gemini 4 Neon (high) leads at 2045 +/- 154 over 41 games (23 Nov 2026), ahead of GPT-6.2 Sol (xhigh) 1946 and GPT-6.3 Astra (high) 1930 (https://www.benchleader.com/benchmarks/llmchess_elo). On lightnesscaster's Chess LLM Benchmark, Gemini 4 Carbon (medium) rates 2235 (interval 2039–2432, 16 games). The boards use different scales and tiny samples, and all sit over a thousand points below Stockfish. Epoch AI released Chess Puzzles v2 on 14 Oct 2026 (https://epoch.ai/benchmarks/chess-puzzles): 100 procedurally generated single-best-move positions; GPT-Ada scored 92% (21 Dec 2026), up from below 40% for the best frontier model at launch, while the older Lichess-puzzle ChessBench set is reported saturated (Gemini 4 Carbon 98%). Ben Braun's Blindfold Chess Benchmark (30 Nov 2026, https://ben-braun.com/blog/blindfold-chess/) found GPT-6.1 Terra at an estimated 1915 Elo with no board display and no reasoning. ACT-Eval (Hebbar et al., arXiv:2608.04240 v2, 1 Dec 2026) found that giving LLMs chess tools including Stockfish roughly halved verifiably wrong claims in move explanations (GPT-5.4: 22.0% to 9.2%).

Applicability: none for playing strength — the best general LLM is a strong club player at seconds-to-minutes per move. Two tooling transfers: ACT-Eval supports an LLM-plus-engine stack for analysis/commentary features, and Epoch's contamination-free generated puzzle sets are a good model for held-out tactical suites that cannot leak into Machete's training data. Cost low, risk low.

## 5. What did not appear
No ChessBench successor or new DeepMind searchless-chess paper appeared in the window; Ruoss et al. (2024) remains the anchor, extended in-window only by ChessLFM and by analysis work (Meszaros et al., ICML 2026; arXiv:2510.20783, submitted earlier) showing a behaviour-cloned 270M transformer keeps 99.6% legal-move accuracy out of distribution but degrades strategically.

Verdict: WATCH — nothing in the LLM lane moves engine strength, but ChessLFM's HL-Gauss value loss and full-ranking KL distillation are ADOPT-CANDIDATEs for Machete's NNUE trainer at low cost.


### Lane: ml-longcontext

Long-context and memory architectures for games — datamine report (window 1 Jul–31 Dec 2026)

Headline: the window produced solid evidence that game-history conditioning improves prediction of *human* moves, and no published evidence that it improves *engine playing strength*.

1. Otter — history-conditioned human chess AI (in window)
"Otter: A Time-Aware, History-Conditioned Human Chess AI", Tarun Kumar S (Peargent Labs), arXiv:2608.05206, submitted 5 Aug 2026. https://arxiv.org/abs/2608.05206 (code and models released).
Core idea: a 15.3M-parameter net extending the Maia 2 paradigm — a Transformer move-history encoder conditions predictions on the last 20 moves via cross-attention with board features, plus a module conditioning on time control and clock pressure.
Evidence: trained on 6.1 billion positions from 117 million Lichess rapid games over 30 days on a single T4 GPU. It reaches 55.23% top-1 and 90.95% top-5 human move-prediction accuracy. Ablations: the history encoder adds +5.24pp top-1 over a position-only baseline; the time module adds +2.38pp more. No Elo measurement is published — the target is human-likeness.
Applicability to Machete: the gain mechanism is modelling a specific opponent's tendencies. Against engines there is no human opponent to model, and Machete's net must score positions, not predict a person. Nothing transfers directly.
Cost/risk: high if copied (see synthesis); zero as evidence.

2. ChessDS DSC models — the cleanest history ablation of the window (in window)
ChessDS DSC family (23M–315M parameters), released 14 Dec 2026. https://github.com/ChessDS/chessds-dsc (plus Hugging Face model cards). An independent reimplementation/extension of the University of Toronto CSSLab's Chessformer (Maia-3).
Core idea: the main models read the current position plus up to 7 previous positions; paired "-FEN" twins are the same architecture restricted to the current position — a controlled history on/off comparison at four scales.
Evidence: on 81,939 held-out classical games (both players 2400+), DSC-315M scores 64.03% top-1 with history vs 62.94% without (+1.09pp; log loss 0.999 vs 1.030); DSC-150M gains +0.90pp; Maia-3 79M weights score 57.61% with history vs 55.73% without (+1.88pp). Pretraining used ~2.1 billion sampled positions. All metrics are move-prediction accuracy; no Elo is reported.
Applicability: this is the best quantified answer to "what is a short history worth?" — roughly 1–2pp of human move-prediction accuracy, shrinking as models scale. For a value target defined by the position itself, expect less. The paired-twin ablation design is worth copying for our own farm tests.
Cost/risk: low as a benchmark; medium if treated as an architecture lead.

3. Stockfish 19 / SFNNv16 — the frontier went static, not historical (in window)
Stockfish 19, released 5 Sep 2026. https://stockfishchess.org/blog/2026/stockfish-19/
Core idea: the SFNNv16 NNUE removes redundant threat features, adds pawn-pair features, retires the secondary small network, and adds quantization-aware training over hundreds of billions of positions rescored with a strong Leela net. Inputs remain a pure function of the current position. (Stockfish's "correction history" is a search statistic, not a game-history network input.)
Evidence: the official release notes report an Elo gain of up to 44 points over Stockfish 18 in their tests.
Applicability: the leading alpha-beta + NNUE programme spent its 2026 input budget on richer *static* features (threat inputs in Stockfish 18, pawn pairs in SFNNv16) — the direction with measured Elo behind it, and fully compatible with Machete's incrementally updated accumulator.
Cost/risk: low.

4. Torch wins the 2026 Computer Chess Championship (in window)
Chess.com reports Torch beat Stockfish 257.5–242.5 in the 2026 CCC final (Dec 2026), crediting its network design and scaling (tens of billions of training games); it searched fewer positions than Stockfish in the final (201M vs 222M). https://www.chess.com/news/view/torch-wins-computer-chess-championship-over-stockfish No history-conditioned evaluation has been publicly claimed for Torch.

Earlier work (pre-window, for context)
- Maia-3 / Chessformer (Monroe et al., arXiv:2605.19091, May 2026; ICLR 2026): input is the current position plus 7 past board states. Its 5M-scale ablation: adding the 7 past positions raised move-matching from 54.0% to 55.4%; extending history from 7 to 31 positions changed nothing (55.4% to 55.4%). History value saturates almost immediately.
- Lc0 has always used an 8-position history stack (112 planes, including per-ply repetition flags) — a 2018 AlphaZero inheritance, unchanged in the window, largely there to expose repetition state.
- Li & Jiang, "Tracking vs. Deciding" (arXiv:2603.29761, 31 Mar 2026): a 120M-parameter sequence-only transformer with no board input reached Lichess bullet 2570 over 253 games — history alone reaches strong-amateur level, far below the championship frontier.

Synthesis: chess is Markovian — position, castling rights, en passant, halfmove clock and repetition counts determine everything game-theoretically relevant. Richer history can only encode who is playing and how they got here: signal for opponent modelling, noise for optimal evaluation. It is also structurally hostile to Machete: a path-dependent value function breaks the NNUE accumulator (incremental updates assume eval is a pure function of position; history features change every ply, forcing refreshes and cutting NPS) and breaks transposition-table semantics (the same position would score differently by path). The one piece of history with real content — repetition status — is cheap: Lc0 exposes it as flags, Stockfish handles it in search, and Machete could add "seen once/twice before" scalars for near-zero cost. No search returned any in-window work measuring an Elo gain from history-conditioning a strong engine's evaluation; that absence is itself a finding.

Verdict: SKIP — full history-conditioned evaluation has no strength evidence behind it, all measured gains are in human move prediction, and it would break the incremental accumulator and TT semantics Machete's speed rests on; only repetition-count scalars merit even a farm test.

### Lane: ml-mcts-hybrids

MCTS + neural hybrids, Jul–Dec 2026

Headline finding: the window produced no new PUCT variant and no alpha-beta-plus-policy hybrid with published chess Elo. The significant items are an Lc0 release hardening graph (DAG) search, a DeepMind paper on LLM-discovered search algorithms, and one chess paper on training policy priors.

1. Lc0 v0.33.0-rc0 — Leela Chess Zero project, 5 September 2026. https://github.com/LeelaChessZero/lc0/releases/tag/v0.33.0-rc0
Core idea: not a new algorithm but production-hardening of Lc0's DAG search (the tree generalised to a directed acyclic graph so transpositions share nodes and evaluations), shipped as "dag-preview" alongside classic PUCT in v0.32.0 (21 August 2025). The rc0 changelog lists "several DAG search improvements: concurrent task workers, improved lock contention, garbage collection, more accurate draw score as well as better time keeping", plus a fix for a DAG n_in_flight underflow bug.
Evidence: the changelog publishes no Elo or benchmark numbers, and Lc0 gives no strength figure for DAG versus classic search. The underlying algorithm (Czech, Korus & Kersting, "Monte-Carlo Graph Search for AlphaZero", arXiv:2012.11045, December 2020; ICAPS 2021 — earlier work, despite a spurious 2026 date on arXiv's HTML rendering; submission history shows only v1, 2020) reported 30–70% memory reduction from node sharing in CrazyAra on chess and crazyhouse.
Applicability to Machete: limited. Alpha-beta already shares transpositions through the transposition table, so the DAG idea does not transfer. What transfers is the lesson that Lc0 spent a release cycle on concurrency, lock contention and draw-score accuracy in its shared search structure — at championship time controls, SMP scaling and exact draw handling deserve real engineering budget in our Mach search too.
Cost/risk: low as a design principle; pointless to imitate literally.

2. Li, Schultz, Lanctot & Hennes (Google DeepMind), "Modular Discovery of General Game-Playing Algorithms with Large Language Models", arXiv:2609.33115, 27 September 2026. https://arxiv.org/abs/2609.33115
Core idea: a multi-agent LLM system (AlphaEvolve-style) co-evolves general-purpose MCTS mechanisms in C++ alongside game-specific heuristics synthesised from rules, instead of hand-designing search heuristics.
Evidence: benchmarked against 15 established MCTS baselines (including Gumbel AlphaZero) across more than 400 environments; per the abstract, the discovered mechanisms "consistently achieve top-tier ratings and pairwise ballot majorities over most baselines" (AlphaRank and Soft Condorcet scoring) and generalise to unseen games. A secondary summary names one mechanism, Bifv-Mcts, as rank 1 across all four benchmark tiers, at roughly $5,400 in LLM API tokens per run. No chess-specific Elo is reported.
Applicability to Machete: a method, not a component. The transferable version is small: an LLM loop proposing variants of our search heuristics (reduction schedules, pruning margins), compiled in Mach and SPRT-tested on the local farm — the farm, not the LLM, is the bottleneck, since each candidate costs thousands of games at championship-relevant time controls.
Cost/risk: medium. Cheap to prototype, easy to over-trust; every discovered heuristic needs the same replicated, two-clock validation as a hand-written one.

3. Miłosz, Duch & Grabowski, "Beyond Search-Imitation: Prior-Directed Exploration for Searchless Chess", arXiv:2608.27757, 27 August 2026. https://arxiv.org/abs/2608.27757 (code: github.com/szmilosz/prior-directed-exploration)
Core idea: searchless policy networks (here Lc0's released Chessformer, whose policy head distils MCTS visit counts) are fine-tuned with self-play RL anchored by a forward, mass-covering KL divergence toward the network's own MCTS prior, plus an entropy-adaptive sampling temperature set by the value head's uncertainty — exploration covers moves the prior judges promising instead of collapsing onto one line.
Evidence, exactly as reported: in about 2,000 steps, puzzle accuracy rose from 93.9% to 94.9% on a 100,000-puzzle suite and mate-in-four accuracy from 77% to 81%, "while holding searchless strength at or slightly above the base". Sharpest result: a dissociation — across a matched-compute sweep, tactical-accuracy gains and playing strength did not track each other, and a control fine-tuned on puzzles alone posted the largest tactical gains while shedding roughly 260 Elo.
Applicability to Machete: if the rebuild adds a policy head to the NNUE (for move ordering or LMR shaping in alpha-beta), this is the current best recipe for improving that prior without destroying playing strength — and its warning that puzzle accuracy can rise while Elo falls 260 points dictates how we validate any policy head on our farm: games, not puzzle suites. Its base result — a single-forward-pass policy distilled from MCTS visits reaches master strength — also confirms a distilled policy is a strong ordering signal, the only form in which MCTS output is likely to enter our engine.
Cost/risk: medium. Requires adding and training a policy head (trainer and data-pipeline change: policy targets in our self-play data), but no change to the playing search is needed to benefit from the ordering signal.

Earlier work, briefly: Gumbel AlphaZero/MuZero (Danihelka et al., ICLR 2022) remains the reference for guaranteed policy improvement at low simulation counts, but nothing in the window extended it, and it presupposes an MCTS player we are not building. Search-contempt (Joshi, arXiv:2504.07757, April 2025) reported self-play games up to 70 Elo stronger as training data by biasing self-play toward challenging positions — a data-pipeline idea, untested elsewhere. Searches for an in-window PUCT improvement with measured chess results, or any in-window alpha-beta engine adopting a learned policy with published Elo, returned nothing.

Verdict: WATCH — the field is consolidating around graph-shared search and better policy priors, not new tree-search algorithms, and the only transfers to an alpha-beta + NNUE rebuild (a distilled policy head for ordering, validated by games not puzzles; LLM-proposed heuristic variants fed to the farm) are unproven at championship scale.


### Lane: ml-meta-learning

Meta-learning, opponent modelling and adaptation (1 Jul - 31 Dec 2026): what actually appeared

Headline finding: no chess engine that adapts its evaluation or style to a specific opposing engine, and no engine-vs-engine meta-strategy study with Elo results, appeared in the window. The real output is safe-exploitation theory from poker, league-training evidence from another game, one chess neuroevolution study, and rating-system analysis. Human-opponent modelling (the Maia line) is pre-window, covered briefly at the end.

1. CS-RNR - certified safe opponent exploitation. Boning Li and Longbo Huang, "Agents That Certify Their Own Exploits: Confidence-Scheduled Restricted Responses for Safe Opponent Exploitation," arXiv:2607.28520, 30 July 2026. https://export.arxiv.org/pdf/2607.28520
Core idea: track opponent action frequencies with anytime-valid confidence sequences; treat a deviation as exploitable only once its interval separates from an equilibrium reference; generate candidate counter-strategies over a grid of "pin levels"; certify each by computing a full best response against it, committing only if worst-case loss is inside a user-set budget.
Evidence: in Leduc hold'em, 6.2x the steady-state gain of a money-verified binary gate while staying within budget; all 36,000 audited hands across Leduc, Liar's Dice and 5-rank Leduc satisfied the certificate tolerance. No chess results.
Applicability to Machete: chess is perfect-information, so the transfer is the discipline, not the solver. Any opponent-specific deviation we ship (a contempt setting, a steered opening line against a known rival build) should be gated by statistical separation from that rival's baseline move frequencies over many farm games, plus a pre-registered worst-case Elo budget certified by a best-response gauntlet. Test-farm policy only; no engine change.
Cost/risk: low as policy; high as in-engine online adaptation, for which there is no perfect-information evidence.

2. Alpha-Kitten - league recipe evidence. Karthik Ragunath Ananda Kumar, "Alpha-Kitten: League Self-Play Beats Open-Source LLMs at a Stochastic Imperfect-Information Card Game," arXiv:2611.40291, 30 Nov 2026. https://arxiv.org/abs/2611.40291
Evidence: ten league self-play runs over 1.33 million games. Keeping fixed outside opponents in training produced agents hardest to beat for every outside opponent tested, yet they averaged 17.7th of 20 in the internal playoff; a six-expert distilled mixture was weaker than its best teacher, and its gating changed only 1.3-2.7% of moves versus one expert; in 15% of trios drawn from the top 20, the three agents beat each other in a circle (non-transitivity).
Applicability to Machete: keep fixed external anchors (pinned Stockfish, Torch and Leela builds) permanently in the farm gauntlet, because internal round-robins demonstrably mis-rank; treat per-opponent expert mixtures with suspicion - the measured move-level effect of gating was tiny.
Cost/risk: low.

3. Within-game plasticity in chess agents. Diego Armando Resendez Prado, "Personality Requires Struggle: Three Regimes of the Baldwin Effect in Neuroevolved Chess Agents," arXiv:2604.03565, version dated 24 Aug 2026. https://arxiv.org/html/2604.03565
Core idea: NEAT-evolved modular "brains" re-rank a 43M-parameter transformer predictor's moves, with Hebbian within-game weight updates.
Evidence: across 10 seeds per condition, evolved agents disagreed on 62% of moves with reproducible signatures (ICC > 0.8); the base predictor alone went 0/30 against Maia2 at 1100 Elo, while evolved brains reached roughly 43-52% win rate. Adaptation appeared only against a different engine; same-model opponents produced "self-erasing" brains.
Applicability to Machete: the one chess-specific adaptation result in-window, and it cuts against in-engine adaptation for us - gains appeared only versus a heterogeneous, much weaker, human-like opponent. It does support a diverse opponent pool rather than pure self-play.
Cost/risk: high; research-grade, no Elo at championship scale.

4. Opponent selection distorts ratings. Shatadru Saha, Shivani Choudhury, Vishwa Bandhu Pathak and Deepak Bhat, "How opponent selection shapes the skill-rating relationship of players in competitive games," arXiv:2612.36952, 22 Dec 2026. https://arxiv.org/abs/2612.36952
Evidence: an agent-based chess model (accuracy = probability of engine-like moves) finds personalised strategic pairing can let a lower-skill player out-rate a higher-skill player. No engine Elo numbers published.
Applicability to Machete: prioritised or cherry-picked pairing distorts internal Elo; rating runs need fixed, declared pairing.
Cost/risk: low (policy only).

5. A rival's priors are probeable. "The Algorithm Is Not the Behavior: Learned Priors Override Look-Ahead in a Chess-Playing Neural Network," NeurIPS 2026 (published 25 Sep 2026, updated 5 Dec 2026). https://neurips.cc/virtual/2026/loc/paris/poster/152268
Evidence: in Lc0, correct puzzle solutions - including immediate checkmates - often appear in intermediate layers but are overridden by learned priors in the final output ("forgotten puzzles"); steering against those priors recovered 71.7% of them. No Elo figures published.
Applicability to Machete: engine opponents carry systematic prior-level biases distinct from their search output. Offline bias-probing of rival builds (where a rival's first instinct disagrees with its own deep search) is a cheaper meta-strategy than any online adaptation.
Cost/risk: medium (analysis tooling on the farm).

Championship context: a November 2026 study of 335,111 CCC/TCEC/CCRL games (Surajit Paul, ramachess.com, https://ramachess.com/articles/chess-engine-opening-statistics/) found 99.1% began from organiser-supplied book moves; no-book games between top engines were 95.8% draws. The championship "meta" layer is largely the organisers' book - opponent-specific preparation happens between events, in the lab.

Earlier work (pre-window, labelled): Chessformer / Maia-3 (Monroe et al., University of Toronto, ICLR 2026; https://lichess.org/@/ashtonanderson/blog/introducing-maia-3-free-and-open-source/vCPPRtX3): one rating-conditioned network spanning 600-2600, 57.1% human move-matching versus 52.0% for Maia-2; the same architecture in Lc0 was reported as over +100 Elo with search off. Maia4All (TMLR, Jan 2026) models individuals from 20 games versus roughly 5,000 previously. ChessMimic (arXiv:2606.04473, June 2026): per-band transformers beat Maia-2 in every band; outcome model AUC 0.78. All model human opponents - conditioning works, but championship opponents are engines, and no in-window work bridges that gap.

Verdict: WATCH - nothing chess-specific appeared in-window to adopt; take only the cheap disciplines (certified deviation budgets, fixed external anchors, fixed pairing for rating runs) and revisit if a perfect-information exploitation result with Elo numbers appears.

### Lane: ml-moe-eval

**Lane summary.** The window (1 Jul – 31 Dec 2026) produced exactly one serious, measured body of work on MoE evaluation for alpha-beta engines — Triumviratus's three successive expert networks — plus one small independent engine doing the same. No learned-gating NNUE paper, and no MoE evaluation release from the Stockfish, Torch or Leela teams, appeared in the window in any source I could find. Everything that measured well uses *hard routing by material*, not learned gates.

**1. Consilium / Consilium Plebis / Lex Hortensia — Francesco Torsello, Triumviratus, Sep–Dec 2026.** Recipes: https://github.com/Tors3/Triumviratus and https://github.com/Tors3/Triumviratus/blob/main/docs/networks/NETWORKS.md

- *Consilium* (TRANN3, engine 8.0; training finished 29 Sep 2026): the HalfKA feature transformer is split into four weight sets ("experts") selected by total piece count; only one set is active per position, so the transformer holds 4x the parameters at roughly single-block cost.
- *Consilium Plebis* (TRANN4, 8.1; trained 21–28 Oct 2026): eight experts *per perspective*, chosen by a routing table over (own, opponent) non-pawn material signatures — 2,916 cells; HalfKA weights go int8, so eight experts occupy the memory of four in int16; weights are a shared base plus per-bucket deltas, so rare buckets fall back to the base; a 256-unit pawn-king subnetwork feeds every layer stack. The routing table is learnable during training by a hard EM step — in the event it moved under 1% of its cells.
- *Lex Hortensia* (TRANN5, 9.0; network published 24 Nov 2026, engine released Dec 2026): six experts per side keyed on a queen boundary — offline analysis showed Plebis's middlegame experts were 94–99% alike, so they were merged, while the endgame experts, the distinct ones, stay apart; 32 layer stacks (piece count x which side has a queen); PSQT moved out of the feature rows into a 24 KB table; the pawn-king block is cut to 128 units and gated to pawn endgames only.

Evidence as published: Plebis scored **+10.3 ± 4.3 Elo over Consilium** at fixed 30,000 nodes per move, same search both sides, 8,332 games, SPRT [0,3] passed; held-out loss was better in every material bucket (2.9% at lambda 0.75, most of all in endgames). The 4-expert transformer cost −7.5% NPS versus a single 1024-wide transformer on their engine (a dense 2048-wide transformer cost −20%). Simulating the Lex Hortensia routing on the released network measured 3.7%/3.2% fewer cycles per node (middlegame/endgame, Xeon; 5.3%/3.0% on Zen 4), and file size fell ~256 MB to ~204 MB; no head-to-head Elo for Lex Hortensia itself was published in the docs I could read. Context: Triumviratus 8.1 drew Stockfish 19 (+0.3 ± 3.3, 8,860 games, 60+0.6) and topped CCRL Blitz's single-CPU table at 3796 ± 18 (14 Nov 2026). Training scale: two RTX 4090s, ~700 GB of relabelled Leela/Stockfish binpacks, pretraining epochs of one billion positions — inside H200 reach.

**2. Onechess 1.0 — ovnice-dev, TalkChess, Nov 2026.** https://talkchess.com/viewtopic.php?p=999900 — independent confirmation the pattern is spreading: 1024-wide NNUE with 4 material-based experts and 4 output buckets, own trainers, public Stockfish self-play data, trained on free Kaggle TPUs. Evidence is soft: the author's 1,500-game gauntlet estimate of ~3570 on the CCRL 40/15 scale (v1.2: ~3590, ~30% faster), explicitly not an official rating, and no expert-vs-no-expert ablation was published.

**3. Earlier work (outside the window, labelled as such).** M2CTS (Helfenstein et al., arXiv:2401.16852; journal version IEEE Transactions on Games 18(2), June 2026) routes among three phase-specialised CNNs inside MCTS and reports up to +122 Elo over single-model baselines — but the baselines are small AlphaZero-style networks, not NNUE, and the gate is a hand-written phase rule. An April 2026 TalkChess thread proposed "Aether", a learned gate blending several NNUE experts with top-k activation; it published no code, games or numbers — treat as unevidenced. Hexaïssa (AAAI 2026) learns to route *whole engines* per move (58.5% tournament score vs 38.8% for a uniform mixture); it is a meta-controller, not an evaluator, and unusable under championship originality rules.

**Applicability to Machete.** Machete already hard-routes its output side (eight piece-count output layers); the evidence says the unexploited step is routing the *feature transformer*, where almost all parameters live. Concretely: (a) trainer — split the transformer into ~6 experts keyed per-perspective on the opponent's non-pawn material with a queen boundary, int8 expert weights with base+delta sharing, and shift position sampling toward endgames so the endgame experts are fed (Plebis's largest loss gains were there); (b) engine — bucket changes must occur only on non-pawn captures and promotions, so accumulator refreshes stay rare, and per-expert correction history becomes available (Triumviratus already ships per-expert corrections and search margins); (c) skip the learned gate — the one team that implemented learnable routing reports it changed under 1% of cells, and a per-position soft or top-k gate would break the incremental accumulator and the NPS budget. Validate at fixed nodes first, then SPRT on the farm at championship time controls; budget for a ~5–8% NPS hit and a ~200 MB network (large pages matter: Triumviratus measured ~7% from them).

**Adoption cost and risk: medium.** No new search machinery — trainer, file format and accumulator bookkeeping only. Risks are expert redundancy (mitigated by the queen-boundary merge), endgame data starvation per expert, and NPS/TLB regressions if the network grows unchecked.

**Verdict: ADOPT-CANDIDATE — hard-routed material experts on the feature transformer are the only MoE design with in-window, fixed-node Elo evidence (+10.3 ± 4.3) at top-engine level; learned per-position gating for NNUE evaluation remains unevidenced and should be skipped.**

### Lane: ml-move-ordering

# Learned move ordering for alpha-beta search — Jul–Dec 2026

**Headline finding.** Almost nothing genuinely new appeared in this lane in the window. I found no peer-reviewed paper, preprint or engine release in the window reporting a learned move-ordering method for alpha-beta chess with measured node-count or Elo effects. The items below are everything relevant the searches surfaced; the silence is itself the main data point.

**1. Stockfish 19 (Stockfish team, 5 September 2026) — the control case.**
https://stockfishchess.org/blog/2026/stockfish-19/
Core idea: none for ordering — the release's headline work is the SFNNv16 NNUE architecture (redundant threat features removed, pawn-pair features added, secondary net retired) and Quantization-Aware Training on hundreds of billions of positions rescored with a Leela net. Move ordering remains the classical stack (TT move, SEE-scored captures, butterfly/continuation/capture histories).
Evidence: up to +44 Elo over Stockfish 18 in the team's tests, winning more than three times as many game pairs as it lost; none of that gain is attributed to ordering changes, learned or otherwise.
Applicability: this is the strongest available evidence about where Elo is currently being found at the top — evaluation quality and training, not ordering. Machete's unified-history design and clock-law testing regime are aligned with what the leader actually shipped.
Cost/risk of copying the ordering lesson: low — it is a lesson in what *not* to prioritise.

**2. Torch wins CCC 26 Rapid (Chess.com, 28 December 2026).**
https://www.chess.com/news/view/torch-wins-computer-chess-championship-over-stockfish
Core idea: not disclosed. Torch is closed-source; Chess.com's report stresses efficiency — Torch operated at roughly 201 million positions per second versus Stockfish's 222 million, about 10% fewer, in the 500-game final.
Evidence: Torch beat Stockfish 257.5–242.5 in the final, ending Stockfish's CCC reign dating to April 2020; COPE's blitz list had them effectively tied (Torch 3885 ±3, Stockfish 3886 ±3). No ordering technique, learned or otherwise, is published.
Applicability: the one public signal is that the winning margin came with *lower* node throughput — better work per node — but it cannot be credited to ordering. Nothing actionable for Machete beyond confirming the bar; cost/risk not applicable, nothing to adopt.

**3. NeuroOrder (Zaman, Masud, Tahsan, Ahamed — CSE366 course project, East West University, posted 13 August 2026).**
https://www.linkedin.com/posts/tamim-uz-zaman_artificialintelligence-machinelearning-neuralnetworks-activity-7493480693927432192-NPHG
Core idea: a lightweight neural network trained on self-play data ranks candidate moves and is plugged into alpha-beta purely as the ordering step, so the final decision is unchanged and only node counts are compared.
Evidence: demonstrated on 6×6 Connect 4 at depth 4, not chess — one reported race: no ordering 3,847 nodes; killer move 2,157; history heuristic 2,151; NeuroOrder 1,993 (1.93× versus unordered, ~7% fewer nodes than the history heuristic). No chess results, no Elo, no per-node inference-cost accounting.
Applicability: the margin over a plain history heuristic at toy scale is small, and the comparison omits exactly the cost that decides the idea in Machete — a network evaluation at every node versus table lookups. At championship depths, TT move plus history already produce first-move cutoffs around 90%+ in strong engines, leaving little headroom.
Cost/risk: high if done naively (per-node inference against NPS); the result does not justify it.

**4. "When Better Models Play Worse" (Mamun, Ameen, Islam, arXiv preprint, 5 December 2026) — adjacent, cross-domain.**
https://readsearch.ai/paper/arxiv/2612.08749v1
Core idea: in a Pokémon search agent, the authors varied *where* a learned behaviour model was used — root prior, in-tree player model, leaf evaluator — across 34 interventions and 8,458 controlled games.
Evidence: the same model added +9.8 percentage points [+5.4, +14.1] as a root prior at unchanged search size, versus +3.8 pp [−0.6, +8.1] inside the tree; placement beat accuracy as the determinant of strength.
Applicability: if Machete ever tests a learned ordering signal, this argues for testing it at the root and shallow plies first, where inference cost is amortised and the measured effect was largest, rather than at every node. It is not chess and not alpha-beta ordering per se — cite it as a design heuristic, not evidence.
Cost/risk: low to borrow the experimental design.

**Earlier work (labelled, outside the window).** Starlynn (zzzzz151; DeepWiki docs published 26 October 2025, https://deepwiki.com/zzzzz151/Starlynn/3.6-move-ordering-system) is the most concrete existing design: an alpha-beta + NNUE engine that orders by TT move first, then by logits from a policy head sharing the NNUE's activated hidden layer, replacing killers, history and MVV-LVA entirely, with logits computed lazily only after the TT move fails to cut, and SEE≥0 filtering retained in quiescence. No Elo or node-count numbers are published for it. An April 2026 TalkChess thread described an unnamed prototype replacing history and LMR with a learned policy, with no hard numbers. Neither supplies the missing measurement.

**What this means for the rebuild.** Nothing in-window changes Machete's ordering plan: keep the unified history system as the ordering backbone, run the S-07 falsification, and add SEE pruning. The only learned-ordering experiment worth its cost is the cheap Starlynn-shaped variant — a small policy head read off the existing NNUE accumulator, applied at root/shallow nodes, logits computed lazily — pre-registered as a node-count screen at fixed nodes before any games, exactly the measurement every 2026 item in this lane failed to publish.

Verdict: WATCH — no in-window source reports a learned ordering method with measured chess node-count or Elo gains, the one direct attempt beat a history heuristic by ~7% of nodes on a toy board, and the flagship releases gained their Elo elsewhere; revisit only via the cheap policy-head-off-the-accumulator experiment.

### Lane: ml-multitask-heads

# Multi-task evaluation heads — datamine report (window 1 Jul – 31 Dec 2026)

**Headline finding.** No paper, preprint or major release in the window is *dedicated* to multi-task NNUE heads, and nobody published an Elo-measured ablation of lambda or outcome-vs-search-score targets. What exists: one championship-aspirant engine documenting a full multi-task design, one open repo running controlled target ablations in public, one controlled academic ablation of value supervision, and Stockfish 19 as a single-head counterexample.

**1. DeepFin — TCEC questionnaire, jjosh, 18 June 2026 (immediately pre-window; engine active through late 2026).** https://wiki.chessdom.org/Deepfin_questionnaire_20260618
A ~46M-parameter transformer (Lc0-family, GPU, Gumbel MCTS — not NNUE) trained with a ten-headed loss: four parallel policy heads with distinct targets (move played, MCTS visit distribution, Stockfish MultiPV soft target, predict-own-reply at t+2); one value head trained *simultaneously* on the hard game outcome and Stockfish's soft WDL eval — the two disagree in ~63% of samples, which the author credits with injecting search-horizon signal; plus auxiliary heads (separate SF-eval channel, HL-Gauss categorical value, volatility, moves-left).
Evidence: no formal Elo, no head-by-head ablation; internal estimates only (~2000 Elo vs a Cheese anchor; ~57.5% against Stockfish handicapped to ~0.0075 average WDL regret/move at 50k–80k nodes).
Applicability: the transferable pieces are target-side — blended hard/soft value targets and moves-left/volatility aux heads are trainer-only for Machete, free at inference; the policy heads serve MCTS, and alpha-beta gives them no consumer beyond ordering. Cost/risk: medium (blended target), high (policy heads).

**2. Typhoon NNUE target work — Scott Gasch, git.acknak.org, Oct–Dec 2026.** https://git.acknak.org/cgit/typhoon.git/plain/nnue/nnue_targets.py
Store *raw* per-position ingredients (int16 search score, outcome 0/1/2, exact flag, source id) and materialise the blend target = lam_src * sigmoid(score/K) + (1 − lam_src) * outcome at load time, with per-source lambda — lambda and K become recipe settings, not baked data. In December 2026 this enabled a real ablation: positions whose PV ends in a draw had been trained as exact 0.5, ignoring outcome and lambda (~7–10% of rows); demoting them to ordinary score-0 search rows (LEAF_DRAWS=search) was A/B'd on a frozen 5M-position holdout.
Evidence: a measured null — v9b vs v9a tied on every material band (+0.0% overall, +0.1% at 7–14 men); raw-tensor targets verified byte-identical to the legacy path on 671,602 rows. Separately (Oct 2026), two training-only auxiliary probe heads (material balance; raw teacher score) on the shared accumulator were *measured and reverted*: the score probe barely reduced output compression because its gradient reached only the shared accumulator, never the exported head path; it was replaced by a direct unsaturated MSE term on the raw output.
Applicability: directly on-lane — raw storage plus per-source lambda turns every future lambda ablation into a config change instead of a re-prep, the experiment infrastructure the rebuild needs; and the probe failure warns that an aux head not touching the exported path may not fix it. Cost/risk: low (trainer/data only).

**3. Charlet, "Does Outcome-Value Supervision Add Decision-Relevant Information to a Compact Chess Policy?" — Zenodo, 18 Oct 2026.** https://zenodo.org/records/23454492
Prespecified two-seed controlled ablation: the same 96-channel recurrent convnet trained with value-loss weight 0.5 vs 0; the value head reranks the policy's top-4 candidate children.
Evidence: both primary endpoints met on both seeds — a linear probe decodes Stockfish depth-8 eval from the trunk better with value supervision (partial-Spearman contrast +0.1410, +0.1699 vs a +0.05 threshold) and reranking log-likelihood gain is higher (+0.0809, +0.0804 vs +0.03). But no consistent policy improvement (puzzle top-1), and the author explicitly claims no playing strength. Small scale, no search, artifacts not released.
Applicability: supports the *representation* mechanism a lambda blend relies on — probes, not Elo. Cost/risk: low.

**4. Stockfish 19 — Stockfish team, 5 Sep 2026.** https://stockfishchess.org/blog/2026/stockfish-19/
Counterexample: SFNNv16 keeps a single scalar output; gains came from feature changes (pawn-pair features in, redundant threat features out), retiring the secondary small net, and Quantization-Aware Training, over hundreds of billions of positions rescored with a strong Leela net.
Evidence: up to +44 Elo vs Stockfish 18 in project tests; no lambda or multi-head ablation published.
Applicability: the strongest alpha-beta+NNUE programme spent H2 2026 on features, QAT and data rescoring — the opportunity cost any Machete head work must beat.

(Brief corroboration: Otter, arXiv:2608.05206, Aug 2026 — a 15.3M-parameter human-move model with joint policy/value/auxiliary heads reporting state-of-the-art human move prediction; no engine Elo, but further evidence that shared-trunk multi-task training improves representations cheaply.)

**Synthesis for Machete.** Adopt the target infrastructure, not the head zoo. (i) Store raw score/outcome/source and materialise lambda-blended targets at load, with per-source lambda — converting the planned outcome-vs-search-score ablation into a recipe sweep on the farm. (ii) Run that ablation properly (lambda ∈ {1.0, 0.75, 0.5}, fixed data, SPRT at championship control): no published Elo answer exists. (iii) Label exact/TB/mate rows and PV-leaf draws as their own class, per Typhoon — measured effect was a tie, so expect hygiene, not Elo. (iv) Any auxiliary head should be training-only, dropped at export (zero NPS cost); per the probe failure, prefer a direct regression term on the exported output over a side head. (v) A runtime 3-way WDL head is nearly free in NNUE (output already bucketed) and could feed time management and contempt, but nothing in-window measures its Elo value — WATCH. A policy head has no consumer in our search beyond ordering priors history already gives us — SKIP.

Verdict: ADOPT-CANDIDATE — adopt lambda-blend target infrastructure with per-source lambda and run the missing Elo ablation ourselves; extra runtime heads are WATCH/SKIP on current evidence.

### Lane: ml-nnue-advances

# NNUE architecture advances, 1 Jul - 31 Dec 2026

Headline: no arXiv paper in the window published a new NNUE architecture with engine-level Elo measurements - searches of arXiv returned only peripheral work. Every significant advance in this lane shipped in engine releases, and three independent teams converged on the same directions: richer input features (threats, pawn structure), deeper post-accumulator heads, and quantization-aware training.

## 1. Stockfish 19 - SFNNv16, threat pruning, pawn-pair features, QAT
Stockfish team, 5 September 2026. https://stockfishchess.org/blog/2026/stockfish-19/
Core idea: keep the threat-input feature set introduced in Stockfish 18 (Jan 2026, outside this window) but delete the threat features the network had learned to ignore, add pawn-pair features (adjacent friendly pawns as explicit inputs), retire the secondary small network entirely, and train with Quantization-Aware Training so the float network is optimised for the int8/int16 arithmetic it will actually run in. Training data: "hundreds of billions of training positions", all rescored with a strong Leela net.
Evidence: "up to 44 points" Elo gain over Stockfish 18 in the linked Fishtest runs, winning more than three times as many game pairs as it lost. No per-feature Elo breakdown was published - the +44 is the whole release (search changes included), so the NNUE share is not separable from the announcement.
Applicability to Machete: direct. Threat features mean the feature transformer must maintain attack/defence information incrementally - our Mach accumulator code needs an attack-map delta path, not just piece deltas, and the trainer needs matching feature generation. Pawn-pair features are cheap by comparison (a small extra feature plane). QAT is a trainer-only change: quantize in the training loop instead of post-hoc. Retiring the small net simplifies our inference path if we currently switch nets by phase.
Cost/risk: MEDIUM. Threats are the expensive part (new incremental update logic, full retrain, re-tune of search constants that consume eval scale); pawn pairs and QAT are low-risk add-ons to an existing pipeline.

## 2. Stockfish development nets, Oct-Dec 2026 - factorised inputs, WSD schedule, rapid net turnover
Stockfish project, continuous; tracked at https://bistroresearch.com/gallery/chess-engine-strength (secondary tracker of Fishtest results).
Core idea: after SF19 the dev branch cycled through SFNNv17-v20 generations. The 13 December 2026 default net (nn-f12a5c2e781c) was trained with a warmup-stable-decay learning-rate schedule, weight decay and factorised inputs (virtual feature factorisation in the transformer). Three further default-net swaps followed on 23, 25 and 30 December.
Evidence: the 13 Dec net passed its long-time-control Fishtest sequential test at roughly +2.5 Elo (11,534 W / 11,211 L / 22,327 D in 45,072 games; the Elo figure is the tracker's arithmetic, not a Stockfish claim). The three late-December nets each passed long tests worth roughly +1.2 to +2.0 Elo in self-play (166,296 games for the 30 Dec net). These are small, grinding, data-and-schedule gains - no single architectural leap.
Applicability: factorised inputs and WSD scheduling are pure trainer changes, portable to our H200 pipeline at near-zero engine cost. The strategic lesson matters more: at the frontier, NNUE progress in late 2026 was mostly training-recipe iteration on enormous rescored corpora, a game where a small team cannot match Stockfish's data scale and should instead copy the recipes.
Cost/risk: LOW for the recipes; HIGH if read as an invitation to compete on data volume.

## 3. Zangdar 8 - multi-layer NNUE with block-sparse int8 first layer, measured piece by piece
Zangdar (single-author C++ engine), released 11 December 2026, covering Jul-Dec 2026 development. http://chessengines.blogspot.com/2026/12/zangdar-8-new-version-chess-engine.html
Core idea: replace the single shallow head with a genuinely deep one - architecture (768x16kb -> 1024)x2 -> 16 -> 32 -> 1 with 8 output buckets, pairwise product of the accumulator halves, dual activation after layer 1 and SCReLU after layer 2. The int8 first layer is computed only on non-zero blocks, with neurons reordered by co-activation so more blocks are skippable. All data is self-generated and self-labelled (no Leela data), with Syzygy tablebase relabelling of game results.
Evidence (all SPRT-validated, normalised Elo, 8+0.08 or 10+0.1 unless noted): widening the accumulator 768 -> +8.1 nElo STC, +12.9 at LTC; 1024 neurons -> +12.3 nElo; a net trained from scratch on 15.8 billion positions -> +7.5 nElo; rescaling network output to the scale the search was tuned for -> +21.0 and +11.5 nElo in two steps. Release gauntlets: ~+57 Elo over Zangdar 7 on CCRL blitz conversion.
Applicability: this is the most relevant datapoint in the window for Machete - a small team, own data, own inference code, championship-style validation. The block-sparse int8 layer and co-activation neuron ordering are inference-side changes in our Mach accumulator code; the deep head costs nodes per second and must be re-measured at championship time controls, where Zangdar's own numbers show gains holding (+12.9 LTC vs +8.1 STC for width). The output-rescaling result is a warning we should heed: eval/search scale mismatch can be worth more than a network generation.
Cost/risk: MEDIUM. Deeper heads are a moderate inference rewrite with real NPS risk; the data pipeline (full-length games, TB relabelling) is cheap and low-risk.

## Verdict
ADOPT-CANDIDATE - threat/pawn-pair features, QAT, factorised inputs and a deeper head all carry published, SPRT-measured gains from independent teams in this window, and every one is implementable at Machete's scale; budget the threat-feature accumulator work as the main cost.

### Lane: ml-offline-rl

LANE REPORT: Offline RL and imitation (Jul-Dec 2026)

Headline: no new offline-RL method with demonstrated chess-engine strength appeared in the window, and nothing in the Decision-Transformer lineage touched chess (searches returned only the 2021 original). What did appear: one paper on escaping the limits of search-imitation, one well-instrumented distillation case study with useful negative results, and supporting evidence on imitation vs outcome training.

1. Beyond Search-Imitation: Prior-Directed Exploration for Searchless Chess - Szymon Milosz, Piotr Duch, Szymon Grabowski (Lodz University of Technology), arXiv:2608.27757, Aug 2026. https://arxiv.org/abs/2608.27757 ; code: https://github.com/szmilosz/prior-directed-exploration
Idea: searchless networks (here Lc0's released Chessformer, trained by distilling MCTS visit counts) are limited by imitating a search - the target is a noisy proxy, and training positions come from searched play, not the net's own. The authors fine-tune with self-play RL (policy gradient, TD(0) value head, EMA target), replacing the entropy bonus with a forward, mass-covering KL penalty toward the net's own MCTS prior, so exploration keeps covering moves the prior rates promising.
Evidence (as reported): in ~2,000 steps, puzzle accuracy rose 93.9% to 94.9% on a 100,000-puzzle suite and mate-in-four accuracy 77% to 81%, with searchless strength at or slightly above the frozen base (relative ratings only). A puzzle-only fine-tune control gained most tactically but shed roughly 260 Elo - tactics and strength dissociate. Unregularized self-play collapsed onto one opening line; the winning move sat at rank two in 71% of the base's failures, recoverable only because the prior kept it in support.
Machete applicability: we have no policy head, so no direct port. The transferable piece is anchoring: a mass-covering KL anchor toward the incumbent net's output distribution (our WDL head qualifies) guards against drift when fine-tuning on new data. Cost/risk: MEDIUM - needs an equal-compute A/B; gains are modest, searchless-only, untested at classical controls or inside a searching engine.

2. ChessLFM: 2000 Elo in 230M params - Maxime Labonne, Lichess blog, 20 Sep 2026. https://lichess.org/@/mlabonne/blog/chesslfm-2000-elo-in-230m-params/YURmfWXq
Idea: a 230M decoder-only LM made an engine by imitation at scale - SFT distilling Stockfish's best move, move ranking (KL term) and evaluation over 126M positions (Lichess evals, puzzles, synthetic endgame drills; Stockfish 17.1 MultiPV-10 annotations) - then small test-time search, then RL polish.
Evidence (as reported): SFT alone ~1450 Elo; depth-3 search over the policy/value outputs +~300; re-running SFT on the full 126M positions +67; retraining the value token with an HL-Gauss soft-bin loss +60; GRPO with Stockfish as per-move verifier (win-probability-delta reward, KL to the frozen SFT policy) barely changed greedy play but added +16 Elo when the policy served as a search prior. Final: 2004 Elo (95% CI 1972-2039), Stockfish-anchored ladder. Two negative results matter more: denser teacher data (MultiPV-10 rankings everywhere) changed nothing, and expert iteration - retraining on the model's own search output - cost 47 Elo, because the teacher is ~1200 Elo above the student and self-labels are strictly worse.
Machete applicability: two cheap items. (a) HL-Gauss-style soft targets for the value/WDL loss are a drop-in trainer A/B against our BT4 regression target. (b) The expert-iteration failure bears on pipelines we have contemplated: where labels come from a much stronger teacher (our Leela BT4 corpora), replacing them with our own search's output is likely a downgrade. Cost/risk: LOW.

3. Discovering High-Quality Chess Puzzles with Offline Reinforcement Learning - Allen Nie, Anirudhan Badrinath, Nicholas Tomlin, Timothy Dai, Carissa Yip, Rose E Wang, Emma Brunskill, Chris Piech (Stanford), arXiv:2608.14851, Aug 2026. https://arxiv.org/abs/2608.14851
Idea: genuine offline RL on chess data, aimed at teaching, not playing: from 1.5 billion puzzle-solving histories, learn each puzzle's pedagogical value and a selection policy, certified by offline policy evaluation before deployment.
Evidence: significant measured learning impact for beginners (puzzle Elo 100-1000); no playing-strength numbers (not its goal).
Machete applicability: methodological only - a demonstration that offline policy evaluation can certify a policy learned purely from logged chess interactions, the discipline our farm needs when judging a net trained on logged games rather than fresh matches. Cost/risk: LOW (a reading, not a build).

4. All Strong Chess AIs Are Alike: Evidence for the Platonic Representation Hypothesis - David Litman, Terrence J. Sejnowski, arXiv:2612.09309, Dec 2026. https://arxiv.org/abs/2612.09309
Idea: across public chess nets differing in data, objective (imitation, MCTS-distribution matching, outcome prediction) and architecture, internal representations converge. The authors' starting hypothesis - outcome/RL-trained nets (Leela T82) would develop richer blunder-suppression machinery than imitation-trained nets (Maia), since imitation gives bad moves only indirect negative signal - failed. They release a 12,500-position Lichess Blunder Dataset (Sep 2026 blitz, Stockfish-verified).
Machete applicability: reassurance, not a method - it undercuts the assumption that a regression-trained NNUE is representationally handicapped versus outcome-trained rivals; the lever remains label quality and search. The blunder set is a free diagnostic for whether a candidate net suppresses tempting losing moves. Cost/risk: LOW.

5. General offline RL in the window (no chess results): Drift Q-Learning (NeurIPS 2026, posted 25 Sep 2026, https://neurips.cc/virtual/2026/loc/sydney/poster/152901) - drift-regularized critic-driven improvement in one forward pass, reported SOTA on D4RL/OGBench; Extreme-Value Calibrated Q-Learning for diffusion policies (Gao, Li, Zhang, arXiv:2612.10124, 6 Dec 2026). Continuous-control benchmark work; neither reports a game result nor maps onto a value-only NNUE trained by regression. No action.

VERDICT: WATCH - no adoptable playing-strength method for an alpha-beta + NNUE engine appeared in this lane, but two cheap trainer experiments (HL-Gauss soft value targets; KL-anchored fine-tuning) and one firm negative (expert iteration under a stronger teacher) belong in the rebuild's experiment queue.

### Lane: ml-opening-theory

ML-DRIVEN OPENING THEORY — JULY TO DECEMBER 2026

Finding: this lane was thin in the window. No new ML method for mining opening novelties with published strength numbers appeared in the window. What did appear: one rigorous paper on how opening knowledge lives inside learned models, one structural study of opening space, concrete engine-prep novelties in the World Championship match, and one documented open-source book-building pipeline. SEO content farms published several "novelty season" articles but name no verifiable players, events or dates, so I excluded them.

1. "Out of Book: Predicting Human Chess Moves When Opening Theory Disappears" — Maria Rigaki and Sebastian Garcia, arXiv:2612.07598, 4 December 2026. https://arxiv.org/abs/2612.07598
Using Chess960, where memorised lines are worthless, the paper measures how much of a learned model's opening skill is memorisation versus generalisation, on the Maia-3 family (5M, 23M, 79M parameters; released May 2026, pre-window). Evidence, exactly as reported: Maia-3's perplexity on the same Lichess players is 1.6 to 1.9 times higher in Chess960 than standard chess; top-1 accuracy falls from 54-56% to 40-43%. Larger models predict standard chess better but Chess960 worse, the reversal concentrating in the first 10 plies — frozen 79M opening perplexity is 3.8 times the standard figure versus 2.4 times for the 5M model. Adaptation reverses the ranking: the 79M model fine-tuned on 256 Chess960 games beats the 5M model fine-tuned on 65,536 games. Applicability to Machete: the cleanest published warning that a network's opening-phase competence can be memorised line knowledge that does not transfer off-distribution, hidden by evaluations that exclude early plies. It argues for (a) opening-disjoint holdout in trainer validation and (b) genuinely unbalanced, off-mainline starts in training data. Cost/risk: low — data curation and validation splits, not architecture.

2. "Slow structures, fast degrees of freedom, and the morphology of chess openings" — Marc Barthelemy and Manlio De Domenico, arXiv:2611.09710, 6 November 2026. https://arxiv.org/abs/2611.09710v1
From 3,810 named variations, 1,749 reach a common depth of 10 plies, yielding 619 distinct positions and only 435 joint pawn structures. A network over White pawn structures (edges = one pawn move or capture) puts 139 of 149 observed structures in one component holding 98% of all positions, with eight communities matching familiar pawn formations. Evidence: descriptive statistics only; no Elo numbers. Applicability: pawn-structure labels are a cheap way to stratify a test book and training sampler so coverage is measured over structures, not ECO names. Cost/risk: low, payoff speculative.

3. World Championship match, Gukesh vs Sindarov, Geneva, from 24 November 2026 — engine preparation steering top-level theory. Sources: GM David Navara's Lichess annotations (https://lichess.org/study/iCORwmvf/IhJWIQ6X) and https://chessranger.com/blog/world-championship-2026-openings.
Novelties: Sindarov's 13.Ne4 in the Berlin endgame (game 1); Gukesh's 9.Qb1!! in the Steinitz Petrov (game 4, 28 November), dragging Black out of book before a perpetual-check draw in 34 moves; Sindarov's Hyperaccelerated Dragon in game 6, unseen in a title match since 1969, over in 25 moves after an exchange sacrifice; Gukesh's offbeat 8.Qe2 and 8.Qd5 against the Petrov (games 10 and 12). Navara's framing is the trend: heavily analysed sharp lines now run to forced draws, so elite prep targets quieter systems where tension survives. No hard numbers were published. Applicability: human-facing prep, not engine design — but it confirms that at championship time controls, opening value lies in reaching positions the opponent's preparation has not flattened, exactly what biased books simulate in engine testing. Cost/risk: none.

4. Typhoon chess engine opening-book pipeline — Scott Gasch, commit of 12 December 2026, https://git.acknak.org/cgit/typhoon.git/log/src/command.c?showmsg=1 (design and measurements in the repo's docs/BOOK.md).
A small open-source engine replaced its in-engine book builder with an offline pipeline: shardable PGN counting into a SQLite book database, then an eval-aware backward scoring pass ("score_book": net-verdict, sibling and exit gates, expected-value tournament score with a tie band), book positions annotated by the engine's own NNUE labeler. Shipped parameters as reported: support floor 25 games per move, depth cap 30, eval margin 0.08, tie band 0.015, labelled at depth 12, producing 1,567,169 entries. No Elo gain for the book is claimed in the material I read. Applicability: the most transferable item in the lane. The rebuild needs exactly this tooling — book weights from the engine's own evaluations propagated backwards, with explicit gates, rather than raw game-result frequencies — for any book play the championship format allows and for bias-controlled test books on the farm. Cost/risk: medium — a real harness pipeline, but conventional and testable.

5. Engine opening behaviour at scale — Surajit Paul, ramachess.com, November 2026, https://ramachess.com/articles/chess-engine-opening-statistics/.
A count of 335,111 engine games from CCC, TCEC and CCRL (2023-2026): 99.1% started from organiser-chosen book positions. In 1,208 bookless games between top engines, the Catalan and Ruy Lopez (mostly Berlin) took 784 games (64.9%); 95.8% were draws. TCEC's book method (wiki.chessdom.org Openings FAQ) confirms the practice: deliberately biased books, bias confirmed across multiple engines, Superfinal using 50 sequential high-bias positions. Applicability: hard evidence that self-chosen openings collapse to a drawn monoculture, so Machete's strength testing must use imposed, biased, multi-engine-checked books (the UHO pattern). Cost/risk: low — a testing-protocol decision, already standard, now quantified.

Pre-window context: Maia-3 and Chessformer (ICLR 2026; Lichess release 24 May 2026) underpin item 1 — 57.1% human move-matching at 79M parameters.

Verdict: WATCH — no new ML opening-mining method worth rebuilding around appeared, but the eval-scored book pipeline (item 4) is an ADOPT-CANDIDATE for the harness, and items 1 and 5 should harden how the rebuild validates opening-phase learning and designs its test books.

### Lane: ml-preference

Preference and contrastive learning for move choice — datamine, 1 Jul–31 Dec 2026

Headline: the window produced one chess-specific preference paper, about style, not strength. The transferable advances are LLM-side: listwise (Plackett–Luce) objectives, robustness to noisy ranking labels, adversarial mining of evaluator errors, and unpaired binary feedback. No in-window paper reports preference training improving a search-based engine's Elo. The strongest chess-specific evidence remains earlier work, labelled below — and it is cautionary.

1. CHSM8: A Chess Transformer that Follows Natural-Language Style Prompts — Ilia Badanin, technical report, October 2026. https://arxiv.org/html/2610.25356v1
A 210M-parameter searchless chess transformer (pretrained on 1.07B filtered Lichess games; 1837 Elo vs strength-limited Stockfish) fine-tuned to follow free-text style prompts. Its DPO stage builds pairs by label swap: the same human moves are chosen under their true style description and rejected under a mismatched one, so pairs need neither model sampling nor a reward model. Evidence, as reported: after DPO, style adherence rose on every prompt tested (queens traded early 53%→67%; queenside castling 97.3%→99.7%), while unprompted strength stayed within noise of SFT (1792 vs 1797 Elo, 1,000 games per setting); the DPO model saw only 0.56M of 27.1M available sides. Applicability: the pair construction transfers directly — Machete's fleet can emit (position, search-preferred move = chosen, played/static move = rejected) pairs at scale, the scale-up of December's 681-pair correction arm, which memorised. Changes needed: a pairwise Bradley–Terry term in the trainer beside the BT4/WDL regression, and per-position logging of both moves. Cost/risk: medium — see item 7.

2. Distributionally Robust Listwise Preference Optimization — Wu, Qian, Liu, Aggarwal, Chen, arXiv:2607.01715, 2 Jul 2026 (NeurIPS 2026). https://www.alphaxiv.org/abs/2607.01715
Listwise training under ranking-label uncertainty: the loss blends the nominal Plackett–Luce objective with a worst-case ranking within a total-variation radius ρ; the worst case is the candidates sorted by current model scores, costing O(K log K). Evidence: on UltraFeedback four-response lists with corrupted top ranks, robust PL beat nominal PL on held-out Kendall's τ for Qwen3-8B under severe corruption (0.146 vs 0.103 at ρ=0.05), but ρ=0.10 was worse (0.076) and clean-label τ slightly fell (0.347 vs 0.362). No chess numbers. Applicability: this is the right shape for move ranking — a position offers K legal moves whose search-derived ranking is noisy at near-ties, and a listwise term with small ρ trains the ordering the search consumes while discounting label noise. Changes: trainer only, but positions must be stored with ranked candidate lists, not just the played move. Cost/risk: medium; ρ is sensitive and gains are modest, non-monotonic.

3. Can You Trust Your Preference Models? Stackelberg Games for Alignment — Formenti, Agrawal, Garg, arXiv:2610.15008, 15 Oct 2026. https://arxiv.org/html/2610.15008
Policies are trained adversarially to find comparisons where an ensemble of preference models disagrees — hunting the inputs where the evaluator is likeliest wrong — and those become candidates for extra supervision. The abstract reports theory and an algorithm, no benchmark effect sizes. Applicability: arguably the window's most useful mining idea. Machete's known failure mode is judgement disagreement (the Velvet replay: only 2 of 81 disagreements were early search rejections). An ensemble-disagreement miner — a second, differently-seeded net, or net vs deeper search — prioritises positions where correction pairs carry information instead of mining uniformly. Changes: data pipeline only; no new loss, and it composes with items 1–2. Cost/risk: low-to-medium.

4. Step-KTO — arXiv version dated 24 Aug 2026. https://arxiv.org/html/2501.10799v1
KTO-style training from unpaired binary labels, extended with step-level binary feedback. Reported: MATH-500 Pass@1 59.4% vs KTO 56.2%, SimPO 55.8%, IPO 52.6% (8B seed, one iteration). No game results. Applicability: narrow — where Machete has only a binary signal (tablebase win/not-win; "this move loses ≥100cp on re-search"), KTO's unpaired form uses it without fabricating a rejected partner. Cost/risk: low as an auxiliary term; unproven outside LLM reasoning.

5. Schedule, Rank, Profile — Plomecka, Yan et al. (Google DeepMind/Kaggle), arXiv:2611.28368, 20 Nov 2026. https://arxiv.org/abs/2611.28368
Not training but evaluation: an adaptive scheduler maps Bradley–Terry pairwise uncertainty to reduced per-pair match targets, concentrating games on unresolved comparisons; as deployed it saved 61.7% of episodes (61.9% excluding two team games). Applicability: directly to the farm — BT-uncertainty scheduling across a gauntlet could cut games per verdict alongside pentanomial SPRT. Harness change only. Cost/risk: low.

Earlier work (outside the window):
6. MASS-DPO — Surana et al., arXiv:2605.10784, 11 May 2026. Multi-negative DPO under Plackett–Luce, with a Fisher-information (D-optimal) criterion selecting a compact, non-redundant subset of negatives per prompt; reported matching or beating full-pool training with substantially fewer negatives on four recommendation/QA benchmarks. For chess, where one position has dozens of legal "negatives," this is the principled way to choose which rejected moves enter a batch. Cost/risk: medium.
7. Transforming Checkmate: DPO and Self-Play — Darrell Best, project report, 2025. http://scottyhoag.com/misc/publications/CSCI_544___Project_Final_Report.pdf
The cautionary anchor: DPO with Stockfish-ranked preferences on the 9M-parameter Searchless Chess model raised preference accuracy 12%→89% while playing strength collapsed — win rate 50%→9% vs the baseline, puzzle accuracy 87%→67%. The author's diagnosis: DPO constrains only the two paired moves, leaving other legal moves unconstrained, which is incompatible with greedy argmax selection. Hence any Machete adoption must be listwise over the full candidate set (items 2, 6) and anchored to the regression target — never bare pairwise DPO on a policy head.

Verdict: WATCH — the listwise, noise-robust ranking term plus disagreement-mined correction pairs merit one pre-registered trainer experiment, but the only direct chess evidence shows naive pairwise DPO destroying playing strength, and nothing in-window demonstrates an Elo gain.

### Lane: ml-quantization

# Quantisation-aware training and low-bit inference — Jul–Dec 2026

Honest scope note: exactly one in-window item is directly on-lane for NNUE — Stockfish's adoption of QAT. No chess-specific int4 or binary NNUE paper appeared in the window; searches for one returned nothing. The rest is adjacent ML evidence bearing on our int8/int16 design point, plus pre-window items labelled as earlier.

## 1. Stockfish 19 adopts quantisation-aware training (the headline)

What: Stockfish 19, Stockfish team, released 5 September 2026. https://stockfishchess.org/blog/2026/stockfish-19/
Core idea: the release notes state the training process was "further improved with the introduction of new techniques, such as Quantization-Aware Training (QAT)", alongside the new SFNNv16 architecture (redundant threat features removed, pawn-pair features added, the secondary small net retired). Training used hundreds of billions of positions, all rescored with a strong Leela net.
Evidence: the release as a whole gained "up to 44 Elo" over Stockfish 18 in the team's tests. No published number isolates QAT's own contribution — anyone claiming one is guessing.
Applicability: this is precisely Machete's open wound. Titan II was trained 4096-wide in float and projected to the deployed 2048 shape by averaging diverged twins (head direction cosine 0.748, feature weights 0.456) — a lossy offline compression step, exactly what QAT eliminates. Concretely: add fake-quantisation (straight-through estimator) to the trainer so training optimises the exact int16-accumulator / int8-weight arithmetic the Mach engine executes, and train the deployed 2048 shape directly instead of projecting a 4096 parent. The engine binary needs no change — it already runs integer SCReLU at QA 255 / QB 64; the work is trainer-side, plus a parity harness comparing trainer-quantised vs engine eval per position.
Cost/risk: LOW-MEDIUM. Trainer change only, validated at the highest level of the field; the risk is implementation care (per-bucket scales, clipping ranges), not concept.

## 2. Stockfish dev, December 2026: inference-side integer plumbing (secondary source)

What: derivative changelogs (IJCCRL) tracking Stockfish-dev through 28 December 2026 report the architecture moving to SFNNv20/K32H3 and a series of eval-speed commits: extended weight prefetching, threat and pawn-pair weights reordered in memory at load time, int8 weights widened 16 at a time on SSE2 builds, and accumulator reuse extended across more king moves and block changes. https://ijccrl.com/download/brainlearnjrc-4-10-281226/
Evidence: no Elo or NPS figures published for these individually.
Applicability: cheap Mach-side wins in the accumulator update path — weight-row layout reordered at load for prefetch locality, wider int8 loads in the dense tail. Worth profiling against our deferred-materialisation code before any exotic precision work.
Cost/risk: LOW.

## 3. Why sub-4-bit weights are a trap on commodity CPUs

What: Michael Schroeder, "Why Sub-4-Bit Vision CNNs Collapse and Where Mixed-Precision Recovery Stops", arXiv:2611.23445, 17 November 2026. https://arxiv.org/abs/2611.23445v2
Core idea: across ResNet/EfficientNet on full ImageNet-1k, INT8 full-integer conversion was nearly lossless (−0.06 pp top-1, −70.7% size, −32.2% median CPU latency on EfficientNet-B0), while uniform W4/W3 collapsed accuracy (23.03% / 0.30% top-1); keeping under 5% of critical activations at 8-bit recovered up to 92% of the loss.
Evidence (the part that matters for us): on standard ARM and x86 CPUs, packed 4-bit and 3-bit models ran 1.48× to 21.5× SLOWER than FP32 because sub-byte weights have no native SIMD kernels and bit-unpacking overhead dominates. INT8 is the Pareto point until LUT/NPU kernels exist.
Applicability: a direct warning against int4 feature-transformer weights in Machete. Our accumulator update is add/subtract of int16 rows — already cheap; packing FT weights to int4 would insert unpacking into the hottest loop in the engine to save memory bandwidth we are not bound by at 2048 width. It also validates staying at int8 weights / int16 accumulators and spending effort on QAT quality instead.
Cost/risk of int4 FT: HIGH cost, HIGH risk, negative expected speed. Skip.

## 4. LOTION: smoothing instead of straight-through (NeurIPS 2026)

What: Kwun, Morwani, Su, Gil, Anand, Kakade (Harvard), "LOTION: Smoothing the Optimization Landscape for Quantized Training", arXiv:2510.08757 (preprint October 2025 — pre-window; presented at NeurIPS 2026, in-window). https://arxiv.org/abs/2510.08757
Core idea: replace the STE with the expected loss under unbiased randomised rounding, which preserves the discrete problem's global minima and acts as a diagonal Gauss-Newton curvature regulariser; reported to significantly outperform conventional QAT on 150M/300M OLMo models at INT4 and FP4.
Evidence: language-model cross-entropy only; no small-MLP, CPU-inference or Elo numbers.
Applicability: a trainer-side experiment if STE-based QAT shows instability at our scale — a weekend prototype behind a flag, not a foundation. Our nets are tiny and our quantisation grid is coarse but shallow; STE may simply suffice, as Stockfish's adoption suggests.
Cost/risk: MEDIUM (research code, unproven at NNUE scale). Watch only.

## 5. Earlier/context items (pre-window, brief)

"When Flat Minima Fail" (arXiv:2604.15167, April 2026) showed INT4 post-training error can explode late in training (gap 11% → 517% across Pythia-160m checkpoints) while INT8 stayed under 1% throughout — an argument for selecting checkpoints by quantised eval, and for QAT over PTQ, that predates the window. TinyNeRV (IEEE Access, 2026) found the same gradient in miniature: INT8 PTQ nearly lossless, INT6 recovered by QAT, INT4 needing retraining plus distillation. A 2026 hobby-scale NNUE study (tinynnue-edge, Debtirtha Saha) found PTQ error concentrated in layer 1 (7.15 cp mean from W1 vs 1.46 / 0.37 cp later) — consistent with protecting first-layer precision, as our int16 accumulator does.

Verdict: ADOPT-CANDIDATE — adopt QAT at our existing int8/int16 design point (Stockfish-validated in-window, trainer-side only, and it removes the lossy twin-projection step), while treating sub-8-bit weights as SKIP on the November CPU-unpacking evidence.

### Lane: ml-quiescence

# Learned quiescence and horizon heuristics — H2 2026

**Headline finding.** For 1 July–31 December 2026 I found **no paper, preprint or release proposing a learned stand-pat, a neural replacement for quiescence search, learned delta pruning, or a learned capture evaluator for alpha-beta chess**. Nothing in-window trains a model to decide when a position is quiet enough, or to score captures in place of SEE/quiescence. What appeared: one classical quiescence optimisation with a real Elo measurement, stand-pat quality improved through NNUE training, and searchless work attacking the horizon from outside alpha-beta.

## 1. Hash table inside quiescence, evaluations stored in it — ChessSI PR #157
- **What:** LupeHiguera/ChessSI, pull request, 24 Dec 2026. https://github.com/LupeHiguera/ChessSI/pull/157
- **Idea:** Quiescence probes the transposition table first and stores its result at depth 0; each 16-byte entry also caches the network evaluation, funded by shrinking the stored key from 64 to 48 bits. A quiescence result may not overwrite a result deeper than 3 plies unless exact.
- **Evidence:** +12.73 ± 8.09 Elo, 1,720 games at 10+0.1, SPRT [0,10] nElo passed (LLR 2.95), no time losses; ~5% fewer nodes and 1.5% less time to fixed depth. The author warns an early-passing SPRT "tends to read high"; longer controls and larger tables were not tested.
- **Applicability:** Direct. Machete would need TT entries carrying the NNUE score and a depth-0 probe/store path in quiescence in Mach, with the same overwrite guard. It is the only measured quiescence gain published in-window, and cached evals are the substrate any future learned stand-pat head would read.
- **Cost/risk:** Low. Risk is TT pollution at championship controls, untested by the source; gate on our farm at LTC, not on the 10+0.1 figure.

## 2. Stockfish 19 — stand-pat improved via the net, not the search
- **What:** Stockfish team, 5 Sep 2026. https://stockfishchess.org/blog/2026/stockfish-19/
- **Idea:** SFNNv16 architecture (redundant threat features removed, pawn-pair features added), the secondary small net retired, and Quantization-Aware Training over hundreds of billions of positions rescored with a strong Leela net. Stand-pat in Stockfish is the NNUE score, so this is horizon quality bought with features and training fidelity, not a learned quiescence rule.
- **Evidence:** Up to +44 Elo over Stockfish 18 in the team's tests, winning more than three times as many game pairs as lost. No quiescence-specific number is published; the +44 is whole-engine and unattributable.
- **Applicability:** High for the trainer, nil for the search. Machete would need QAT in its NNUE trainer and a feature-ablation harness on its own data. Do not copy Stockfish's feature verdicts blindly: their data scale dwarfs a small team's, and redundant-at-their-scale may not be redundant at ours.
- **Cost/risk:** Medium. QAT is a trainer rewrite with training-vs-Mach-integer-inference parity risk; feature changes need full retrains to evaluate honestly.

## 3. Lc0 v0.33.0-rc0 — selective search, but MCTS/DAG
- **What:** Leela Chess Zero, 5 Sep 2026. https://raw.githubusercontent.com/mooskagh/lc0/master/changelog.txt
- **Idea:** "Several DAG search improvements: concurrent task workers, improved lock contention, garbage collection, more accurate draw score and better time keeping," plus CUDA graph support and cutlass fused multihead attention.
- **Evidence:** No Elo or benchmark numbers are published in the changelog for these changes.
- **Applicability:** Low. Leela is investing in search-graph efficiency, not learned horizon rules; nothing ports to an alpha-beta stand-pat decision. The shared lesson with item 1: transposition reuse is where both camps are spending effort.
- **Cost/risk:** Low to ignore; high to imitate — a DAG/MCTS detour is out of scope for the rebuild.

## 4. Tiny Chess Networks Without Explicit Search — horizon internalised, not searched
- **What:** Akrit Woranithiphong, arXiv:2612.45989, 28 Dec 2026. https://arxiv.org/abs/2612.45989
- **Idea:** Searchless policy networks (5k–979k weights) using policy distillation from Leela's BT4, transformer-block looping (re-applied blocks as implicit depth), pruning with regrowth, and engineered rule features — tactical lookahead absorbed into the forward pass instead of a quiescence tree.
- **Evidence:** As reported: the 8,499-weight net (20.9 KB fp16) plays "toe-to-toe" with Stockfish's 1320 setting; the 16,498-weight net beats Stockfish 1320 and matches Maia 1900; round-robin Elo (Lc0 T82 anchored at 2,292) is 1,371 for the 8k tier and 2,017 for the 979k tier. No latency/NPS figures published.
- **Applicability:** Indirect. Not a championship stand-pat, but it supports a cheap auxiliary probe: a tiny distilled head flagging tactically unstable leaves for extension — the learned-quiescence shape, at toy scale so far. That needs a new training target (quiescence-vs-static disagreement) in Machete's data pipeline, which does not exist yet.
- **Cost/risk:** Medium as an experiment, high as a dependency: single author, narrow benchmarks, no speed data.

## 5. Earlier work, labelled earlier — a warning for learned capture evaluation
"The Algorithm Is Not the Behavior" (Sandmann, Lapuschkin, Samek; arXiv:2508.21380, Aug 2025 — pre-window; NeurIPS 2026 oral, replicated Dec 2026), https://arxiv.org/abs/2508.21380, shows Leela's policy internally computes correct sacrificial solutions that late layers override with a learned "safety prior"; steering against it recovers 71.7% of 8,595 "forgotten puzzles." No Elo claimed. A learned capture evaluator trained on ordinary game data inherits the base rate that sacrifices usually fail, and can suppress exactly the forcing moves quiescence exists to find; any learned stand-pat/capture head needs sacrifice-rich tactical validation, not just aggregate loss. Risk of ignoring this: high and silent.

**Verdict: WATCH — no learned quiescence method was published in-window to adopt; take the classical TT-in-quiescence gain (item 1) through normal SPRT and QAT/feature ablation (item 2) into the trainer, and revisit learned stand-pat only when a source publishes Elo at long time control.**


### Lane: ml-scaling-laws

# Scaling laws for board-game training — datamine report (window: 1 Jul – 31 Dec 2026)

**Headline finding:** No paper in the window published a fitted compute-optimal frontier (parameters vs data vs FLOPs) for NNUE-style chess evaluators. What did appear: one empirical lever-ranking study on a small chess evaluator, one fitted pretraining/RL scaling law using chess as testbed, and two frontier-engine data points (Stockfish 19, Zangdar 8) revealing where the leaders actually spend.

## 1. Efficient Thinking — Louay Alsakka, July 2026
White paper + code: https://efficientthinking.ai/efficient-thinking-1.pdf (github.com/louayalsakka/efficient-thinking)
**Idea:** Fix one small convolutional chess evaluator (3.45M parameters) and one evaluation protocol, then vary exactly one resource at a time — parameters, training data, search — to find which lever binds.
**Evidence (as reported, internal Stockfish ladder, ±~100 systematic on absolutes):** MCTS on the frozen evaluator: +286 Elo at 800 simulations (2448→2734), then ~+55 Elo per doubling, unsaturated through 12,800 sims (2967, +519 total). Growing the evaluator 1.4–2× at full data: indistinguishable from noise. 8× more training data: ~+90 Elo. Ranking: search ≫ data ≫ capacity. A 3.45M conv net matched a 14.4M MLP trained on 22× more data — inductive bias beat width. Self-play, evolution and ensembling at two-machine scale all failed to lift the evaluator past its plateau.
**Applicability to Machete:** A method, not numbers: before committing H200 time, run one-lever-at-a-time sweeps on our own farm (accumulator width vs unique positions vs nodes/move at championship TC) and spend only on the binding lever. The capacity result warns against widening our NNUE on spec.
**Cost/risk:** Low (a few farm-days of paired tests); risk is over-generalising from a 3.45M-param MCTS regime to alpha-beta + NNUE at far larger scale — the author scopes the claims the same way.

## 2. Understanding Reasoning from Pretraining to Post-Training — Shen et al. (NYU, Modal, UCLA, UIUC, Columbia), arXiv:2607.16097, July 2026
https://arxiv.org/abs/2607.16097
**Idea:** A joint scaling law linking supervised pretraining and RL post-training, fitted on chess transformers: post-RL performance is a function of pretraining loss plus an RL term whose slope grows with log pretraining tokens and log model size.
**Evidence:** 10 model scales (5M–1B params), 54B tokens of Lichess games, pretraining compute 6.5×10^16–6.5×10^19 FLOPs, GRPO on 156K puzzles. Pretraining validation loss predicts post-RL pass@1 with Spearman |ρ| tightening from 0.93 to 0.99 as reference RL compute rises; the compute-optimal RL share of budget rises from ~19–20% at 50–80M params to ~28% at 680M, with pretraining tokens near Chinchilla-optimal.
**Applicability:** Indirect — policy-transformer pretraining, not NNUE regression. Transferable lesson: base-model loss predicts the ceiling of any later search-distillation stage, and the optimal improvement-stage share grows with total budget. Argues for tracking net validation loss as a leading indicator before long match-testing.
**Cost/risk:** Low to borrow the methodology; high if anyone imports the coefficients — fitted to a different architecture and objective.

## 3. Stockfish 19 — Stockfish team, 5 September 2026
https://stockfishchess.org/blog/2026/stockfish-19/
**Idea:** Not a scaling paper, but the frontier's revealed allocation. New SFNNv16 architecture: redundant threat features removed, pawn-pair features added, the secondary small network retired — and Quantization-Aware Training (QAT) applied to "hundreds of billions of training positions, all consistently rescored using a strong Leela net." Secondary coverage reports up to +44 Elo over Stockfish 18 in self-play.
**Evidence:** Data scale is stated; no fitted scaling exponents or per-lever ablations were published.
**Applicability:** High and concrete. (a) QAT closes the train/inference precision gap — a trainer change, not an engine change; adopt before our next big run. (b) The data budget confirms strength is being bought with rescored-data volume at roughly fixed architecture, consistent with item 1's data ≫ capacity ranking. (c) Feature churn (pawn pairs in, redundant threats out) shows feature-set quality still pays at the frontier.
**Cost/risk:** QAT: medium (trainer rework, re-validation). Matching their data scale: high — hundreds of billions of rescored positions exceeds a small team's H200 budget, though fresh Lc0 test91 data in NNUE binpack format was still appearing in-window (Hugging Face, 29 Dec 2026).

## 4. Zangdar 8 release notes — Zangdar team, December 2026 (development Jul–Dec 2026)
http://chessengines.blogspot.com/2026/12/zangdar-8-new-version-chess-engine.html
**Idea:** An independent engine's measured increments from scaling its own NNUE programme (multi-layer net, fully self-generated data), in normalised Elo, SPRT-validated.
**Evidence (as reported):** Accumulator width 768→1024: +12.3 nElo. A final training stage on newest data: +19.2 nElo. A net trained from scratch on 15.8 billion positions plus the same final stage: only +7.5 nElo over the previous net. Evaluation-scale retuning: +21.0 and +11.5 nElo.
**Applicability:** The most NNUE-shaped numbers in the window, showing visibly diminishing returns to raw position count at ~10^10 scale, while width and training-stage details still pay. Supports capping corpus growth and spending on label quality/rescoring and final-stage fine-tuning instead.
**Cost/risk:** Low — evidence to plan by, not code. Risk: single-engine, self-reported nElo at short TC (8+0.08/10+0.1).

## Earlier work (outside window)
Neumann & Gros (2022) established power-law Elo scaling in parameters and compute for AlphaZero (Connect Four/Pentago), with a Chinchilla-like optimal-size law; Andy Jones (2021) showed frontiers fitted on small Hex boards predict larger ones. The NeurIPS 2025 "AlphaZero Neural Scaling and Zipf's Law" links exponents to state-frequency structure. None was re-fitted or superseded in-window.

**Verdict: WATCH** — the window produced a method (measure which lever binds; fit small-scale curves before the big run) and frontier confirmation that data quality/scale beats capacity, but no NNUE-specific compute-optimal frontier to adopt directly; revisit after our own one-lever sweeps.

### Lane: ml-searchfree

# Search-free strong play (window: 1 Jul – 31 Dec 2026)

## 1. Beyond Search-Imitation: Prior-Directed Exploration for Searchless Chess
Szymon Miłosz, Piotr Duch, Szymon Grabowski (Lodz University of Technology), arXiv:2608.27757, 27 Aug 2026. https://arxiv.org/abs/2608.27757 — Code: https://github.com/szmilosz/prior-directed-exploration

Core idea: searchless nets are trained by imitating a search (distilling MCTS visit counts), a poor proxy for playing without one. The authors fine-tune Lc0's released Chessformer checkpoint (BT4-1024x15x32h-swa-6147500) with self-play RL whose exploration term is a forward, mass-covering KL divergence toward the network's own MCTS-derived policy prior, instead of the usual entropy bonus, plus a sampling temperature set by the value head's WDL uncertainty.

Evidence, as reported: in ~2,000 fine-tuning steps, puzzle accuracy on a 100,000-puzzle suite rose 93.9% → 94.9% and mate-in-four accuracy 77% → 81%, "holding searchless strength at or slightly above the base." The most useful finding is a dissociation: across a matched-compute sweep, tactical-accuracy gains and playing strength did not track each other, and a puzzle-only control posted the largest tactical gains while shedding roughly 260 Elo. The authors also caution that "grandmaster-level searchless" labels are pool-dependent: Ruoss et al.'s agent rates 2895 vs humans on Lichess blitz but 2299 in an engine tournament.

Applicability to Machete: the training-objective lesson transfers directly to our NNUE pipeline. Our correction-arm preference loss and any puzzle/tactics auxiliary objective risk the same trap — optimising a proxy (tactical accuracy, judge agreement) that dissociates from, or actively costs, playing strength. Their fix also transfers: anchor fine-tuning to the moves our own search already judges promising (a forward-KL/mass-covering anchor), not uniform exploration or hard imitation. Adoption cost: low for the lesson, medium for the technique (needs an RL fine-tuning stage in the trainer). Risk: low.

## 2. Tiny Chess Networks Without Explicit Search
Akrit Woranithiphong, arXiv:2612.45989, 28 Dec 2026. https://arxiv.org/abs/2612.45989

Core idea: competent searchless play does not require tens of millions of weights. Combining policy distillation, transformer-block looping (recurrent weight reuse), pruning with regrowth, and feature-engineered rule inputs, the author trains nets from 5k to 979k weights.

Evidence, as reported: at 8,499 weights (~20.9 KB in fp16 with a 1-bit mask) the net "plays toe-to-toe against Stockfish's lowest setting (1320)"; at 16,498 weights it "decisively beats Stockfish 1320 and plays toe-to-toe with Maia 1900." These are limited-strength-opponent results — no open-pool Elo is published.

Applicability to Machete: this is evidence about the size/speed frontier, not searchless play per se. If sub-million-parameter distilled nets retain this much strength, the eval-net size vs NPS trade-off in our alpha-beta deserves a fresh measurement: a smaller, distilled or weight-shared eval that buys an extra ply may beat a larger net at championship controls. That is a farm experiment (train 2–3 distilled sizes, SPRT at target TC), not an architecture change. Adoption cost: low–medium. Risk: low.

## 3. Pawn (independent release)
Deven Joshi, released 6 Dec 2026, MIT, GitHub/Hugging Face (https://github.com/d3xvn/pawn); method write-up on Medium, 8 Dec 2026.

Core idea: a 0.94M-parameter (2 MB) transformer, trained from scratch in ~10 hours on one M4 Pro MacBook, supervised on Stockfish evaluations from the public Lichess evaluation database, using Chessformer's Geometric Attention Bias (GAB) and a bilinear from-square/to-square move scorer (~6,000 parameters for 4,096 move scores).

Evidence, as reported by the author: 74.6% of DeepMind's 10,000-puzzle benchmark solved (secondary coverage compares 85.5% for DeepMind's 9M-parameter searchless model); an ablation at 2M training positions took puzzle accuracy from 39.9% to 50.6% by adding GAB. Estimated strength ~2109 Elo against strength-limited Stockfish 19 over 600 games — a figure the author himself flags as inflated by repetition draws the weakened opponent failed to convert; puzzle-derived estimates give ~1880–1960.

Applicability to Machete: two transferable points. First, geometry-aware inductive bias (GAB) paid ~+11 puzzle-accuracy points at fixed data and tiny scale — feature/architecture choices encoding board geometry can beat raw capacity, worth remembering when designing NNUE feature sets. Second, it confirms the Lichess eval database as a cheap supervision source for auxiliary nets (e.g., a policy prior for move ordering). Adoption cost: low. Risk: low.

## 4. Cross-domain corroboration: Xiaozu (Xiangqi)
James Liu, Hugging Face release, Dec 2026 (https://huggingface.co/jamesliuai/xiaozu-xiangqi). Three small searchless Xiangqi transformers (0.74M–2.79M params) distilled from Pikafish. In a 50,880-game Bradley–Terry fit against Pikafish at fixed node counts, the largest net (2.79M) scored +92 Elo [78, 106] over Pikafish at 64 nodes, equivalent to Pikafish searching ~230 nodes/move. One forward pass ≈ a few hundred nodes of strong-engine search — a concrete, quantified statement of the current search-vs-net exchange rate, nowhere near championship search depths.

## Context just before the window (labelled earlier)
Chessformer (Monroe et al., ICLR 2026; arXiv:2605.19091, 18 May 2026) is the lane's foundation: its 191M-parameter searchless distillation (LeelaCF) is the strongest searchless net the August paper builds on, and the same architecture inside Lc0 *with* search added "over 100 Elo." Ruoss et al. (2024, ChessBench) remains the reference point: 270M transformer, 2895 Lichess blitz vs humans, 2299 in an engine pool. No in-window source reports a searchless system at classical/championship time controls, or engine-pool strength within roughly 1,000 Elo of searched top engines.

## Verdict
WATCH — no in-window evidence that search-free play threatens searched engines at championship controls (best searchless nets sit ~2300 in engine pools; one forward pass buys only a few hundred nodes of search), but the lane's training lessons — anchor fine-tuning to your own search's prior, never trust proxy metrics that dissociate from game strength, and re-measure the net-size/NPS frontier with distilled small nets — are cheap to exploit inside the existing alpha-beta + NNUE design.

### Lane: ml-selfplay-rl

# Self-play reinforcement learning advances, H2 2026

Honest headline: no new self-play algorithm was demonstrated on full chess at championship scale in this window. What appeared: one chess-specific self-play RL fine-tuning method, one chess self-play systems paper for limited compute, two imperfect-information policy-gradient results of marginal relevance, and one strong model-free algorithm from just before the window (labelled earlier).

## In-window items

**1. Beyond Search-Imitation: Prior-Directed Exploration for Searchless Chess** — Szymon Milosz, Piotr Duch, Szymon Grabowski (Lodz University of Technology), arXiv:2608.27757, 27 Aug 2026. https://arxiv.org/abs/2608.27757 (code: github.com/szmilosz/prior-directed-exploration)
Core idea: searchless chess nets (e.g. Lc0's Chessformer) are trained by imitating MCTS visit counts, a poor proxy for single-pass strength. The authors fine-tune with self-play RL, replacing the usual entropy bonus (reverse KL to uniform) with a forward, mass-covering KL toward the network's own MCTS prior, so exploration covers moves the prior rates as promising; a sampling temperature set by the value head's outcome uncertainty sharpens play once a position is decided.
Evidence, as reported: in about 2,000 steps, puzzle accuracy rose 93.9% to 94.9% on a 100,000-puzzle suite and mate-in-four accuracy 77% to 81%, while searchless playing strength held at or slightly above the base (base anchored at 2374 +/- 37 Elo per Monroe et al. 2026; other rows are deltas). Two warnings with numbers: a control fine-tuned on puzzles alone gained the most tactically yet shed roughly 260 Elo, and unregularised self-play collapsed onto a single line of play.
Applicability to Machete: the transferable pieces are the regulariser and the warning, not the searchless setting. If Machete adds a policy head or fine-tunes its NNUE on self-play outcomes, anchoring toward the search-improved distribution (rather than entropy-to-uniform) is the published way to avoid diversity collapse; the 260-Elo control shows auxiliary tactical objectives can cost real strength. Our alpha-beta consumes no policy prior today, so adoption is trainer-side only. Cost/risk: medium — benefit unproven for value-only NNUE training.

**2. Engineering Efficient Self-Play Chess: Search, Replay, and Throughput Under Limited Compute** — Bertil Braun, arXiv:2609.37447, 27 Sep 2026. https://arxiv.org/abs/2609.37447
Core idea: an AlphaZero-style system trained from random initialisation where the whole loop — search allocation, replay and restart-state selection, policy representation, progressive model sizing, quantised inference, throughput — is engineered for a fixed small budget.
Evidence, as reported: a single eight-GPU node for 2.5 days produced a 6.32M-parameter model reaching 3,251 benchmark Elo [3,206, 3,297] at 100,000 searches per move against a fixed-node Stockfish 13 ladder; the run ingested 3.25 million games, an estimated 100 billion search simulations and 836.6 million training presentations. The author states the strength is a property of the integrated system, not of any single choice.
Applicability to Machete: the closest published analogue to our compute situation (H200-class, small team). Restart-state selection (seeding self-play from varied mid-game states) and replay curation map directly onto our NNUE data pipeline; progressive model sizing and quantised inference suit farm net-size experiments. It does not change our search: the Elo is at 100k searches/move with MCTS, not championship controls with alpha-beta. Cost/risk: low — a recipe audit, each item testable by SPRT.

**3. Outbidding and Outbluffing Elite Humans (Solly)** — Dewey, Botyanszki, Moallemi, Zheng, arXiv:2612.09196, 5 Dec 2026, NeurIPS 2026 camera-ready. https://arxiv.org/abs/2612.09196
Core idea: Regularized Nash Dynamics (R-NaD), a model-free actor-critic self-play method, extended to multiplayer imperfect-information games, with zero test-time compute. Evidence: elite human level in reduced-format Liar's Poker after 0.5B to 2.5B self-play hands, robust against learned best-response agents; no chess or Elo numbers reported. Applicability: chess is perfect-information, so the bluffing machinery does not transfer; only R-NaD-style regularisation toward a target policy, as an anti-cycling device in data generation, is portable. Cost/risk: high, negligible expected gain.

**4. GAE Falls Short in Imperfect-Information Self-Play RL (VRPO)** — Zhiyuan Fan, Gabriele Farina (MIT), arXiv:2605.19235, submitted 19 May 2026, revised 9 Nov 2026, NeurIPS 2026. https://arxiv.org/abs/2605.19235
Core idea: GAE's variance explodes under stochastic equilibrium policies; a centralised Q-critic with Expected SARSA(lambda) traces cuts it. Evidence: over 15% lower exact exploitability than tuned baselines in mid-sized games, state of the art over PerfectDou in Dou Dizhu, a positive win rate against Slumbot in heads-up hold'em. Applicability: the failure mode is specific to stochastic policies in imperfect-information games; Machete's deterministic alpha-beta/NNUE loop has no analogous estimator. Cost/risk: high, no plausible payoff.

## Earlier work (pre-window, labelled)

**KLENT — Revisiting Regularized Policy Optimization for Stable and Efficient RL in Two-Player Games**, Kazuki Ota et al. (RIKEN AIP / University of Tokyo), arXiv:2602.10894, 11 Feb 2026 (rev. 21 May 2026), ICML 2026. A model-free self-play algorithm combining reverse-KL and entropy regularisation with lambda-returns, learning a policy and a Q-function with no search during training. Reported evidence: across five board games (Animal Shogi, Gardner Chess, 9x9 Go, Hex, Othello) it needed 75M simulator evaluations to reach a 50% average win rate where Gumbel AlphaZero needed 300M — a 4x training-efficiency gain. Caveats from the paper's summaries: it targets efficiency, not peak strength, and full chess (branching factor ~35) was not tested. For Machete this is a research direction, not a component: it would mean adding a learned policy/Q training loop alongside NNUE. Cost/risk: high.


## Verdict

WATCH — the in-window chess items reward better data-pipeline engineering (Braun, an adopt-candidate for replay/restart-state practice) and better self-play regularisation (Milosz et al.), but nothing published in H2 2026 justifies changing Machete's alpha-beta + NNUE training core.

### Lane: ml-selfsupervised

# Self-supervised pretraining on game records — H2 2026 scan

Headline finding: the window produced exactly one paper squarely in this lane, and it reports no playing-strength numbers. Nothing published July–December 2026 demonstrates an SSL pretrained representation transferred into an NNUE or alpha-beta engine with a measured Elo gain.

## 1. RePAIR: Predictive Self-Supervised Representation Learning in Chess
Christoph Koller, Johannes Fürnkranz, Timo Bertram (JKU Linz). arXiv:2606.11860 — v1 10 Jun 2026 (just before the window), v2 19 Nov 2026 (in window); oral at IEEE Conference on Games 2026. https://arxiv.org/abs/2606.11860 — code: https://github.com/Artificial-Chrisi/RePAIR

Core idea: mask large portions of a sequence of consecutive game positions in latent space (MAE/BERT-style), then repair the gaps with a lightweight transformer Predictor trained with a JEPA-style latent loss plus decoder losses reconstructing the actual board states. The encoder (conv + squeeze-and-excitation over a 19×8×8 bitmap) never sees move labels, engine scores or Elo.

Evidence: models including the long decoder loss reach 93.19% top-1 accuracy reconstructing masked squares at an 80% masking ratio (the paper notes that predicting every square empty already yields 50%, since at most 32 of 64 squares are occupied). Embeddings cluster by game phase and puzzle motif; gaps of up to 25 moves can be partially restored. No Elo and no transfer measurement of any kind is published.

Applicability to Machete: the encoder is a plain convolutional net, not incrementally updatable, so it cannot serve as an NNUE feature transformer as-is. The realistic borrow is narrower: a masked-square reconstruction auxiliary loss during NNUE training, or masked-position pretraining of the feature transformer before supervised fine-tuning. Both are unproven for strength; RePAIR supplies no evidence either way. Cost/risk: medium cost (new pretraining stage, masking pipeline over game sequences), high risk — the premise that a better unsupervised representation yields a stronger eval is untested at engine level.

## 2. CHSM8: A Chess Transformer that Follows Natural-Language Style Prompts
Ilia Badanin. arXiv:2610.25356, submitted 18 Oct 2026, v2 20 Nov 2026. https://arxiv.org/abs/2610.25356 — fully open source (weights, data, code).

Core idea: the largest in-window demonstration of pure game-record pretraining. A 210M-parameter transformer is pretrained with next-move prediction (factorised move representation, legal-move masking, no search, no rewards) on 1.07B filtered Lichess games; style conditioning is fine-tuned on afterwards.

Evidence: 1837 Elo against a strength-limited Stockfish, searchless; in 1,000-game matches it beat every other public no-search model tested, including one with 13× the parameters. After style fine-tuning/DPO, unprompted strength stayed within noise (1792 vs 1797 Elo).

Applicability to Machete: a ceiling measurement, not a recipe. A billion games of move prediction buys ~1800 Elo without search; value for an alpha-beta + NNUE engine would have to come from transfer (e.g. a distilled policy prior for move ordering), which the paper does not test, and bolting a transformer prior onto Mach search is a major engine change. It does confirm filtered human game records at 10^9-game scale are a viable pretraining corpus. Cost/risk: high/high; strength-per-compute is nowhere near NNUE training on engine-generated data.

## 3. All Strong Chess AIs Are Alike (Platonic Representation Hypothesis)
David Litman, Terrence J. Sejnowski. arXiv:2612.09309, 6 Dec 2026. https://arxiv.org/abs/2612.09309

Core idea: a direct test of whether training objective determines representation quality. Across public chess models differing in objective (human imitation, self-play, distillation), architecture and data, representations converge: middle-layer nearest neighbours are shared, a single linear map stitches one model's early layers into another's (even CNN into transformer) while preserving strength, and blunder decodability tracks playing strength, not training regime — the authors' prior prediction that outcome-trained nets would beat imitation-trained nets failed.

Evidence: rank correlation between maximum probe AUC and playing strength across eight models is +1.00; cross-model stitching usually preserves playing strength. Authors' caveats: strength, training duration and scale are confounded, and some models share data lineage.

Applicability to Machete: the strongest in-window evidence about this lane's premise, and it cuts against it. If representations converge with strength regardless of objective, an exotic SSL objective is unlikely to buy evaluation quality that well-scaled supervision on search scores and outcomes does not. It argues for spending H200 hours on label quality and data scale in the existing NNUE recipe. Cost/risk of heeding it: low — it is a reason not to spend.

## 4. Adjacent practitioner report: Zero-Bootstrapping a NNUE from Scratch
Kai Chung, engine blog (Onslaught), 29 Jul 2026. https://kaichung.dev/blog/posts/zero-bootstrap-nnue.html

Not SSL, but in-window, on removing external supervision from NNUE training: start from a random net, train generation 1 on outcomes only, then ramp the weight on search evaluations over generations. The author reports the zero-bootstrapped net finished over 50 Elo (±12) ahead of the same engine's HCE-seeded net, with generation 4 only ~10–15 Elo over generation 3; early figures are flagged by the author as rough estimates, not SPRT-verified. Applicability: a data-pipeline option (no handcrafted-eval seeding) rather than a pretraining objective; low cost, medium risk, single-source blog evidence.

## What did not appear
No contrastive state-learning chess paper was found in the window (the nearest, Hamara et al.'s supervised-contrastive latent planning, estimated 2593 Elo with 6-ply beam search, is 2025 — earlier). No Stockfish, Torch or Leela publication in the window reports an SSL pretraining stage in their training pipelines.

Verdict: WATCH — the lane produced one genuine SSL method with zero strength evidence and one December result implying objective choice is not where strength comes from, so there is nothing here to build the rebuild's trainer around yet.

### Lane: ml-ssm-mamba

State-space models (Mamba and relatives) for game sequences — H2 2026 datamine

Headline: very little in the 1 July–31 December 2026 window applies SSMs or linear recurrence to games directly. One hobbyist chess engine iterated in-window, and the strongest evidence about SSMs as game-state encoders is a benchmark published just before the window (May 2026, presented at NeurIPS 2026). I separate the two rather than pad the lane.

1. ChessMamba v1 and v2 plan — TobiasLogic, Hugging Face (v2 plan dated 4 September 2026). https://huggingface.co/TobiasLogic/chessmamba ; plan: https://huggingface.co/TobiasLogic/chessmamba-v2/blob/main/PLAN_V2.md
What it is: a from-scratch selective SSM (S6) chess engine that reads the game as a move sequence. 16.8M parameters (dim 384, depth 10, state_dim 16), policy (4096-way), promotion and value heads, with negamax + alpha-beta + quiescence running on the model's own outputs; supervised pretraining on 1800+ Elo Lichess games, then self-play. No engine-derived labels.
Evidence: the author states it still loses to Sunfish (~2000 Elo); no Elo for ChessMamba itself was published. The v2 plan is more valuable than the engine: it diagnoses that a state_dim-16 SSM must reconstruct the whole board from move deltas, measures an SSM memory half-life of 1.1 plies from the dt_bias initialisation, notes the value head was trained on raw game outcomes, and states flatly that a path-dependent recurrent state makes a transposition table impossible. The v2 fix abandons history: the S6 backbone instead scans the 64 squares of the current board. In v2 ablations (2,500 steps, batch 1024), widening the dt range (memory half-life 4.2 squares) improved policy top-1 accuracy from 39.59% to 41.47%.
Applicability to Machete: this is direct negative evidence for history-encoded evaluation inside alpha-beta. Cost/risk: high — see the summary below.

2. Chess-World-Model — Benjamin Walker and Terry Lyons, arXiv:2605.30100, May 2026 (earlier than the window; NeurIPS 2026). https://arxiv.org/html/2605.30100 ; code: https://github.com/Benjamin-Walker/Chess-World-Model
What it is: a benchmark built from 10M real Lichess games (plus uniformly random legal games) where a model must reconstruct the exact board state from the move sequence alone. It compares a causal Transformer against block-diagonal SLiCE, Mamba-3 (MIMO, rank 4) and Gated DeltaNet with negative eigenvalues, at matched width/depth schedules from ~3M to ~43M parameters, all trained on a single GPU.
Evidence: at 3–8M parameters the recurrent models dominate state tracking (98–99% exact-state on real games at d256 versus the Transformer's 74.44%). At the largest scale (~41M), Mamba-3 MIMO reaches 99.99% exact-state and 99.76% full-trajectory accuracy on real games — but only 81.13% exact-state and 10.82% full-trajectory on random legal games. In-distribution saturation conceals state-transition failure off-distribution. No playing strength (Elo) was measured; this is state reconstruction, not evaluation.
Applicability: linear recurrences can track chess state nearly perfectly in-distribution at NNUE-like parameter scales, but exactness collapses on unusual lines — precisely the positions a search tree visits. Cost/risk: medium as a research signal, high as an engine component.

3. Mamba-3 — Lahoti, Li, Chen, Wang, Bick, Kolter, Dao and Gu, arXiv:2603.15569, 16 March 2026 (earlier; ICLR 2026). https://arxiv.org/abs/2603.15569
The current SSM state of the art: exponential-trapezoidal discretisation, a complex-valued state update (shown equivalent to data-dependent RoPE) aimed at state tracking, and a MIMO formulation. At 1.5B parameters it beats Gated DeltaNet by 0.6 points average downstream accuracy (SISO), +1.2 more for MIMO, matches Mamba-2 perplexity at half the state size, and scores 100.00 on parity and 98.51 on modular arithmetic versus Mamba-2's 0.90 and 47.81. All results are language/formal tasks at 100B tokens; no game experiments were published, in the window or earlier.

4. In-window cautionary results on recurrent memory. Serban Sabau, "How Long Can a Delta-Rule Memory Keep a Changing Fact?", arXiv:2612.43991, 27 December 2026 (https://arxiv.org/abs/2612.43991v1): delta-rule memories (DeltaNet, Gated DeltaNet) have a bounded fact half-life (~0.69 d/b tokens), and a trained Gated DeltaProduct memory fails a state-tracking task after roughly 2,000–2,500 updates unless the value is corrected at every step. Separately, HOLA (Cui, July 2026, per the delta-memory literature track) pairs a compressive delta state with a bounded exact key-value cache — the field itself is hybridising back toward exact memory.

Applicability summary for Machete. NNUE's feature-transformer accumulator already is an exact, incrementally updated linear state; an SSM would replace exactness with a learned approximation of it. Three structural blockers recur across the sources: (i) path-dependence destroys transposition-table sharing, as ChessMamba's own author found; (ii) a recurrent eval cannot be updated incrementally across sibling search nodes the way our accumulators are — every node's history differs, so evaluation cost per node explodes at championship time controls; (iii) implementing a selective-scan kernel in Mach, plus a new trainer pathway, is a major spend for a small team, against zero published Elo evidence anywhere in the window. The one bounded use the literature leaves open — a small recurrent sidecar encoding recent-move history for repetition awareness or time management — is untested in any source found.

Verdict: SKIP — nothing in the window shows an SSM playing or evaluating chess at competitive strength, and the architecture's path-dependence conflicts structurally with the transposition table and incremental NNUE evaluation the rebuild is built on.

### Lane: ml-synthetic-data

SYNTHETIC DATA GENERATION FOR GAME TRAINING — Jul–Dec 2026

Headline: no breakthrough paper on synthetic chess data appeared in this window. What did appear: engines publishing complete self-play pipelines at scale, one rigorous negative result on position filtering, one recursive-synthetic-data study warning against generative position synthesis, and one working generative position model.

1. Incipit self-play corpus and cross-generation score calibration — adamtwiss, Hugging Face, updated 29 Dec 2026. https://huggingface.co/datasets/adamtwiss/incipit-data
Pure generational self-play (bootstrapped from a hand-crafted material+mobility eval, no foreign data), plus a quality control Machete lacks: every generation's raw scores are rewritten onto one scale as 400·logit(E), E being expected score under a WDL model fitted per generation on that generation's game results ("cal2"); the trainer refuses uncalibrated data. Scale: ~83.8 billion scored positions from ~700 million games, fixed 15,000 nodes/move, openings of 8–9 random plies kept only if the root score is within 500 cp. No Elo delta for calibration is published — pipeline hygiene, not a measured gain. Applicability: Machete's trainer needs a per-generation WDL fit and calibration pass, plus a gate refusing uncalibrated shards — a direct attack on label-scale drift when mixing corpora from different net generations. Cost/risk: LOW; data pipeline only.

2. HydraY datagen ecosystem — ThomasGhione, repo updated 17 Dec 2026, dataset card 23 Dec 2026. https://github.com/ThomasGhione/HydraY ; https://huggingface.co/datasets/ThomasGhione/hydray
Datagen as auditable manufacturing: games written in sealed shards (default 50M positions) with a JSON manifest recording positions, machine, build, labeler-net sha256, nodes and seed; sealed shards never change, so training starts while generation continues. Scale: 23,000,122,862 labelled positions (17.36B shuffled pool + 5.64B sealed shards), a 20M-position holdout kept apart. Recipe: 8–9 random plies, 8,000 nodes/move, filters ply>=16 / not in check / quiet best move / |cp|<=3000, 1 game in 8 seeded from a random 3–6-man endgame specifically to fill output bucket 0, Syzygy 5-man adjudication. (The README's +662 Elo is its first net vs handcrafted eval, not a datagen claim.) Applicability: shard provenance and deliberate endgame seeding are directly portable; the seeding changes data distribution, so SPRT-check it like any recipe change. Cost/risk: LOW–MEDIUM.

3. Tsuyoi self-play data — GemOfLife, Hugging Face, 11 Dec 2026. https://huggingface.co/datasets/GemOfLife/tsuyoi-selfplay-data
Per-generation corpora published separately, with finishing blends: quiet-position-only subsets of several generations mixed, plus a frozen validation slice. Scale: 5.42 billion positions; generations from 404M (gen18) to 1,088M (gen23); the finishing blend holds 1,749M quiet positions from gens 19+21+23. Every position carries search score and game result; no strength numbers published. Applicability: one habit for Machete — keep generations separable so blends are an experiment, not an accident. Cost/risk: LOW.

4. Filtered LC0 T91 binpacks — adamtwiss, Hugging Face. Data Jan–May 2026, filtering measured April 2026 — just before the window, included as the lane's only controlled filtering experiment found. https://huggingface.co/datasets/adamtwiss/t91-binpacks-filtered
Stockfish's NNUE filter applied to Leela T91 data: positions in check, capture/promotion moves, the start position, or failing depth-6 MultiPV-2 criteria are marked (never deleted) so trainers skip them. Scale: 4.44B positions, 3.08B trainable. The verdict is negative and candid: "on T80 data yes, on this data no — in our testing this dataset trained a substantially weaker net than T80 of the same size, and the filtering made it worse rather than better." Applicability: aggressive quality filtering is not free Elo; on already-strong self-play data it removed signal. Any filter Machete adopts needs its own A/B at equal positions seen. Cost/risk of ignoring this: HIGH; of heeding it, one experiment per filter.

5. Filter, Learn, Anchor: Verified Transition Amplification for Recursive Synthetic Data — Kulshrestha et al., arXiv:2612.28498, 16 Dec 2026. https://arxiv.org/abs/2612.28498
Instead of generating positions from scratch, extend real positions move-by-move with a learned transition model while a symbolic rules engine certifies every step. Pre-registered Othello study (7 seeds, 60 rounds of recursive training): amplifying real positions preserved full coverage of held-out human positions (retention 1.01), non-inferior to real-data replay; subtractive gating alone retained 0.64. Amplifying the generator's own boards collapsed coverage to 0.37 — every step legal and realistic, yet the distribution drifted along the game's arrow of time into endgame positions; an exact Metropolis-Hastings correction stopped the drift but did not restore diversity. Applicability: the strongest in-window evidence on generative position synthesis, and a warning — anchor synthesis to real positions and audit coverage by game phase and material, because legality verification cannot catch drift. Machete's movegen is the certifying engine for free. Cost/risk: MEDIUM as research; coverage-audit tooling is LOW cost regardless.

6. Conditional Generation of Creative Chess Puzzles with Diffusion Models — Selkee, Rissanen, Feng, Zahavy, Malmi, arXiv:2609.38577, 29 Sep 2026. https://arxiv.org/abs/2609.38577
A masked diffusion model generates chess positions conditioned on tactical themes and partial boards; an auxiliary best-move task and DDPO reinforcement learning raise the yield of valid, uniquely-solved puzzles; open weights released (268M parameters). Numbers: solution uniqueness +11.6%, theme conditioning +2.5%, RL yield of unique theme-matching positions +89.1%. No Elo or engine-training results — the target is puzzles. Applicability: controllable synthesis now works mechanically and could target under-represented regions for Machete — but per item 5 only anchored and coverage-audited, with the strength payoff unproven anywhere. Cost/risk: HIGH.

Also noted: Stockfish 19 (5 Sep 2026) trained SFNNv16 on hundreds of billions of positions rescored by a strong Leela net, with quantisation-aware training (per release summaries) — teacher-rescoring remains the top engines' data-quality lever.

VERDICT: ADOPT-CANDIDATE — adopt the unglamorous controls now (cross-generation WDL calibration, sealed-shard provenance, endgame seeding, per-filter A/B discipline); keep generative position synthesis at WATCH, because the only controlled in-window evidence shows distribution-blind synthetic data collapses coverage.

### Lane: ml-tactics

# Tactic-specific learning and solvers — Jul–Dec 2026

Headline finding: this lane was thin in the window. No new ML mate-solver, check-evasion network or tactic-specialised engine subsystem with published strength numbers appeared between 1 July and 31 December 2026. What did appear is one directly relevant study of whether tactic-specific training transfers to play — and its answer is mostly "no" — plus a usable mate test-suite methodology. Items below are in-window unless labelled earlier.

## 1. Beyond Search-Imitation: Prior-Directed Exploration for Searchless Chess
Szymon Miłosz, Piotr Duch, Szymon Grabowski (Lodz University of Technology), arXiv:2608.27757, submitted 27 Aug 2026. https://arxiv.org/abs/2608.27757 — code: https://github.com/szmilosz/prior-directed-exploration

Core idea: searchless networks (they fine-tune Lc0's released Chessformer) imitate a teacher's search; the authors instead fine-tune with self-play RL where exploration is a forward, mass-covering KL toward the network's own MCTS prior, plus a sampling temperature set by the value head's outcome uncertainty. Tactical skill is measured on a 100,000-puzzle suite and on exact mate-in-N suites (20,000 Lichess positions per depth for N≤4; all 4,465 Lichess puzzles whose forced mate is exactly five moves), sourced from Lin et al. (2026).

Evidence, exactly as reported: in ~2,000 steps, prior-directed fine-tuning raised puzzle accuracy 93.9% → 94.9% and mate-in-four accuracy 77% → 81% while holding searchless strength at or slightly above the base. The decisive result is the dissociation: across a matched-compute sweep, tactical-accuracy gains sat in a one-point band while ratings straddled the base, and a control fine-tuned on puzzles alone posted the study's largest tactical gains while shedding roughly 260 Elo. Unregularised self-play also degraded deep-mate sampling (mate-in-5) even as shallow mates sharpened; the forward-KL prior was the only arm above base at every mate depth.

Applicability to Machete: this is a searchless transformer, not alpha-beta + NNUE, so nothing ports directly — but two things transfer. (a) The mate-in-N suites are a cheap, exact diagnostic: build them from the Lichess puzzle database on our farm and run them as a regression gate alongside SPRT, so a net or search change that silently costs tactical sharpness is visible. That is a data-pipeline addition only; no engine change. (b) If we ever fine-tune a net on tactic-heavy data, this paper is the standing warning: gate on paired games at championship clock, never on suite accuracy, and anchor the fine-tune toward the base net (their prior-KL is the transformer analogue of a KL/weight-decay anchor plus a dominant share of ordinary self-play data). Adoption cost: low for the diagnostic suites; medium for anchored tactic fine-tuning. Risk: low for measurement, high if tactic accuracy is ever treated as a promotion criterion — the paper measures that failure mode at −260 Elo.

## 2. Zero-Shot Weight-Space Programming Across a Difficulty-Graded Ladder of Two-Player Games
Eduardo C. Garrido Merchán (Universidad Pontificia Comillas), arXiv:2611.09271, November 2026. https://arxiv.org/html/2611.09271v3

Core idea: an LLM hand-constructs feed-forward networks (no training) for games of graded difficulty; the chess rungs are KR-vs-K and KQ-vs-K endgames verified against a from-scratch retrograde (tablebase-style) oracle. Evidence: the hand-built nets are exact where correctness is cheap — move legality and, in one net, an exact one-ply mate detector — and collapse at composing multi-move mating plans, from 84.1–100% success on one-ply tactics down to 0.57–9.13% in full adversarial play. No Elo or engine-integration numbers; it is a study of hand-programmed weights, not a solver. Applicability: none for the engine; it independently confirms that mate-finding beyond one ply is a search problem, not a pattern the static net should be asked to carry. Adoption cost: n/a. Risk: none. SKIP as a technique.

## 3. Peripheral: closed-loop conversion benchmarks
Chai, Peng, Xiong, "Finding the Move Is Not Winning the Game: XiangqiBench", arXiv:2610.02425, Oct–Dec 2026. https://arxiv.org/abs/2610.02425 — Xiangqi, LLM agents, not chess engines: agents that play the reference first move in 26.1–37.2% of forced-mate endgames convert only 13.9–23.8% of those into wins against an engine defender. No transferable system, but the same lesson as item 1 in benchmark form: first-move tactical accuracy overstates delivered mates. It supports measuring conversion (RootTrace-style outcome tracking) rather than move-matching in our own tactical suites. Cost/risk: none; methodology only.

## What did not appear
Searches for a dedicated neural mate solver, proof-number/df-pn learning hybrid, check-evasion or combination-recognition network, or a new engine tactical test-suite release in the window returned nothing with primary-source support. The one earlier item worth naming, labelled earlier: Tang et al., "Grounded Chess Reasoning in Language Models via Master Distillation" (arXiv:2603.20510, March 2026, before the window) — an LLM puzzle solver (C1-4B, 48.1% on a 900-puzzle theme-balanced set), not applicable to an alpha-beta + NNUE engine.

## Verdict
WATCH — the window produced no tactic-specific system worth adopting into the engine, but it produced a hard, quantified warning (tactic-only fine-tuning: −260 Elo) and one cheap asset, exact mate-in-N suites, which we should adopt as farm diagnostics while keeping paired-clock SPRT as the only promotion gate.

### Lane: ml-teacher-panels

Lane report: learning from engine ensembles and teacher panels (1 Jul - 31 Dec 2026)

Headline: one in-window paper tests multi-teacher labels in chess directly, as a controlled Elo study; the strongest production signal is Stockfish 19's training pipeline. The window's general lesson: weight teachers by local reliability - flat averaging is fragile.

1. Sadoun, Sharif & Banad, "From Probabilities to Decisions: Search and Multi-Teacher Distillation with Jev" (INQUIRE Lab, University of Oklahoma; arXiv:2610.09188, October 2026). https://arxiv.org/abs/2610.09188
Core idea: distil pairwise move preferences from two very different judges (TypeSafe's probability-only model Jev, and Qwen3-32B) into a compact 443-weight evaluator run inside Stockfish 17.1's search; the two-teacher target is the simple mean of the judges' probabilities.
Evidence: at equal labelling budget (252,540 responses), Jev+Qwen beat Qwen given twice the pairs by +9.6 Elo (95% interval 4.3 to 14.9, pooled 4,000 games), replicating at +8.4 on fresh openings; it beat Jev-on-twice-the-pairs by +27.0. A second answer from the same judge was no substitute, and adding further judges (OLMo-2-32B, DiffusionGemma-26B) gave "no simple benefit" - partner identity mattered more than panel size. On the 30.9% of pairs where the judges disagreed, the averaged label matched Stockfish's preference less often than Jev alone (48.2% vs 53.6%) yet trained the stronger player: label agreement did not predict playing strength. Scale is small (63,135 pairs, 60-second games, linear evaluator), so trust the sign more than the size.
Applicability: direct. Machete's trainer could fit pairwise-preference targets from two decorrelated teachers (Stockfish 19, a Leela net) alongside score/WDL targets at zero engine-code cost; the equal-budget design is the right template for our A/B (panel vs doubled single-teacher data).
Cost/risk: low-medium. Pipeline work only; risks are teacher correlation and label provenance for a championship entry.

2. Stockfish 19 release (Stockfish team, 5 September 2026). https://stockfishchess.org/blog/2026/stockfish-19/
Core idea: not a panel average but a division of labour - hundreds of billions of training positions "all consistently rescored using a strong Leela net": one cross-paradigm teacher (MCTS + big net) relabels the corpus the alpha-beta project trains on, with quantization-aware training.
Evidence: up to +44 Elo over Stockfish 18 for the whole release; architecture, QAT and data changes are not separated, so none of the 44 can be credited to rescoring alone, and no isolated ablation was published. CCRL 40/15 listed SF19 at 3650 +/- 17 (16 October 2026).
Applicability: the strongest existence proof that a second, architecturally different teacher's labels are worth real Elo at the top level - and that one strong rescoring teacher applied consistently is the incumbent recipe, not a mixture. For Machete: rescore our self-play corpus with one strong external net before building any averaging scheme.
Cost/risk: low (offline labelling on H200s); the risk is inheriting that teacher's blind spots wholesale - exactly what a second teacher is meant to hedge.

3. Litman & Sejnowski, "All Strong Chess AIs Are Alike: Evidence for the Platonic Representation Hypothesis" (Salk Institute; arXiv:2612.09309, 6 December 2026). https://arxiv.org/abs/2612.09309
Core idea: across architectures, data and objectives (human imitation, self-play, Stockfish distillation), strong chess models converge on shared internal representations; decodability of blunders tracks strength, not training regime; a single learned linear map can stitch one model's early layers into another's late layers and the hybrid stays strong.
Evidence: representational analyses over public models of 23M-185M parameters; no Elo numbers published.
Applicability: a warning. If strong teachers mostly represent the same chess, their errors correlate and panel gains shrink to the decorrelated residue - consistent with the Jev paper needing a genuinely different second judge. Measure diversity (disagreement rates on our positions); Stockfish + Leela is the natural pair because the search paradigms differ.
Cost/risk: none as a design check; it argues against large panels.

4. Sun et al., "Distill What You Trust: Reliability-Aware Multi-Teacher On-Policy Distillation" (TrustMOPD; arXiv:2609.23697, September 2026). https://arxiv.org/abs/2609.23697
Core idea (LLM domain): replace fixed per-domain teacher routing with label-free, per-example reliability weights - each teacher's displacement from a shared reference proxies its local expertise - and distil from the weighted target.
Evidence: gap-recovery versus oracle routing rose from 54.4% to 91.5% (SINGLECAP) and 54.5% to 98.0% (MULTICAP) against the strongest label-free baseline; weights randomised independently of context did no better than uniform, so the conditioning, not the weighting machinery, carries the gain.
Applicability: transferable as an aggregation rule - weight each teacher's score per position by a local reliability proxy (agreement with its own deeper search, eval stability, phase specialisation) instead of a flat mean. Trainer-side only.
Cost/risk: medium - needs a defensible proxy and validation on our farm; the evidence is cross-domain.

5. You et al., "A Fusion of Minds: Multi-Teacher On-Policy Distillation across Dynamic Depth" (arXiv:2612.28238, 17 December 2026). https://arxiv.org/abs/2612.28238
Fusing teachers' intermediate-layer predictions closed roughly 90% of the base-to-specialist gap, beating output-only baselines by 8.2-14.5 points. Engine teachers expose no intermediate layers; the only portable idea is supervising more than the final scalar (e.g. fitting move rankings too). Noted, not actionable now.

Earlier, out-of-window (labelled as such): a May 2026 study of distilling tabular foundation models (arXiv:2605.18702) found multi-teacher averaging "does not consistently improve over the best single teacher" across 19 datasets - consistent with the in-window pattern: aggregation rule and teacher diversity, not teacher count, decide the outcome.

Verdict: ADOPT-CANDIDATE - a two-teacher panel (Stockfish + Leela) with per-position reliability weighting for rescoring Machete's training corpus, validated by an equal-budget A/B against doubled single-teacher data; flat many-teacher averaging is a SKIP on this evidence.

### Lane: ml-test-time-compute

Lane: test-time compute scaling for games, 1 Jul – 31 Dec 2026

Honest yield first: exactly one in-window paper measures inference-compute scaling curves on a chess evaluator. The rest is a compute-allocation scaling law from the LLM side, a Stockfish release, and a conference measurement of Stockfish's strength-per-node. No in-window paper on compute-optimal allocation for alpha-beta engines at long time controls appeared in my searches.

1. Efficient Thinking — Louay Alsakka, July 2026 (white paper; code/model: github.com/louayalsakka/efficient-thinking; PDF: efficientthinking.ai/efficient-thinking-1.pdf)
Core idea: fix one small evaluator (3.45M-parameter CNN, trained on the 394.7M-position Lichess cloud-eval database of Stockfish win probabilities) and vary one resource at a time — parameters, data, search — on one Stockfish ladder.
Evidence, as reported: MCTS on the frozen evaluator adds +286 Elo at 800 simulations (2448 → 2734), then ~+55 Elo per doubling, unsaturated through 12,800 sims (2967, +519 total). Growing the evaluator 1.4–2× at full data was indistinguishable from noise; 8× more training data gave ~+90 Elo. Adaptive MCTS beat fixed-depth alpha-beta at equal compute; alpha-beta plateaued (~2550) where MCTS kept climbing. Two autopsies matter as much: a wide-to-narrow cascade's apparent 4.8× efficiency gain vanished in a paired head-to-head, and an apparent +47 Elo evolutionary escape re-measured at −24 to −41 over 400 games. Committees that agreed were far more often right (94% vs 37% best-move match); voting never beat the best member. Caveats (author's): internal ladder Elo (±~100 at the top), two Apple-Silicon machines, small-compute regime.
Applicability to Machete: a measurement protocol, not a search algorithm. (a) The farm should measure Machete's own Elo-per-doubling curves (nodes at championship TC, net width, data volume) before any H200 spend — buying ~1,000× repetition of ~25M unique positions is the non-binding-lever failure this paper warns against. (b) Disagreement (static eval vs search score) is a cheap, testable effort-allocation signal for our time manager. Nothing here justifies replacing alpha-beta: the MCTS result is on a weak net at tiny budgets.
Cost/risk: LOW for the protocol and disagreement signal; MEDIUM if anyone imports the MCTS conclusion to championship alpha-beta — do not.

2. Understanding Reasoning from Pretraining to Post-Training — Shen, Li, Rahman, Sun, Goldblum, Telgarsky, Izmailov (NYU, Modal, UCLA, UIUC, Columbia), arXiv:2607.16097, 17 Jul 2026 (arxiv.org/abs/2607.16097)
Core idea: a joint pretraining–RL scaling law with chess as the testbed: ten models (5M–1B parameters) pretrained on 54B tokens of 2022 Lichess games, SFT on synthetic search traces, GRPO on 156K puzzles.
Evidence, as reported: post-RL performance at fixed RL compute is predicted by pretraining validation loss (Spearman |ρ| 0.93 → 0.99 as reference RL compute rises 10^16 → 10^20 FLOPs); the RL reward slope grows roughly linearly with log pretraining tokens (r = +0.84); the compute-optimal RL share of budget rises from ~19–20% at 50–80M parameters to 28% at 680M.
Applicability: the share of budget spent on search-driven improvement — for Machete, deeper-search labels distilled into the net rather than more raw positions — should be a measured, substantial minority, order 20–30%, growing with total budget.
Cost/risk: LOW — budget splits and experiment design, not code.

3. Stockfish 19 — Stockfish team, 5 Sep 2026 (stockfishchess.org/blog/2026/stockfish-19/)
SFNNv16, Quantization-Aware Training, and retirement of the secondary small network carried since 16.1: the leader abandoned dual-net, position-adaptive inference for one QAT net trained on hundreds of billions of positions rescored with a strong Leela net. Evidence, as reported: up to +44 Elo over Stockfish 18; no per-doubling curves published.
Applicability: do not build a big-net/small-net cascade to allocate eval compute by position type — Stockfish removed theirs, and Alsakka's cascade independently failed re-measurement. QAT is the proven route to making one net cheap enough that node volume, not eval cost, binds — relevant to our hand-rolled SIMD inference.
Cost/risk: LOW.

4. Nikolić & Vučković, SAUM 2026 conference paper (Univ. of Niš; abstract: saum.elfak.rs)
Four Stockfish transitions (11→12, 12→14, 14→17, 17→18) under one disclosed protocol: 1,000 games per match at 1, 2, 4 and 8 threads, 16,000 games, pentanomial Elo. As reported: NNUE's introduction contributed +41.5 to +56.2 Elo (37–43% of cumulative gain); later transitions added progressively less, the last only +3.9 to +8.1; gains were generally smaller at 8 threads than at 1; and Stockfish 18 searched only 39% as many nodes per game as Stockfish 11 while playing ~111 Elo stronger — evaluation quality substituted for node volume.
Applicability: at championship controls, marginal Elo lives in eval quality per node, and thread scaling saturates — measure Machete's own Elo-vs-threads and Elo-vs-nodes curves.
Cost/risk: LOW (measurement only).

5. Compute Allocation for AI Discovery and Search — Dmitry Rybin, undated technical blog (rybindmitry.github.io/blogs/compute-allocation.html; accessed 1 Jan 2027, no date shown — secondary, not an in-window primary source)
A log-linear model from public Stockfish figures: ~26 Elo per doubling of training compute (SFNNv6-era data), ~110 Elo per doubling of inference compute (20% time-odds data), ~3 Elo per doubling of tablebase compute, implying an optimal single-budget split near 18/80/2 train/inference/exact (training is paid once, inference every game).
Cost/risk: LOW as a prior; HIGH if treated as evidence.

Earlier context (pre-window): Jones (2021) found train-time and test-time compute trade off roughly order-for-order-of-magnitude in AlphaZero/Hex; Neumann & Gros give power-law Elo in parameters and compute with a compute-optimal model size. 

Verdict: ADOPT-CANDIDATE — adopt the measurement discipline (own Elo-per-doubling curves at championship TC, binding-constraint diagnosis before spend, disagreement-based effort allocation, single QAT net, no dual-net cascade); this window contains no new search algorithm worth adopting.

### Lane: ml-time-mgmt

# Learned time and effort management — datamine report (1 Jul – 31 Dec 2026)

## Headline finding

No learned or data-driven time manager for an alpha-beta chess engine was published or released in the window. Searching arXiv, Stockfish's GitHub, Lc0 and CCC coverage turned up: one general-RL paper on *learned* deliberation budgets (not chess), one large study making position criticality measurable (on human players), confirmation that top engines' time management remains hand-tuned heuristics, and two adjacent adaptive-vs-fixed allocation results.

## 1. Finding the Time to Think: Learning Planning Budgets in Real-Time RL
Muppidi, Darwish, Cope, Henriques, Foerster. arXiv:2606.26463 (v1 dated 30 June 2026 — one day before the window; its NeurIPS 2026 appearance and November revision fall inside it). https://arxiv.org/pdf/2606.26463
**Idea:** A lightweight gating policy sits on a *frozen* AlphaZero-style MCTS planner and picks a state-dependent planning budget per decision, trained with PPO in a semi-MDP where deliberation itself costs reward.
**Evidence:** Across real-time Pac-Man, Tetris, Snake, Speed Hex and Speed Go, the gate beat fixed-budget and heuristic baselines in all five at matched *average* compute (gains come from *when* compute is spent), and transferred unchanged to a two-GPU deployment. No chess results, no Elo.
**For Machete:** The window's only blueprint for a learned effort allocator. Porting it means freezing the engine, adding a tiny gate fed by cheap root features (eval trend, best-move stability, node fraction on the best move, legal-move count, phase, clock state), trained on farm games with reward = outcome minus a time-cost term. **Cost/risk: HIGH** — unproven in chess and in alpha-beta, where budget interacts with iterative deepening, aspiration and TT state; a bad gate loses games on the clock. Research spike, not a rebuild component.

## 2. Metacheck Report: Decision Time, Move Quality, and Meta-Planning in Online Chess
PsyArXiv preprint, December 2026. https://lakens.github.io/psyarxiv_metacheck/w7z5w_v1/
**Idea:** Defines VOC (value of computation) = deep-search value of the deep search's move minus deep-search value of the shallow search's move — a directly computable label for "how much would more search help here?"
**Evidence:** 6,752,392 moves from 166,063 Lichess games, Stockfish 18 at depths 1 vs 12. Median VOC was 0 — most positions gain nothing from deeper search. Longer thinking was associated with *worse* moves after difficulty adjustment, and players' VOC-responsiveness correlated with rating but did **not** significantly predict held-out performance beyond rating. No engine Elo; a cautionary measurement study.
**For Machete:** It hands us the labelling recipe. Compute VOC-style labels offline over farm positions (shallow vs deep Machete search, deep-scored) to (i) measure how much headroom criticality-based allocation has at championship controls and (ii) fit or validate our scaling rule against real labels. **Cost/risk: LOW** — farm time only, and it de-risks the whole lane.

## 3. Stockfish, H2 2026: heuristics hardened, nothing learned
Stockfish 19 (5 Sep 2026) headlined its SFNNv16 net and quantisation-aware training, not time management. The only in-window TM change found is PR #7303 (Nov–Dec 2026), "Fix degenerate originalTimeAdjust freezing time management": https://github.com/official-stockfish/Stockfish/pull/7303 — the per-game calibration `0.3272 * log10(timeLeft) − 0.4141` can yield exactly 0.0 (at ~18.45 ms left), freezing optimum time at 1 ms for the whole game; the fix defers calibration on non-positive values. Explicitly "not a strength change," bench unchanged, no Elo claimed. A 21 Dec 2026 snapshot of Stockfish's time manager (https://deepwiki.com/official-stockfish/Stockfish/4.5-time-management) confirms the production design is still formula-based: optimum/maximum bounds scaled during iterative deepening by best-move-instability and falling-eval factors. No learned component; no TM Elo gain published in the window.
**For Machete:** Two cheap lessons — the champion's TM edge is disciplined heuristics tuned at real controls (already our plan: add the node-fraction signal, tune at the championship control), and every per-game calibrated TM constant needs a degenerate-value guard plus a clock-stress test (repeated tiny `go wtime`, then a full clock) in preflight. **Cost/risk: LOW.**

## 4. Adjacent allocation evidence
Braun, "Engineering Efficient Self-Play Chess" (27 Sep 2026, https://arxiv.science/abs/2609.37447): an AlphaZero-style system trained on one 8-GPU node in 2.5 days reached 3,251 Elo [3,206, 3,297] at 100k searches/move vs a fixed-node Stockfish 13 ladder (3.25M games, ~100B simulations), with search allocation among the dimensions studied — but that is *training-time* allocation, with no isolated Elo reported. Relevant to how our labelling fleet spends nodes (deep labels only where VOC is high), not to in-game TM. **Cost/risk: LOW.**
Alsakka, "Efficient Thinking" (July 2026, https://efficientthinking.ai/efficient-thinking-1.pdf): on a frozen 3.45M-parameter evaluator, adaptive MCTS allocation beat fixed-depth alpha-beta at equal compute and kept scaling where fixed depth plateaued; search added +286 Elo at 800 simulations, ~+55 per doubling (+519 at 12,800). Small-compute, internal-ladder evidence that adaptive beats uniform allocation per unit compute. **Cost/risk: LOW** (motivation, no code).
Context: Torch beat Stockfish 257.5–242.5 in the 500-game CCC 2026 rapid final (10+3, Dec 2026) at reportedly ~10% lower NPS (201M vs 222M) — an efficiency win, but no time-management details were published, so nothing is adoptable from it.

## Not found
No in-window item describing a learned criticality model inside an alpha-beta engine, node-fraction time scaling with published Elo at real controls (Stockfish's effort/instability scaling predates the window), or any Lc0 time-manager change ("smooth" and smart pruning predate it).

## Verdict
WATCH — nothing learned shipped for alpha-beta time management in the window; adopt now only the cheap pieces (offline VOC labelling to measure headroom and fit our heuristic scaling, plus the PR #7303 guard/clock-stress test), and keep the NeurIPS gating design as a high-risk spike until someone demonstrates it in chess.

### Lane: ml-transformer-eval

# Transformer architectures for chess/board evaluation — Jul–Dec 2026

Headline finding: no in-window paper or release reported a transformer evaluator beating NNUE inside an alpha-beta engine at equal compute. The strength evidence for transformers remains MCTS+GPU (Leela); in-window work is mostly searchless, human-modelling, or interpretability.

## 1. Chessformer / Leela BT4 (flagship, just before the window)
- What: Monroe, Eilender, Chalmers, Tang, Anderson, "Chessformer: A Unified Architecture for Chess Modeling," ICLR 2026 (arXiv:2605.19091, 18 May 2026 — pre-window, the lane's anchor). https://arxiv.org/abs/2605.19091 ; Lc0 confirms the paper's Leela-CF is its BT4 net: https://lczero.org/blog/2024/02/transformer-progress/
- Idea: encoder-only transformer over 64 square tokens, a dynamic Geometric Attention Bias (GAB) instead of fixed positional encoding, and a source–destination policy head.
- Evidence: swapping Leela's CNN for Chessformer inside Lc0 gave +112 ± 7 Elo at 160k playouts, +111 at 320k, +105 ± 7 at 640k in the paper's controlled tournament. In a searchless distillation ablation at ~4M params, GAB vs absolute encoding was worth +83 Elo; at 2.5M params, no clear effect (−4). Production BT4 is 15 layers, width 1024, ~184M parameters (ChessDS card, 14 Dec 2026, https://huggingface.co/ChessDS/BT4_FT_ChessDS_Dec_26), the net Lc0 sends to TCEC/CCC.
- Applicability to Machete: validates attention-over-squares as a representation, but only where evaluation is GPU-batched and amortised over MCTS playouts; it says nothing about per-node CPU evaluation in alpha-beta. Adopting it means a GPU inference path in Mach and abandoning incremental accumulators — a different engine, not an eval swap.
- Cost/risk: HIGH as an evaluator; GAB alone is a cheap experiment if we ever train a policy head.

## 2. Tiny Chess Networks Without Explicit Search (in window)
- What: Akrit Woranithiphong, arXiv:2612.45989, 28 Dec 2026. https://arxiv.org/abs/2612.45989
- Idea: competent searchless play at extreme smallness via policy distillation, looped (weight-shared, recurrently applied) transformer blocks, pruning with regrowth, and engineered rule inputs.
- Evidence: networks of 5k–979k weights; at 8,499 weights (~20.9 KB fp16) the net plays "toe-to-toe" against Stockfish's lowest setting (1320); at 16,498 weights it "decisively beats" Stockfish 1320 and matches Maia 1900. Absolute level is club-player, not engine-class.
- Applicability: the looped-block trick suits a *small auxiliary* network — a cheap policy prior for root move ordering on CPU. Not a main evaluator.
- Cost/risk: LOW for an ordering-prior prototype; HIGH (and pointless) as an eval replacement.

## 3. Community looped-transformer releases (in window)
- What: "Bishop" (n2h4, Hugging Face, 9 Dec 2026, https://huggingface.co/n2h4/bishop) and "ChessFormer-898K" (Mehul Rao, 8 Dec 2026, https://huggingface.co/mehulrao2/chessformer): sub-1M-parameter recurrent square-token transformers with Lc0-style Smolgen attention; Bishop adds an HL-Gauss value head, Rao's a geometric attention bias.
- Evidence: Bishop (986,675 params) trained on 180M Lichess-eval positions in ~2.7 h on one RTX 4090; puzzle accuracy only, no Elo published. Rao's 898K model: 80.05% on the 10k puzzles, 2203 ± 38 searchless under a 600-game Stockfish-19 limited-strength protocol (the author flags such ratings as draw-inflated), 3188–3208 ± 57 wrapped in a Rust MCTS at 800 nodes. His 8.93M model: 83.30% puzzles, 2474 ± 66 on a 100k-node ladder.
- Applicability: existence proof that a <1M-param attention net trains in hours on one GPU — the realistic scale for a Machete policy prior. Neither integrates with alpha-beta; the numbers are not championship-comparable.
- Cost/risk: LOW to replicate; treat published Elo as indicative only.

## 4. Hybrid Chess Search (in window)
- What: "Hybrid Chess Search: Combining Alpha-Beta and Monte Carlo Tree Search on Unified Memory Architectures," IntelliSys 2026, Springer, first online 14 Aug 2026. https://link.springer.com/chapter/10.1007/978-3-032-32726-0_39
- Idea: on Apple Silicon, run alpha-beta+NNUE and transformer-MCTS in parallel, sharing state.
- Evidence: in a 322-game tournament at 300+0.1 s on an M1 Ultra, the pure alpha-beta engine was estimated ~4048 Elo (zero losses in 110 games) vs ~3724 for the hybrid; both solved 20/24 Bratko-Kopec positions. Small sample, self-estimated ratings — weak evidence, but the only in-window head-to-head adding a transformer to an alpha-beta engine, and the transformer side did not win.
- Applicability: argues against bolting an MCTS/transformer branch onto Machete's alpha-beta core.
- Cost/risk: HIGH, benefit unproven.

## 5. The cost arithmetic, documented by a peer engine (in window)
- What: haVoc engine design note "Neural evaluation: direction," 15 Aug 2026. https://github.com/mjglatzmaier/havoc/blob/HEAD/docs/neural-direction.md
- Content: an independent alpha-beta+NNUE engine kept the transformer out of the per-node evaluator on arithmetic: an incremental NNUE eval costs ~0.01–0.02 MMACs vs 7.5 MMACs for a tiny (64-wide, 2-layer) transformer and 55.4 MMACs for a 128-wide 4-layer one — three to four orders of magnitude. Their conclusion: use the transformer as a sparse policy oracle for move ordering, where the arithmetic is affordable. Lc0 repays its ~1000× node deficit against Stockfish (~100k vs ~100M nps) only via GPU-batched MCTS.
- Applicability: the most transferable analysis in the window for Machete, consistent with our clock law: eval cost is paid at every node.
- Cost/risk: LOW — a design constraint.

## 6. Interpretability items (in window)
"Playing Dumb" (Jiao et al., arXiv:2611.03439, 2 Nov 2026): fine-tuning only Maia-2's final layer lifts lowest-band best-move accuracy from 14.4% to 82.8%. "The Algorithm Is Not the Behavior" (NeurIPS 2026, 25 Sep 2026): Lc0's policy network internally computes correct puzzle solutions its output overrides. No strength gains; both warn a prior's output is not its internal judgement — relevant if a prior is used for pruning, not ordering.

## Verdict
WATCH — no in-window result justifies replacing or supplementing NNUE evaluation with a transformer inside Machete's alpha-beta search; the one affordable, evidence-supported experiment is a small looped-transformer policy prior for move ordering only, adopted only if it replicates at the championship clock.

### Lane: ml-uncertainty

# Uncertainty estimation and ensembles for evaluation — H2 2026 datamine

Headline finding: the lane was thin. Nothing published July–December 2026 reports measured Elo gains from uncertainty- or disagreement-guided search inside an alpha-beta chess engine. What appeared: one strong chess paper on mining evaluation errors (usable offline), one NNUE uncertainty design note (no experiments), one chess study where agreement predicts correctness, one cheap-ensemble method, and one rigorous negative result on disagreement under distribution shift.

## 1. Discovery of Adversarial Endgame Chess Positions
Rosenthal, Shreekumar, Song, Muller, Lei, Celik; arXiv:2612.31237, 18 Dec 2026 (extended version of a KDD 2027 paper). https://arxiv.org/abs/2612.31237
Audit an engine against tablebase ground truth for outcome-changing wrong moves. Errors cluster: near a known Stockfish error, another is 13x–46x more likely than base rate; the structure persists under MCTS and in draughts and xiangqi. Their sampler AS-LE finds 1.65x–4.1x more unique adversarial positions than adapted baselines. No tablebase or stronger engine is needed: a proxy oracle from the engine's own WDL labels at a larger search budget retains most true errors at usable precision — shallow-vs-deep disagreement is itself an error detector. Finetuning Winter's eval net on the discoveries cut AS-LE's finds against the repaired engine by 16–26% at no strength cost.
For Machete: the most usable item here, but offline — an audit loop in the data pipeline: score positions at low budget, re-score at high budget on the farm, cluster disagreements, oversample those regions next run. No engine change. Cost/risk: LOW–MEDIUM; shown on Winter, not a top-tier NNUE.

## 2. Uncertainty in NNUE
asteri.sm technical note, 27 Dec 2026. https://asteri.sm/files/2026-12-27-uncertainty
Three ways to give an NNUE an uncertainty output: (a) a second head trained with Gaussian negative log-likelihood to predict its own squared error, stop-gradient so it cannot bias the value; (b) a WDL head whose entropy is a natural uncertainty measure, trained with an MSE-assisted loss so search labels are not discarded; (c) expectile heads — outputs trained with asymmetric MSE (tau = 0.1/0.9) converging to pessimistic and optimistic values, whose spread is an asymmetric interval, better suited to chess than symmetric variance.
Evidence: none — a design note; no training runs, calibration figures or Elo results published.
For Machete: expectiles are the cheapest credible route to risk-sensitive search — two extra output buckets in the trainer, exported beside the eval; the optimistic expectile could trigger extensions, the pessimistic one veto speculative pruning, WDL entropy guide time allocation. All unproven. Cost/risk: LOW to instrument, MEDIUM to validate.

## 3. Efficient Thinking (agreement predicts correctness)
Louay Alsakka, white paper, July 2026. https://efficientthinking.ai/efficient-thinking-1.pdf (code: github.com/louayalsakka/efficient-thinking)
In a small-convnet chess testbed, unanimous model committees match Stockfish's best move 94% of the time versus 37% when all members disagree — agreement strongly predicts correctness, though it did not itself raise accuracy in their closed-loop experiments.
For Machete: supports disagreement as triage in data generation — flag self-play positions where a second, differently trained net disagrees, send them for deep re-labelling — not as a reason to spend nodes in the playing search. Cost/risk: LOW; one extra small net in the labelling fleet, and the 94/37 figures come from a small-compute regime the author scopes as such.

## 4. Covariance Last-Layer Ensembles (cov-LLE)
Gillis, Xu, Spadon, Trappenberg; arXiv:2607.23856, 26 Jul 2026. https://arxiv.org/abs/2607.23856
K linear heads on one shared frozen feature map yield ensemble disagreement at 1x backbone cost; plain last-layer ensembles collapse as members converge to the same function, and a covariance penalty on member activations restores diversity. As reported, cov-LLE recovers much of a deep ensemble's calibration (ECE 0.135 to 0.090 vs 0.035 for a K-times-cost deep ensemble) at no accuracy cost — on general ML benchmarks, no chess results.
For Machete: this maps neatly onto NNUE — the accumulator is the expensive shared part, output heads are cheap, so 4–8 diverse heads give a per-position disagreement scalar almost free. The catch is the paper's own: without the diversity penalty the heads collapse and the signal dies, so the trainer needs the covariance term. Cost/risk: MEDIUM — trainer surgery for a signal whose chess value items 2 and 3 leave unproven.

## 5. Nothing to Disagree About (the cautionary result)
Faraz Khan, Harun Siljak; arXiv preprint, 28 Nov 2026. https://arxiv.org/abs/2611.38748
In robot world models (DINO-WM on Push-T), ensemble disagreement ranks physical error fairly one step ahead in-distribution (rho = 0.56) but decays to near chance over imagined rollouts, and under real dynamics change moves the wrong way — a slippery floor doubled error while disagreement fell by a quarter. Conclusion: disagreement estimates difficulty, not novelty.
For Machete: not chess, but it names the failure mode that matters — an ensemble trained on one distribution agrees confidently on out-of-distribution positions (fortresses, rare endgames, item 1's clusters), so a disagreement gate in search would trust precisely where it should not. Validate any use on shifted position sets. Cost/risk: a risk input raising the bar for items 2–4.

Brief mentions: Scarlet II (github.com/Vpindur3000/Scarlet-II, July 2026), a hobby B* engine, plans two NNUEs whose agreement narrows an evaluation corridor — the only in-window artefact wiring disagreement into search, with no strength numbers. Afrin & Shihab (arXiv:2608.08002, Aug 2026) show for LLM judges that disagreement captures only error orthogonal to the aggregation direction while common-mode error survives averaging and is what search exploits — reason to expect alpha-beta to find an ensemble's shared blind spots, not be protected from them.

Verdict: WATCH — instrument cheaply (expectile heads; an offline shallow-vs-deep error-mining loop in the data pipeline), but nothing in the window justifies letting an uncertainty signal steer the playing search yet, and the strongest results warn the signal degrades under distribution shift.

### Lane: ml-world-models

# World models and model-based RL for board games — Jul–Dec 2026

**Headline finding.** Across seven searches (arXiv, conferences, team blogs/repos), I found no paper, release, or competition result in the 1 Jul – 31 Dec 2026 window that applies a MuZero-style learned simulator / latent world model to a board game and reports a strength or efficiency gain. The MuZero lineage was active in-window only in continuous control and LLM-written code models; the window's chess-relevant evidence is all exact-simulator MCTS. Items are ordered by relevance.

## 1. Iterative Gumbel Planning for Continuous Control
- **What:** Shaohuai Liu, Weirui Ye, Yilun Du, Le Xie; arXiv:2611.02236, submitted 1 Nov 2026 (v2, 5 Nov 2026), NeurIPS 2026. https://arxiv.org/abs/2611.02236
- **Idea:** Search returns a finite candidate set, but continuous policies are Gaussian, so distilling the winning action into a Gaussian creates a projection error with a variance-expanding gradient. IGP replaces the Gaussian with a per-dimension factorised categorical policy aligned to the search support, and pairs Gumbel Top-K sampling with an MPPI-style multi-round root refinement.
- **Evidence:** The abstract claims state-of-the-art aggregate performance and sample efficiency on DMControl and HumanoidBench, implemented on an EfficientZero multitask base; no Elo and no board-game results are published. It is the only in-window descendant of the Gumbel MuZero / EfficientZero line I found.
- **Applicability to Machete:** Gumbel planning is a policy-improvement operator for MCTS with a policy head. Machete has neither: it is alpha-beta + NNUE, where move ordering comes from TT/history/SEE, not a learned prior, and the "simulator" is exact Mach movegen. Using IGP would mean building an MCTS player and a policy network — a second engine, not a modification. The one portable nugget is conceptual: if Machete ever distils search output into a learned prior (e.g. for ordering), distil into a distribution over the actual candidate set, not a parametric approximation.
- **Cost/risk:** High. A parallel MCTS stack, new trainer targets, and a known Elo deficit versus alpha-beta at championship controls on one H200-class budget.

## 2. AlphaZero chess on consumer GPUs (technical report) — the control case
- **What:** Bertil Braun, "AlphaZero Chess" technical report, arXiv:2609.37447 (Sep 2026); repo and models public. https://arxiv.org/abs/2609.37447 and https://github.com/BertilBraun/Advanced-Techniques-in-Chess-Engines
- **Idea:** Not a learned world model — an AlphaZero-style policy/value network planned with the *exact* rules — but it is the window's best-quantified statement of what MCTS+NN achieves at small-team compute, i.e. the baseline a learned model would have to beat.
- **Evidence (as reported, vs fixed-node Stockfish 13 on a historical node-strength calibration — not FIDE or full-strength ratings):** a 6.32M-parameter convolutional net (14 residual layers, width 160, W/D/L value) reached benchmark Elo 1,658 [1,608, 1,710] policy-only, 2,456 at 100 searches/move, 2,925 at 1,000, 3,114 at 10,000, and 3,251 [3,206, 3,297] at 100,000. A post-paper 12M-parameter attention net reached 3,338 [3,293, 3,381] at 100,000 searches. Training: 8× RTX 4070 SUPER shared across self-play/learning/eval, 2.5 effective days, 408,500 optimiser steps at batch 2,048 (836.6M presentations), ~209M materialised positions, recorded narrow cost $43.20 at $0.72/hour; INT8 QAT TensorRT serving.
- **Applicability to Machete:** Confirms the structural point: in chess the dynamics are known and movegen is cheap, so MuZero's learned model buys nothing and costs accuracy and nodes/sec. The transferable parts are pipeline, not planning: quantisation-aware training with the deployed INT8 artifact being the evaluated one, strict checkpoint/replay provenance, and paired opening-matched evaluation. All fit Machete's trainer/farm discipline.
- **Cost/risk:** Low for the pipeline lessons (documentation-level); the MCTS player itself is not a candidate.

## 3. "AlphaZero from scratch, part three" (blog, 5 Nov 2026)
- **What/evidence:** mvdbk.fr, single RTX 4090. https://mvdbk.fr/blog/alphazero-from-scratch-past-the-plateau/ A v3 recipe (faster self-play loop, self-generated openings) reached ~2,000 Elo after 1.2 h and ~2,200 after 1.9 h on a 100-simulations/move ladder (±~45 Elo), ~2,520 after 8 h where v2 was at 2,080; at 800 simulations/move against strength-limited Stockfish 16, ~2,750 on that scale. Again exact-simulator planning; gains came from throughput and data curation, not learned dynamics.
- **Applicability/cost:** Low. Corroborates that at small compute, engineering the self-play loop beats algorithmic novelty; relevant to Machete's data pipeline, not its search.

## 4. CodeWM-RL (28 Dec 2026) — tangential
- **What:** Jiaxin Bai et al., HKBU Knowledge Computation Lab; arXiv:2612.44518 (via unarxived listing, 28 Dec 2026). Trains small LLMs (Qwen3.5-4B) to *write executable world-model programs* from short random-play logs, with per-component rewards and selection by usefulness to a planner.
- **Evidence:** Held-out test success 36.3% → 44.2% over fine-tuning; across 33 environments 31.8% → 47.7%; no board-game or chess results, no Elo.
- **Applicability/cost:** None for the engine — Machete's rules already exist as exact, fast Mach code, strictly better than a synthesised simulator. Noted only as the window's other "world model" release.

## Earlier work (pre-window, labelled)
DeepMind's Code World Models (arXiv Oct 2025; ICLR 2026) synthesise executable game models for MCTS in novel games — irrelevant where rules are known. TransZero (arXiv Sep 2025) parallelises MuZero tree expansion with a transformer dynamics model (up to 11× wall-clock speedup in MiniGrid/LunarLander, no board games). UniZero (2024) and EfficientZero V2 (ICML 2024) remain the most recent substantive MuZero-lineage advances; neither reported chess results.

## Verdict
**SKIP** — chess gives Machete an exact, fast simulator for free, and the Jul–Dec 2026 literature contains no learned-model board-game result to argue otherwise; keep alpha-beta + exact movegen, and take only the Gumbel line's distillation caveat and the consumer-AlphaZero pipeline discipline as background lessons.
