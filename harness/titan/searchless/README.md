# Searchless Chess & Dual-NNUE Kit for Machete Titan

Companion training, distillation, mining, and weight-auditing toolkit inspired by DeepMind's
[Searchless Chess](https://github.com/google-deepmind/searchless_chess) (Ruoss et al., NeurIPS 2024)
and grounded in Titan 0.6.4b/0.7.0 diagnostics (`REPORT.md`, `CLOCKS.md`, `transitions.csv`).

## Provenance Tracks

- **Track A (Stockfish-Free):** Keeps Titan's LC0 BT4 / P14 lineage clean — uses `HLGaussLoss`,
  `ActionValueListNetLoss`, `PhaseBoundaryContinuityLoss`, `ScoutNet` distillation, and stratified
  disagreement mining solely against Titan-36, frozen P14, and LC0 BT4/T91 data.
- **Track B (Active Searchless-270M Partner):** Uses precomputed Searchless-270M single-pass GPU
  inference for dense action-value $Q^*(s, a)$ supervision and disagreement mining (noting
  ChessBench's Stockfish 16 ancestry).

## Files

| File | Purpose | Dependencies |
|---|---|---|
| `searchless_losses.py` | 128-bin `HLGaussLoss`, `ActionValueListNetLoss`, `PhaseBoundaryContinuityLoss`, `VolatilityHeadLoss`, and `TitanSearchlessHead` drop-in for `training/model.py` | PyTorch |
| `scout_distill.py` | Dual-NNUE `Scout-384` Small Net (`16 x 768 -> 384`, `9.01 MiB`, `MCHSMAL5`) distiller & exact int16/int32 quantizer | PyTorch + NumPy |
| `disagreement_miner.py` | Stratified GPU/NumPy disagreement curriculum miner enforcing `CLOCKS.md` eval bands (`0-50`, `51-100`, `101-250`, `250+` cp) | Pure NumPy |
| `sparsity_audit.py` | Reproducible Titan-36 hidden-layer sparsity (`90.34%` zero), 4K-aliasing, unreachable-row (`79.0 MiB`), and lossless column-permutation auditor | Pure NumPy |

## Quick Verification Commands (Pure NumPy)

```bash
python sparsity_audit.py --nnue path/to/machete.nnue --rows path/to/clean.npy --limit 2048
python disagreement_miner.py --nnue path/to/machete.nnue --rows path/to/clean.npy --limit 4096 --top-frac 0.10
```
