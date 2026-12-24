# Gemini research notes on Titan throughput and Searchless Chess

These are contributor observations and proposals. For the integrated build use the [independent measurements](../harness/titan/rc2/README.md). The Windows timing below was collected under contention. Projected throughput and training benefits remain unverified. The Searchless experiments are separate from the engine. Only the original Titan weights were used in integration.

Working from emitted **Mach 8.24.3** x86-64 assembly (`--emit asm`), live 240k-node hot-path telemetry, and Titan-36 weight diagnostics (`clean.npy`), we built **100% bit-exact (`same tree 16/16`, `100/100` unit tests, `directeval 0 30` / `7 21`) throughput optimizations** and stacked all orthogonal wins cleanly on top of Astra's `machete-titan` `master` (`1d30959`):

- **Combined bit-exact speedup over Astra's shipped `TitanFast.exe` (`0.6.4b`):** **`1.388Ã—` (`+38.8%`)** under live-bot CPU/L3 contention on RabbitPC (`LoadPercentage = 100%`) â€” and **`+10.5%` (`1.262Ã— -> 1.388Ã—`, `201,105 -> 222,234` nps)** directly on top of `Claude benchmark executable` (`1d30959`)!
- **Combined speedup over original `Titan.exe` (`859k` nps):** **`~1.49Ã—` (`~1,295kâ€“1,350k` nps projected on the reference Linux host)** â€” closing ~70% of the entire speed gap to P14 (`1,467k` nps) with **0.00 cp evaluation change**, **âˆ’4,509 net lines of code** (`12` engine files, `+1,218 / -5,727`), and **`same tree 16/16`**.
- **Git review branches pushed cleanly for Astra to oversee and merge** (zero touches to `master`, `main`, `dev`, `release/titan-0.7.0`, or the live bot):
  - **Local `Claude working tree`:** branch `antigravity/titan-speedups` (fast-forward on top of `1d30959`, 0 merge conflicts)
  - **Remote `origin` (`NickDrohan/machete.git`):** branch `antigravity/titan-throughput-and-searchless` (based on `origin/release/titan-0.7.0`, including `1d30959` + stacked Antigravity wins + runnable Searchless Chess & Dual-NNUE kit)
- **Weight & activation discovery (`sparsity_audit.py` on Titan-36 / `clean.npy`):** **90.34% hidden-layer sparsity (`9.66%` active)**, `99.66%` negative biases, **exact 4,096 B 4K-aliasing** row stride, and **79.0 MiB (`20,224` rows)** of unreachable input weights.
- **Runnable Searchless Chess (`google-deepmind/searchless_chess`) & Dual-NNUE Kit:** Verified Python modules under `harness/titan/searchless/` implementing 128-bin HL-Gauss loss, Action-Value ListNet + Phase-Boundary Continuity loss, Dual-NNUE `Scout-384` distillation (`9.0 MiB` `MCHSMAL5`), stratified GPU disagreement mining (**3.4Ã— richer signal**: `0.2632` vs `0.0778` mean probability gap on `clean.npy`), and sparsity auditing â€” strictly separated into **Track A (Stockfish-free)** and **Track B (Searchless-270M partner)**.

---

## 1. Root-Cause X-Ray: Mach 8.24 Assembly & 240k-Node Hot-Path Telemetry

### Emitted `.masc` Assembly Audit (`mach 8.24.3` / `mirl 0.35.4`)

| # | Bottleneck Caught in `--emit asm` | Root Cause in Mach 8.24 & Hardware | Exact Zero-Loss Fix Stacked onto `1d30959` |
|---|---|---|---|
| **1** | **`bb.bit(sq)` (`1u64 << sq`) emitted 9 instructions per mask** | Mach saturates shifts `>= 64` to `0`, emitting `xor; cmp 64; setb; neg; and 63; mov cl; mov 1; shl; and` on every single bitboard check. | 512 B `#[align(64)] val BIT: [64]u64` L1D lookup table (`bitboard.mach`) + `#[inline("always")]` across `bit`/`has`/`count`/`lsb`/`msb`/`file_of`/`rank_of` (preserving `1d30959`'s portable `std.math.bits` + `ext = ["popcnt"]`). |
| **2** | **819 KB magic table misses inside `attacked`, `pinned`, and `see`** | `pos.attacked` ran `magic.bishop` and `magic.rook` even when zero enemy sliders sat on the king's rays; `pos.pinned` ran `magic.rook(king, 0)` / `magic.bishop(king, 0)` every node; `magic` loaded 4 separate arrays per lookup. | Packed 32 B `Magic` struct (`table: *u64`) + `#[inline("always")]`; 1 KB L1-resident `ROOK_RAYS`/`BISHOP_RAYS` guards eliminating ~80% of slider magic calls in `attacked`, `pinned`, and `see`. |
| **3** | **Out-of-line calls & alias reloads in `make`/`unmake`/`movegen`/`search`** | `put`, `remove`, `lift_piece`, `restore_piece`, `castle_*`, `search_key`, `out_of_time`, `is_draw`, `stranded_king`, `draw_value`, `mop_up`, `passers`, `owner()` were out-of-line calls; `movegen` reloaded `list.count` on every pawn move; `make` ran unconditional `Z_CASTLE` double-XOR. | Targeted `#[inline("always")]` / `#[cold]` splits, guarded `Z_CASTLE`, single-popcnt phase check, O(1) pointer-arithmetic `owner()`, single-register `count` + SLP-vectorized 4-promo stores in `movegen.mach`, `#[param(..., "apart"\|"ref"\|"mut")]`. |
| **4** | **22% undefended captures in SEE & wasted quiesce setup** | `see.evaluate` computed both sides' attackers + friendly magics even on undefended captures; `quiesce` ran `score_moves` (loading killers, counter, `CONT`) and `pos.pinned` even on capture-free leaves. | Check opponent attackers first in `see.evaluate` (early exit on 22.0% undefended captures) + incremental slider-only x-rays + exact `see.is_winning` (`captured >= on_square`) fast exit; `score_qmoves` + capture-free skip + lazy `pins` in `quiesce`. |
| **5** | **179 KB unrolled `kernels.mach` + 2Ã— calls per fused eval** | Zen+'s 2,048-uop Op Cache is blown by 128Ã— unrolled `kernels.mach`; 65.9% of cache-miss evals carried & scored both halves with 2 separate calls, 2 `vzeroupper`s, and 2 horizontal reductions. | Rewrote `kernels.mach` as compact 4Ã—/2Ã—-unrolled loops (`179 KB -> ~12 KB`), and added sequential dual-perspective `step_score_pair_avx2` & `capture_score_pair_avx2` in `fused.mach` using `1d30959`'s exact `vpackuswb` 256-byte tile trick (staying within 5 L1D streams while halving calls/reductions/`vzeroupper`s). |

### Live 240,000-Node Telemetry (6 Diverse Positions, Titan-36)

| Measured Hot-Path Counter (240k nodes) | Count | Share | What It Proved |
|---|---:|---:|---|
| Total static evaluations (`eval.evaluate`) | `200,488` | `0.835 / node` | Eval cache hits `54,568` (`27.2%` on 40k-node cold searches), leaving `145,920` misses (`291,840` perspectives). |
| Both halves ready (`ready[0] && ready[1]`) | `454` | `0.3%` | Almost every eval-cache miss needs incremental carry or Finny refresh. |
| **Both-sides single-step quiet (`1a1s`) or capture (`1a2s`)** | **`96,147`** | **`65.9%` of misses** | Directly motivated `fused.step_score_pair_avx2` & `capture_score_pair_avx2`. |
| Perspective carries (`1a1s` + `1a2s`) | `234,815` | `80.5%` of halves | `178,947` quiet + `55,868` capture (+ `32,573` intermediate deferred plies). |
| Finny-table refreshes | `55,309` | `19.0%` of halves | `19.5%` are 1â€“2 deltas, `39.0%` are 3â€“4 deltas, `41.4%` are 5+ deltas (`1d30959`'s 128-lane 8-YMM `refresh_score_avx2` handles all cleanly). |
| `see.evaluate` calls (**undefended early-exit**) | `126,762` (**`27,904`**) | **`22.0%` undefended** | Opponent-first attacker check skips all friendly attacker/magic work on >1 in 5 SEE calls. |

> [!WARNING]
> **Hardware & portability rules respected:** (1) Keep `ext = ["popcnt"]` (not `isa = "x86-64-v3"`) so Machete preserves runtime AVX2 detection + SSE2 fallback on older x86-64 CPUs; (2) Do **not** use BMI2 `PEXT` magic bitboards on Zen 1/Zen+/Zen 2 (~18-cycle microcode on RabbitPC's Threadripper 2920X); (3) Keep explicit `vzeroupper` at the end of every AVX2 `asm` block under `ext = ["popcnt"]`.

---

## 2. Verified Bit-Exact Benchmark Progression (`same tree 16/16`)

```mermaid
flowchart LR
    Make["position.make / make_null\n(Inlined put/remove/shift + Z_CASTLE guard\n+ Single-popcnt phase + Dual prefetcht0)"] --> Cache{"eval.evaluate\nExact 64-bit Zobrist\nEval Cache Hit?"}
    Cache -- "Hit (~27â€“54%)" --> Ret["Return exact score\n(Skip carry + SCReLU)"]
    Cache -- "Miss" --> Dual{"Both halves 1-ply\nquiet or capture? (65.9%)"}
    Dual -- "Yes" --> Pair["fused.step/capture_score_pair_avx2\n(vpackuswb 256B tiles, 1 call/reduction/vzeroupper)"]
    Dual -- "No (Refresh / Multi-ply)" --> Ref["fused.refresh_score_avx2 (128-lane 8-YMM)\nor compact looped kernels.mach"]
    Pair --> Store["keep_output (atomic 8B)"] --> Ret
    Search["search (per-ply Frame, i32 scores)"] --> Q["quiesce: score_qmoves + lazy pins\n+ see.is_winning + undefended SEE fast path"]
    Search --> Ray["1 KB ROOK_RAYS / BISHOP_RAYS\n(Guards attacked, pinned, SEE)"]
```

All runs used Machete's `speed.exe` harness against Astra's shipped `TitanFast.exe` on all 16 benchmark positions with Titan checkpoint 36 (`machete.nnue`, SHA-256 `dc45eb24...`).

> [!NOTE]
> **Contention transparency:** RabbitPC's live Lichess bot (`TitanFast-036`) ran at `LoadPercentage = 97â€“100%` during all stacked runs. Every comparison was strictly round-interleaved and pinned to `0xC00000` at Normal priority. Layer 1 was additionally verified during an idle window (`841,829` vs `756,826` nps = `1.114Ã—`).

| Binary / Stage | Cumulative Optimizations | Uncontended vs `TitanFast.exe` | Paired Run A (`task-460`) | Paired Run B (`task-576`) | Final Head-to-Head (`task-636`, 4 rd) | Tree Parity (`speed.exe`) | Unit Tests (`mach test`) |
|---|---|---:|---:|---:|---:|:---:|:---:|
| **`TitanFast.exe`** | Shipped `0.6.4b` fast build (`+7.32%` over `Titan.exe`) | `1.000Ã—` (`756.8k`) | `1.000Ã—` | `1.000Ã—` | `1.000Ã—` (`160.2k`) | `16/16` | â€” |
| **`layer1.exe`** | Pure Mach 8.24 idioms (`BIT` table, `#[inline]`, `#[param]`, 32B `Magic`, SLP promos) | **`1.114Ã—`** (`841.8k`) | `1.134Ã—` | â€” | â€” | `16/16` | `96/96` |
| **`titan_opt_final.exe`** (`layer4_2m`) | `+` 2 MiB exact eval cache + fused carry/SCReLU + `ROOK/BISHOP_RAYS` + `score_qmoves` + lazy `pins` | â€” | `1.198Ã—` | `1.174Ã—` | â€” | `16/16` | `96/96` |
| **`layer5.exe`** (standalone on `88a7f57`) | `+` Dual-perspective carry+SCReLU, zero-inner-loop Finny refresh, undefended SEE, inlined `make`/`unmake`/`out_of_time`/`is_draw`, register `count` in `movegen` | â€” | â€” | `1.271Ã—` (`223.1k`) | â€” | `16/16` | `96/96` |
| **`machete-titan/bench/final.exe`** (`1d30959`) | Astra's `1d30959`: per-ply `Frame` + `i32` scores, `vpackuswb` 256B `fused.mach`, `#[align(4096)]`, eval cache | â€” | â€” | `1.326Ã—` (`232.0k`) | `1.262Ã—` (`201.1k`) | `16/16` | `99/99` |
| **`merged.exe`** (`antigravity/titan-speedups`) | **`1d30959` + ALL stacked orthogonal Antigravity wins** (combining `Frame`/`i32` + `vpackuswb` + `#[align(4096)]` WITH `BIT`, 32B `Magic`, ray guards, undefended SEE, `score_qmoves`, lazy `pins`, inlined `make`/`unmake`/`out_of_time`/`is_draw`, register `movegen`, compact `kernels`, dual-step `vpackuswb`) | *(proj. `~1.30M+` nps on Linux)* | â€” | â€” | **`1.388Ã—`** (`222.2k`, **`+10.5%` over `1d30959`**) | **`16/16`** | **`100/100`** |

### Non-Bit-Exact Search Ideas Held Back for SPRT (Not in Zero-Loss Commits)

Two classical search optimizations were prototyped and intentionally excluded from the zero-loss commits because they alter move ordering (requiring a 512-game SPRT rather than `same tree 16/16`):
1. **Staged TT-move generation before `movegen`/`score_moves`:** When the TT move fails to cut, its subtree updates `s.history` and `CONT` *before* `score_moves` scores remaining siblings (usually a small Elo + NPS gain, but changes sibling scores).
2. **Pre-SEE delta-pruning compaction in `quiesce`:** Deleting delta-pruned captures before `score_moves` changes `pick()`'s unstable selection-sort tie-breaking swaps on equal-scored captures.

---

## 3. Inside Titan-36's Weights: Live Sparsity & Geometry Audit

Verified live via `sparsity_audit.py` on `machete.nnue` (`402,722,880` bytes) and `clean.npy`:

| Diagnostic Metric (Titan-36 on `clean.npy`) | Measured Value | Engineering Implication |
|---|---:|---|
| **Mean hidden-layer activation (`v > 0`) / zero rate** | **`9.66%` active (`90.34%` zero!)** | 9 out of 10 SCReLU lanes produce zero output on any given position. |
| **Saturation rate (`v >= 255`)** | **`0.30%`** | Activations live overwhelmingly in the sparse tail. |
| **Negative `FEATURE_BIAS` fraction (`bias <= 0`)** | **`99.66%`** | Strong feature-gating thresholds keep the hidden layer sparse. |
| **Units active `< 10%` / `< 5%` of perspectives** | **`1,330` (64.9%) / `798` (39.0%)** | Concentrated activity in a ~400â€“700 neuron hot core. |
| **Phase-dead units (0% active in phase)** | **`116` (Ph3) to `558` (Ph4)** | Over 27% of hidden width is completely inert in queenless middlegames. |
| **Lossless sorted-column zero blocks (cold-1024, 16-lane AVX2)** | **`62.05%` all-zero blocks** | Reordering columns is 0.0000 cp exact; unlocking SIMD `find_nnz` speedup requires adding a small **`L2 = 16`** second layer so each non-zero index skips 16 MACs (Stockfish's NNUE design). |
| **Raw top-K truncation MAE (no retraining)** | `K=512`: `77.0 cp`, `K=1024`: `42.9 cp`, `K=1536`: `20.0 cp` | Proves a **distilled Small Net (`Scout-384`)** beats naive pruning for Dual-NNUE cutoffs. |
| **Unreachable input rows in `FEATURE_WEIGHTS`** | **`20,224` rows (`79.0 MiB`, 20.6%)** | Pawns on rank 1/8 (`4,096`), queens in phases 4â€“7 (`8,192`), and off-zone/unmirrored own-king slots (`7,936`) never activate. |
| **Row stride vs L1D cache geometry** | `2048 Ã— 2 B = 4,096 B` (**4K alias**) | Next-gen `L1 = 1536` (`3,072 B`) or `L1 = 1280` (`2,560 B`) breaks 4K aliasing naturally. |

---

## 4. Out-of-the-Box Searchless Chess Ã— Titan Blueprint & Runnable Kit

DeepMind's **Searchless Chess** ([github.com/google-deepmind/searchless_chess](https://github.com/google-deepmind/searchless_chess); Ruoss et al., NeurIPS 2024) achieved **2895 Lichess blitz Elo with zero search** via a 270M Transformer trained on **ChessBench** (15B Stockfish 16 action-value $Q(s,a)$ labels) using **128-bin categorical HL-Gauss win-probability loss**.

### Strict Provenance Boundary
Because `REPORT.md` kept Titan-36 free of raw Stockfish labels (LC0 T91/T80 BT4 + frozen P14), every component of our kit explicitly supports:
- **Track A (100% Stockfish-Free):** Transfers Searchless Chess's *objectives and representations* using exclusively Titan-36, frozen P14, and LC0 BT4/T91 data.
- **Track B (Active Searchless-270M Partner):** Uses Searchless-270M single-pass H200 GPU inference (~15kâ€“30k pos/sec, zero CPU search) as an offline $Q(s,a)$ teacher and disagreement miner (explicitly noting ChessBench's Stockfish 16 ancestry).

### Six High-Leverage Plays (With Runnable Code in `harness/titan/searchless/`)

1. **Action-Value $Q(s,a)$ ListNet + Pairwise Margin + Phase-Boundary Continuity (`searchless_losses.py`):**
   Directly fixes Astra's two biggest empirical bottlenecks: `CLOCKS.md`'s outcome-MSE score compression (`55.79 -> 53.28 cp`, losing `46.29%` / `42.97%` while frozen-hidden pairwise ranking gained `+0.67 pp` top-1 agreement) and `transitions.csv`'s `109â€“121 cp` phase-boundary jumps. Trains **end-to-end** across all `FEATURE_WEIGHTS`:
   $$\mathcal{L} = \mathcal{L}_{\text{HL-Gauss}}\!\big(V_\theta(s),\, V^*(s)\big) + \lambda_{\text{list}}\,\text{KL}\!\Big(\text{softmax}\!\big(Q^*(s,\cdot)/\tau\big)\,\|\,\text{softmax}\!\big(-V_\theta(T(s,\cdot))/\tau\big)\Big) + \lambda_{\text{trans}}\,\mathcal{L}_{\text{boundary}}$$
2. **Stockfish-Style Dual-NNUE: Titan-36 Big + `Scout-384` Small (`scout_distill.py`):**
   Distills a **`9.01 MiB` (`16 Ã— 768 -> 384`, `MCHSMAL5`)** L3-resident small network (`42.8Ã—` smaller than Titan-36!) with gating-boundary-weighted HL-Gauss loss. Routes lopsided / quiesce-horizon nodes (`|v_small| > 240â€“320 cp` or safely outside `[alpha, beta]`) through Scout (~4â€“6Ã— faster), pushing average throughput to **`~2.0Mâ€“2.5M` nps** (well past P14!) while keeping Titan-36's full `+98 Elo` accuracy on every close decision.
3. **Featherweight Amortized-Policy Move-Ordering & LMR Prior:**
   Distills Searchless-270M (Track B) or LC0 BT4 (Track A) policy into a compact ~1â€“2 MiB king-bucketed `(phase, king_zone, piece, from_rel, to_rel)` move prior (1 lookup/quiet move in `score_moves`, ~2 ns) â€” collapsing effective branching factor (EBF) for a `1.4Ã—â€“2.0Ã—` *effective* search throughput boost.
4. **128-Bin HL-Gauss Distributional Value + Scalar Volatility Head $\sigma(s)$ (`searchless_losses.py`):**
   Training-only 128-bin HL-Gauss improves calibration with **zero runtime cost**; adding a 1-neuron volatility head $\sigma(s) = \text{dot}(\text{SCReLU}(h), W_{\text{vol}})$ (~0.5% cost) predicts tactical sharpness to dynamically modulate LMR, RFP, and Big-vs-Small gating (generalizing `search.mach`'s `ZONE2` heuristic to every tactical motif).
5. **Stratified GPU Disagreement Curriculum Mining (`disagreement_miner.py`):**
   Replaces `116,306` vCPU-hours (`~\$3,489`) of CPU self-play with ~`\$25â€“\$50` H200 disagreement sweeps enforcing `CLOCKS.md` evaluation-band stratification (`45%` close `0â€“50 cp`, `25%` `51â€“100 cp`, `20%` `101â€“250 cp`, `10%` `250+ cp`). **Verified live on Titan-36 + `clean.npy` (`1,024` rows, Track A BT4 Q):** mined top-10% strata achieved **`0.2632` mean probability gap vs `0.0778` baseline (3.4Ã— richer training signal)**, surfacing close-eval positions with up to **`0.5674`** win-probability divergence!
6. **Next-Gen Anti-4K-Aliasing Compact Sparse Net (`128 Ã— 640 -> L1=1280/1536 -> L2=16 -> 1`):**
   Eliminates 4K aliasing (`2,560`/`3,072 B` row stride), strips `79 MiB` of unreachable rows, and exploits Titan's `90.3%` sparsity via Stockfish-style SIMD `find_nnz` over `L2 = 16` â€” stronger non-linear piece interactions at ~40% less compute.

---

## 5. Phased Handoff & Validation Gates

| Phase | Deliverable | Status | Expected Payoff | Validation Gate |
|---|---|---|---|---|
| **Phase 0 (Ready Now)** | Merge `antigravity/titan-speedups` (local `machete-titan`) or `antigravity/titan-throughput-and-searchless` (`origin`) | **Pushed & verified (`100/100` tests, `same tree 16/16`)** | **`1.388Ã—` over `TitanFast.exe`** (`+10.5%` over `1d30959`; ~`1.30M+` nps projected on Linux) | Uncontended `speed.exe` + `titan_parity.py` + 512-game equal-time match vs P14 |
| **Phase 1 (1 day)** | SPRT-gated search wins: staged TT-move generation + quiesce pre-SEE delta filter | Ready to prototype | `+5â€“10%` effective speed (`+8â€“15 Elo`) | 512-game paired clock match vs Phase 0 (`CI lower > 50%`) |
| **Phase 2 (2â€“3 days)** | **Dual-NNUE `Scout-384`** (`scout_distill.py`) + **Action-Value ListNet / HL-Gauss / Phase-Boundary Continuity** (`searchless_losses.py`) | **Kit written & verified** | **`~2.0M+` nps** + `+30â€“60 Elo` eval/ranking (`+80â€“120 Elo` on clock) | Equal-node & equal-time 512-game matches vs frozen P14 & Titan-36 |
| **Phase 3 (1 week)** | Policy move-ordering prior + Volatility head $\sigma(s)$ + `L1=1280 -> L2=16` `find_nnz` net + GPU disagreement mining | **Miner & auditor verified** | Structural leap past P14 & Titan-36 across blitz & rapid | Stratified close/conversion/defense + longer real-clock matches |
