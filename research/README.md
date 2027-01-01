# Machete research · 94 reports

Muse collected these reports on 1 January 2027. Each topic links to its full text in one of the [three original documents](https://github.com/NickDrohan/machete/commit/9773bcc8e8f310b1210f7610ed697dd3da49338c). Use the report ID when citing a proposal in an experiment.

Start with [chess](#chess), [ideas from other fields](#ideas-from-other-fields) or [research by source](#research-by-source). For Machete’s own tests and decisions, read the [decision record](../DECISIONS.md#search-and-learning). Verify numerical claims against the cited studies before relying on them.

## Chess

[Wave 1 synthesis · 50 reports](ml-datamine-2027/ml-datamine-synthesis-2027.md)

How do search, evaluation and training work in chess engines?

| Full report | Report ID |
|---|---|
| [Chess960 and variants](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-960-variants) | `ml-960-variants` |
| [Engine tuning and experiment design](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-autotuning) | `ml-autotuning` |
| [Auxiliary prediction tasks](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-auxiliary) | `ml-auxiliary` |
| [Benchmarks and datasets](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-benchmarks) | `ml-benchmarks` |
| [Opening books](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-book-learning) | `ml-book-learning` |
| [Sparse and conditional evaluation](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-conditional-compute) | `ml-conditional-compute` |
| [Continual learning](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-continual) | `ml-continual` |
| [Curriculum and opening generation](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-curriculum) | `ml-curriculum` |
| [Sample efficiency](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-data-efficiency) | `ml-data-efficiency` |
| [Diffusion for planning](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-diffusion-planning) | `ml-diffusion-planning` |
| [Distillation](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-distillation) | `ml-distillation` |
| [Endgame learning and tablebases](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-endgame-learning) | `ml-endgame-learning` |
| [Energy efficiency](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-energy) | `ml-energy` |
| [Symmetry and equivariance](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-equivariance) | `ml-equivariance` |
| [Robustness and exploitability](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-exploitability) | `ml-exploitability` |
| [Foundation models for chess](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-foundation-finetune) | `ml-foundation-finetune` |
| [Board graphs](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-gnn-board) | `ml-gnn-board` |
| [GPU batching in alpha-beta](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-gpu-batch-eval) | `ml-gpu-batch-eval` |
| [Human play models](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-human-models) | `ml-human-models` |
| [Hypernetworks](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-hypernetworks) | `ml-hypernetworks` |
| [Interpretability](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-interpretability) | `ml-interpretability` |
| [Inference kernels](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-kernels) | `ml-kernels` |
| [Population and league training](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-league) | `ml-league` |
| [Learned search control](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-learned-search) | `ml-learned-search` |
| [Chess reasoning with language models](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-llm-chess) | `ml-llm-chess` |
| [Long context and memory](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-longcontext) | `ml-longcontext` |
| [Monte Carlo tree search hybrids](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-mcts-hybrids) | `ml-mcts-hybrids` |
| [Opponent adaptation](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-meta-learning) | `ml-meta-learning` |
| [Mixture of experts](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-moe-eval) | `ml-moe-eval` |
| [Move ordering](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-move-ordering) | `ml-move-ordering` |
| [Multi-task heads](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-multitask-heads) | `ml-multitask-heads` |
| [NNUE architecture](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-nnue-advances) | `ml-nnue-advances` |
| [Offline reinforcement learning](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-offline-rl) | `ml-offline-rl` |
| [Opening theory](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-opening-theory) | `ml-opening-theory` |
| [Move preferences and contrastive learning](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-preference) | `ml-preference` |
| [Quantization](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-quantization) | `ml-quantization` |
| [Quiescence and the horizon](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-quiescence) | `ml-quiescence` |
| [Scaling laws](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-scaling-laws) | `ml-scaling-laws` |
| [Search-free play](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-searchfree) | `ml-searchfree` |
| [Self-play reinforcement learning](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-selfplay-rl) | `ml-selfplay-rl` |
| [Self-supervised pretraining](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-selfsupervised) | `ml-selfsupervised` |
| [State-space models](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-ssm-mamba) | `ml-ssm-mamba` |
| [Synthetic data](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-synthetic-data) | `ml-synthetic-data` |
| [Tactics and solvers](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-tactics) | `ml-tactics` |
| [Teacher panels](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-teacher-panels) | `ml-teacher-panels` |
| [Test-time compute](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-test-time-compute) | `ml-test-time-compute` |
| [Clock and effort management](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-time-mgmt) | `ml-time-mgmt` |
| [Transformer evaluation](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-transformer-eval) | `ml-transformer-eval` |
| [Uncertainty and ensembles](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-uncertainty) | `ml-uncertainty` |
| [World models](ml-datamine-2027/ml-datamine-synthesis-2027.md#lane-ml-world-models) | `ml-world-models` |

## Ideas from other fields

[Wave 2 synthesis · 20 reports](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md)

Which techniques might transfer to chess? This wave includes the owner’s proposals on geometric rays and per-piece evaluation.

| Full report | Report ID |
|---|---|
| [Combinatorial optimization](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-combinatorial-optimization) | `ml2-combinatorial-optimization` |
| [Diffusion and flow models](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-diffusion-transfer) | `ml2-diffusion-transfer` |
| [Forecasting ensembles and calibration](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-forecasting-ensembles) | `ml2-forecasting-ensembles` |
| [Geometric rays and piece interactions](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-geometric-rays) | `ml2-geometric-rays` |
| [Learned optimizers](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-learned-optimizers) | `ml2-learned-optimizers` |
| [Language model inference systems](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-llm-inference-transfer) | `ml2-llm-inference-transfer` |
| [Neuro-symbolic feature discovery](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-neuro-symbolic) | `ml2-neuro-symbolic` |
| [Other games and Go transformers](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-other-games) | `ml2-other-games` |
| [Per-piece evaluation and advocacy](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-piece-agents) | `ml2-piece-agents` |
| [Representation geometry](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-representation-theory) | `ml2-representation-theory` |
| [Retrieval and memory](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-retrieval-memory) | `ml2-retrieval-memory` |
| [Reinforcement learning outside games](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-rl-algorithms) | `ml2-rl-algorithms` |
| [Sequence models revisited](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-sequence-models-revisit) | `ml2-sequence-models-revisit` |
| [Drafting and verification](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-speculative-verification) | `ml2-speculative-verification` |
| [Verified synthetic data](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-synthetic-data-engines) | `ml2-synthetic-data-engines` |
| [Test-time training](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-test-time-training) | `ml2-test-time-training` |
| [Automated theorem proving](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-theorem-proving) | `ml2-theorem-proving` |
| [Vision representations and latent prediction](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-vision-representations) | `ml2-vision-representations` |
| [Visual chess models](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-vlm-chess) | `ml2-vlm-chess` |
| [World models outside chess](ml-datamine-2027/ml-datamine-wave2-synthesis-2027.md#lane-ml2-world-models-transfer) | `ml2-world-models-transfer` |

## Research by source

[Wave 3 synthesis · 24 reports](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md)

What did researchers find across different venues and disciplines? This wave groups findings by source and leaves their relevance to Machete open.

| Full report | Report ID |
|---|---|
| [NeurIPS 2026](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-neurips--neurips-2026-harvest) | `ml3-neurips` |
| [ICML 2026 and ICLR 2027](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-icml-iclr--icml-2026-and-iclr-2027-harvest) | `ml3-icml-iclr` |
| [Google DeepMind](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-deepmind--google-deepmind-harvest) | `ml3-deepmind` |
| [OpenAI and Anthropic](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-openai-anthropic--openai-and-anthropic-harvest) | `ml3-openai-anthropic` |
| [Meta FAIR and Google Research](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-meta-google--meta-fair-and-google-research-harvest) | `ml3-meta-google` |
| [Learning theory and statistics](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-theory--learning-theory-and-statistics-harvest) | `ml3-theory` |
| [Neuroevolution](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-neuroevolution--neuroevolution-and-unconventional-computing-harvest) | `ml3-neuroevolution` |
| [Physics](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-physics-ml--ml-for-physics-harvest) | `ml3-physics-ml` |
| [Biology and chemistry](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-bio-ml--ml-for-biology-and-chemistry-harvest) | `ml3-bio-ml` |
| [Mathematics](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-math-ml--ml-for-mathematics-harvest) | `ml3-math-ml` |
| [Neuroscience](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-neuro-inspired--neuroscience-inspired-ml-harvest) | `ml3-neuro-inspired` |
| [Robotics](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-robotics--robotics-foundation-models-harvest) | `ml3-robotics` |
| [Interactive worlds](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-generative-worlds--interactive-generative-worlds-harvest) | `ml3-generative-worlds` |
| [Audio and speech](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-audio-speech--audio-and-speech-ml-harvest) | `ml3-audio-speech` |
| [Small models](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-small-models--small-model-surprises-harvest) | `ml3-small-models` |
| [Training data](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-data-breakthroughs--training-data-breakthroughs-harvest) | `ml3-data-breakthroughs` |
| [Optimization](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-optimization--optimisation-surprises-harvest) | `ml3-optimization` |
| [Unconventional architectures](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-architecture-oddities--architecture-oddities-harvest) | `ml3-architecture-oddities` |
| [Scientific instruments](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-instruments--ml-at-scientific-instruments-harvest) | `ml3-instruments` |
| [Game theory and mechanism design](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-mechanism-design--game-theory-and-mechanism-design-ml-harvest) | `ml3-mechanism-design` |
| [Self-improving systems](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-self-improving--self-improving-systems-harvest) | `ml3-self-improving` |
| [Scaling and benchmark failures](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-scaling-breaks--scaling-surprises-and-benchmark-breaks-harvest) | `ml3-scaling-breaks` |
| [Collective intelligence](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-collective--collective-intelligence-and-human-ai-teaming-harvest) | `ml3-collective` |
| [Independent and open-source research](ml-datamine-2027/ml-datamine-wave3-cabinet-2027.md#ml3-weird-shelf--the-weird-shelf-independent-and-open-source-surprises) | `ml3-weird-shelf` |
