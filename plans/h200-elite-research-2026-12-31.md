# Machete · Overnight H200 Runbook & 2027 Elite-Engine Research Suggestions

**Prepared by:** AGY (6 parallel read-only Gemini Helium audits)  
**Context revision:** `NickDrohan/machete dev` at `87398c89b08ed46ed620f560abe4f62027c3c4e1` (31 December 2026)  
**Reference build audited:** **Machete 0.7.4 RC3** (`RC1` search + compact Titan II `Direct16B`; published `v0.7.3`)  
**Audience:** Astra (overnight H200 session) and contributors preparing the 0.7.5 → 0.8+ championship campaign  
**Goals:** Lichess **2900+** across competitive formats (Blitz first) and **2027 CCC** contention vs. Stockfish, Torch, PlentyChess, Obsidian, Alexandria, and Viridithas.

---

## 0. Read First: Why NOT to Repeat Titan II's December H200 Recipe

Direct inspection of Titan II's `training-code.tgz:{campaign,fast,feed}.py`, RC3's `nnue.mach`, and the December postmortems (`Mid31`, `delta-064b`, `panel-064b`, `CLOCKS.md`, `Clock28/29`) shows that **six concrete structural defects**—not insufficient GPU hours—caused December's plateau:

1. **0% game-outcome WDL target (`campaign.py`):** `loss = (m(r).sigmoid() - (0.5 + r[:,64]/64000)).square().mean()`. Pure BT4 Q-MSE anti-correlated with match play across `delta-064b` (lowest Q-MSE arm scored lowest at `40.50%`) and `CLOCKS.md` (lower MSE compressed score spread `55.79 → 53.28 cp` and lost `46.29%`).
2. **Five optimizer & loader bugs (`campaign.py`, `feed.py`):**
   - `AdamW(..., weight_decay=0)` (zero regularization).
   - LR floor never decays below **35% of peak** (`0.35 + 0.65 * cos²(...)`), preventing final basin convergence, with an abrupt `2.14×` cliff at the T91→T80 boundary.
   - **No global shuffling:** `feed.py` streams 11 T91 files sequentially, then 6 T80 files, permuting only within `2^25` shards.
   - **No per-step QAT:** `clamp_(-1.98, 1.98)` ran only at checkpoints (every ~268M rows), with zero STE rounding for integer SCReLU `((clip(v,0,255)²) >> 8)`.
   - **90.34% dead/zero hidden activations** (`99.66%` negative biases, only `0.30%` saturated vs P14's `2.29%`).
3. **Lossy post-hoc 4096→2048 projection:** `Direct16B` averaged diverged paired neurons `(w_i + w_{i+2048})/2` with **zero QAT or distillation fine-tuning** afterward (paired correlation had already decayed to `0.471`).
4. **Shallow 1-layer, 8× phase-duplicated FT hits a Pareto wall (`nnue.mach:66–115, 1318–1337`):**
   - Exact topology is `((8 material phases × 32 mirrored king squares) × 768) → 2048×2 → 1` across 8 linear output buckets (`402.7M` dense params; **99.991%** in FT, only `32,776` in heads).
   - **Zero hidden depth (no L2/L3), zero pairwise multiplication, zero PSQT residual, zero factorized virtual features.** Both perspectives meet only in a linear sum, preventing cross-perspective tactical/king-safety conjunctions (and explaining why `Mid31`/`Mid31B` linear head edits stalled).
   - Phases 6–7 consume **25% of the file (~155–201 MB)** for **0.42%** of middlegame evaluations (`42,758 / 10,142,786`); bank exposure spanned **128 to 8.41B** perspectives; every phase-crossing capture triggers a **dual Finny refresh**; and `2048 × 2 B = 4,096 B` rows hit exact **4K page aliasing** and thrash L3 + L2 STLB (`151,792–196,608` pages vs 1.5k–3k TLB entries).
5. **59.7% quiescence stand-pat distribution mismatch (`Mid31` telemetry):** `6,055,734` of `10,142,786` actual RC3 NNUE calls at 64k nodes occurred at **quiescence stand-pat**, yet zero training targets explicitly matched qsearch stand-pat leaves.
6. **Repeated exposures ≠ unique positions:** Titan II's 25.73B exposures/arm repeatedly re-read the same 17 BT4/T91/T80 sources that the inherited Titan init had already seen.

---

## 1. Prioritized Overnight H200 Runbook (8–12 Hours, Single H200 141 GB HBM3e)

An H200 has 141 GB HBM3e (4.8 TB/s) and ~50 MB L2. **Compact architectures (`33–125 MB`) train 5×–15× faster per sample than Direct16B's 402.7M-param FT.** Sequence tonight's budget into three gated runs:

### Run 1 (~45–60 min) — Zero-Engine-Change Drop-In Gate: QAT + Distillation Recovery of `Direct16B`

**Goal:** Measure immediately whether fixing `campaign.py`'s optimizer/QAT bugs and undoing the naive `4096 → 2048` averaging yields a free drop-in RC3 upgrade (`MCHTWIN2`/`MCHPRN01`, **zero Mach code changes required**).

- **Init & Teacher:** Start from `Direct16B.nnue` (or `TitanII-direct-resume.pt` projected), using `Direct16B-full.nnue` (4096-wide parent already archived in `titan-ii-20261225`) as a soft logit teacher alongside real game outcomes.
- **Fixes to apply simultaneously:**
  1. **Per-step STE QAT** matching `nnue.mach:113–114, 1304–1335` exact integer SCReLU (`clip(v, 0, 255)`, `(c*c) >> 8`, `QA=255, QO=256, SCALE=150`).
  2. **Loss:** Blend game-outcome WDL + search/BT4 target (`lambda` annealed `0.85 → 0.65` or `1.0 → 0.70`, `pow = 2.5`) + soft distillation from `Direct16B-full` logits (replace pure 0%-WDL Q MSE).
  3. **Optimizer & Shuffle:** Global block-interleaved shard shuffle (never sequential T91→T80), `AdamW(weight_decay=1e-4)` (0 on biases), WSD/cosine decay all the way to **`0.01×` peak** (not `0.35×`!), and **SWA** across the final 15–20% decay tail.
- **Logging & Gate:**
  - Log: unique positions, static disagreement vs `Direct16B-full`, **score spread (`std cp`)** (must not collapse like `CLOCKS.md`), and hidden zero/saturation %.
  - **Promote** only if it beats RC3 on unseen swapped-color paired clocks (UHO `10+0.1` → `30+0.3` Pentanomial SPRT). **Expected upside:** `+15 to +40 Elo` if projection loss was substantial; either way, cleanly closes the Direct16B chapter in <1 hour.

### Run 2 (~4–6 hours) — Main Championship Bet: Compact Shared-FT Deep NNUE (`N3`)

**Goal:** Break out of Direct16B's shallow/621 MB Pareto wall with a 2025–2026 top-5 architecture that is **10–19× smaller, ~1.4–2.0× faster on CPU (L3-resident, zero phase refreshes, no 4K alias), and dramatically more expressive**.

- **Architecture (`N3`):**
  - **Inputs:** Drop `LAYERS=8` from the FT → **1 shared `HalfKAv2_hm`** table (`16` or `32` horizontally mirrored king buckets × `704` or `768` piece-square features) + **zero-initialized factorized virtual features** (shared unbucketed `768` PSQ table trained jointly and **folded into the real FT at export for 0 runtime cost**—eliminating rare-bank starvation).
  - **L1 (Accumulator):** **`1536` per perspective** (or `1280`; non-4K-aligned `3,072 B` / `2,560 B` stride!) → **Pairwise SCReLU** (halving `2×1536` → `1536` or `2×768` nonlinear products).
  - **Deep Head:** **`L2(16 or 32) → L3(32) → 1`** across **8 material output stacks** + **PSQT residual** (8 buckets).
  - **Footprint:** `~33 MB` (16 king buckets) or `~66 MB` (32 king buckets) — down from `621–805 MB`! Per-thread Finny cache drops **`136.1 MiB → 12.8 MiB`**.
- **Trainer & Recipe:**
  - Prefer **`jw1912/bullet`** (MIT-licensed Rust/CUDA fused trainer; 100% original Machete architecture & weights) or a globally shuffled fused Triton pipeline with packed streaming.
  - **Supervision:** **`eval_scale = 360–400`** (fixes `SCALE=150` saturation past `±700 cp` that kills endgame conversion gradients), annealed WDL+eval **`lambda: 0.85 → 0.65`** (or `1.0 → 0.70`), **`pow = 2.5–2.6`** or WDL cross-entropy / HL-Gauss.
  - **Optimization:** Fresh random init (zero inherited T91/T80 bias), `Ranger` or `AdamW(wd=1e-4..1e-3)`, **WSD schedule decaying to `0.01×` peak**, **SWA**, and **STE QAT** over the final 20–25%.
  - **Data Hygiene:** Deduplicate / count **UNIQUE positions** separately from exposures; filter out `in_check` and **capture/promotion bestmoves** where move metadata exists; cap naturally weighted 6-piece endgame positions at **3–5%** inside main endgame buckets (zero extra runtime branch).
  - **Optional Training-Only Auxiliary Head:** If the stream carries best-move / MultiPV labels, attach a lightweight **policy head** during training to enrich FT gradients and **discard it at export (0% inference cost)**.
- **Expected upside (once wired into Mach):** **`+60 to +120 Elo`** (combined nonlinear expressivity + `1.4–2.0×` NPS + L3 residency + factorizer generalization).

### Run 2b (~30–45 min Companion on the Same Stream) — `SmallNet` for 59.7% QSearch Stand-Pat (`N4`)

**Goal:** Train a **`~3–6 MB` SmallNet (`L1 = 128` or `256`, shared `HalfKAv2_hm` + PSQT)** on the exact same globally shuffled stream (weighted toward `|eval|` extremes + quiet stand-pat positions).
- RC3's `Mid31` instrumentation proved **59.7% of all actual NNUE evals are quiescence stand-pats**. A `128`-wide SmallNet touches `256 B` vs Direct16B's `4,096 B` (**16× less memory traffic**), unlocking **+15–35% NPS (`+15 to +35 Elo`)** via lazy BigNet gating (Stockfish 17+ style) once the dual-net Mach path lands.

### Run 3 (~2–3 hours Exploratory, If Budget Remains) — `FullThreats` (SFNNv10 / PlentyChess TI Class) Pilot (`N5`)

**Goal:** Prototype **`HalfKAv2_hm` (32 buckets) + `FullThreats` (~79,856 `i8` attacker→target pairs) → `L1 = 1024` → Pairwise → `L2(32) → L3(32) → 1` + PSQT** (~`100–125 MB`, still **5× smaller** than compact Direct16B!).
- Stockfish SF18 (`SFNNv10`) and PlentyChess TI proved threat inputs are dense enough to shrink `L1` (`3072 → 1024`) while adding **`+35 to +70 Elo`** in tactical/king-safety accuracy.
- Running a 1B-unique pilot tonight lets us verify validation loss, `i8` quantization headroom, and tactical sensitivity on the Velvet 8.1.1 turning-point positions (`20.Rxe6!`, `30.Rd8!`, `17.Qxf5`) **before** investing engineering time in Mach's incremental bitboard attack-diff kernels.

### Hard Guardrails for Tonight's H200 Session
- **Do NOT** burn hours on another 25B-exposure pass over the shallow 256-bank unfactorized `Direct16B` layout with `0%` WDL and `wd=0`.
- **Do NOT** burn H200 time on tiny curated output-head edits (`Mid31`/`Mid31B`/`Focus436`).
- **Do NOT** train an extra runtime 6pc branch like `Clock28` (`−52–76%` NPS penalty).
- **Quarantine all evaluation sets:** Exclude `league.pgn`, `book.json`, UHO test books, and `Mid31`'s 18,514 blocked keys from every training shard.
- **Checkpoint discipline:** Save intermediate checkpoints (e.g., 250M / 500M / 1B / 2B unique) + optimizer/RNG manifests + unique-position counts + score spread (`std cp`) + dead/saturated activation %. **Never select purely by Q MSE or baseline-nominated move agreement.**

---

## 2. Parallel CPU / Non-H200 Track (What to Run Alongside Tonight's GPU Work)

A stronger network alone will not break into the top-5 CCC / 2900+ Lichess tier if measurement, search, time management, and SMP remain bottlenecked. Six source-verified companion priorities require **zero GPU**:

### A. Answer `MACHETE.md`'s Next Question First: Velvet 8.1.1 Forensics & 15-Min Replay
Forensic parsing of all **48 games (24 pairs)** in `league.pgn` and `league/*.json` established:
- **Exact color-deficit symmetry (NOT a Black NNUE bug):** Machete scored `17.0/24` White vs Velvet `19.0/24` (**`−2.0 pts`**) and `5.0/24` Black vs Velvet `7.0/24` (**`−2.0 pts`**). Pair split: `0 WW, 4 WD, 7 WL, 6 DD, 6 DL, 1 LL`. Half of the 14 Black losses (`7/14`) were `WL` sweeps on Entry League openings where White scored **75.0% globally**.
- **Real measured TM anomaly in `league/*.json`:** Even on strictly **equal-material (`md==0`)** positions, Machete spends **`+12–13%` more clock** from move 1 past book (`−0.60s` by ply 24 → `−1.28s` by ply 60; `−2.34s` behind at first `−1p` deficit across losses) and hits a **hard `~1.0–1.5s` safety floor** (across `1,337` moves `<2.0s`, never spent below `1,018.5 ms`, while Velvet spent down to `28.5 ms`). Four critical swings happened at `1.63–3.31s` left, including blowing a **+4 winning position** in Pair 24 White (`024-0.json`, `47.Qf1` at `1.81s`) and Machete's sole White loss in Pair 22 (`022-0.json`, `92.Nf4` at `1.63s`).
- **Five ample-clock middlegame (`18–29pc`) losses (`9.4–20.2s` left):** `005-0` (`17...g6/18...Bf6 → 20.Rxe6!`), `013-0` (`16...Qa5 → 17.Qxf5`), `015-0` (`29...Rb2 → 30.Rd8!`), `016-1` (`21...Rxd6`), `024-1` (`24...Qc7`).
- **Immediate ~15-min CPU test:** Replay those 8 net-loss legs + 4 opposite-color control twins (`50k → 200k → 1M → 4M` nodes, unrestricted AND forced equal-budget on Velvet-nominated alternatives — zero baseline selection bias) to classify into **(A) early search rejection**, **(B) persistent eval blindness**, **(C) clock/NPS deficit**, or **(D) TB transition**. Confirm any recurring mechanism (`≥3` distinct openings) on unseen `book.json` indices `52–226`.

### B. Fix Measurement Power & Run Two-Wave SPSA (`+20 to +55 Elo` + `3–6×` Faster Iteration)
- **Why 64-pair screens miss real progress:** At Machete's observed `σ_pair ≈ 0.211` (`SE ≈ 18.3 Elo`), 64 pairs have **8.5% power for `+10 Elo`** (`91.5%` false negatives!) and `MDE ≈ +51 Elo`. Meanwhile, `arena.mach:750–782` uses **trinomial SPRT**, inflating variance by **`1.84×`** on Velvet (`46%` games wasted) and **`1.63×`** on RC2 (`39%` wasted), ignores `--seed`, and aborts on a single crash.
- **Upgrade immediately:** Run **`fastchess`** with **Pentanomial `nElo` SPRT** + **UHO opening book** (45–60% draw rate vs Titan II's 85–89% draw trap) across **`mac` (5 AVX2 workers) + `laptop` (6 AVX-512 workers, `steam_guard`)** → **`~38,000 games/day` at `8+0.08`** without touching RabbitPC's live bot (keep pairs single-host to avoid SIMD confounds). Use `pi-01`/`pi-02` for fixed-node audits and self-play generation.
- **External anchor gauntlet (150–200 pairs, `30+0.30`):** Pin RC3's real CCRL band to `±15 Elo` against Velvet 8.1.1, Caissa 2.0, Berserk, Viridithas/PlentyChess/Obsidian, and Stockfish-scaled (first full external anchor since 0.5.1).
- **Two-wave SPSA re-tune:** Last SPSA (`0.4.1`, `+31 ± 18` at `10+0.1`) is stale. Tune **Wave 1** (25–50 search/pruning/history/corrhist params) at `10+0.1 → 20+0.2` (avoiding bullet `HIST-01/02` sign flips), and **Wave 2** (TM params separately!) at `30+0.3 / 60+0.6`.

### C. Source-Verified RC3 Bugs & Zero-GPU Search/Systems Wins (`+80 to +160 Elo` + 64–192T Readiness)

| Priority | RC3 File & Lines | Verified Defect / Gap | Expected Impact |
|---|---|---|---|
| **P0** | `uci.mach:42–43, 78, 214` | Silent truncation at `ply 958` and `MAX_TOKENS=1024` | CCC/Lichess reliability blocker (prevents wrong-board forfeits) |
| **P0** | `uci.mach:282–301, 524`, `nnue.mach:1570–1622`, `eval.mach:233` | Missing/corrupt net silently falls back to classical eval; zero checksum; hardcoded `scale != 150` | CCC/Lichess reliability blocker (add CRC32/SHA-256 + fail-fast mode + unlock `scale` for N3!) |
| **P0** | `smp.mach:33, 59, 115, 126–137`, `search.mach:592, 713, 1039` | Hard **32T cap**; spawns/joins OS threads every move; `reset_as()` wipes all helper histories/CONT/corrhist every move; **no root thread voting**; no 64 B alignment (`Helper`, `GLOBAL_STOP`, `Frame`) | **`+15–35 Elo` @ 8–128T**, removes 10–50 ms/move spawn jitter, unlocks 64–192T CCC |
| **P1** | `search.mach:452, 563–567, 1153, 1745–1748` | `next_search()` **wipes `s.correction` every move**; `quiesce()` skips `corrected()`; `correction_update` uses TT-overwritten `static_eval` | **`+8–15 Elo`** for fixes alone; **`+20–45 Elo`** with full persistent stack (pawn + minor + major + non-pawn W/B + cont[1/2]) |
| **P1** | `eval.mach:226–238`, `search.mach:828–837` | Zero `rule50` dampening (hard cliff `hmc=99 → 100`), zero material/OCB scaling | **`+10–25 Elo`** (CPU-only, post-cache) |
| **P1** | `search.mach:1882–2125` | No `nodesEffort` (Node-TM), discrete 0..4 `stable`, fixed `mtg=25`, ignores opponent clock, hard `~1.0–1.5s` floor | **`+15–35 Elo`** on real clocks (directly fixes Velvet TM findings) |
| **P1** | `tt.mach:71–74, 99, 173, 206, 257–285`, `eval.mach:254` | Mutable `kept: u64` inside 64 B TT bucket (multi-socket cache-line bounce @ 64–192T!); `store()` clobbers `tt_move` on `mv.NONE`; no `ttPv` bit (1 free bit in 6-bit gen); Po2 wastes up to 49.9% RAM; single-thread `tt.clear()` touches socket 0 | **`+10–25 Elo`** + **1.6× Hash density** (10 B/slot + `eval16`) + `+5–15%` NPS @ 64–192T |
| **P1** | `search.mach:1539–1704`, `see.mach`, `movegen.mach` | Full `fetch_rows` (24 prefetches) + `generate()` + `see.evaluate()` on every capture *before* trying `tt_move`; missing killer dedup (`1703–1704`); ProbCut unsorted / `see>=0` / missing `s.cut[ply+1]` (`1483–1508`); integer-truncated LMR (`hist` clamped `[-2,+2]`); single `+1` SE only | **`+5–12%` NPS** (exact-parity TT-move fast path + `see_ge()`, avoiding `b91a29b`'s slow multi-pass loop); **`+25–50 Elo`** from 1024-LMR + `ttPv` + SE v2 (double/negative) + ContHist 4/6 + threat history + Capture History v2 (capture-cutoff-only + `see_ge(-caphist/K)`) |
| **P2** | `nnue.mach:106, 217–232`, `fused.mach:38, 1025–2303`, `uci.mach:339`, `position.mach:368, 533–549` | `forget()` faults all 33 threads' Finny tables (`136.12 MiB`) at 1T; `uci.loop()` faults `128 MiB` TT before `Hash`; `step_score_pair` writes 8 KiB even on stand-pat fail-high; AVX-512 Port-5 clamp imbalance; Finny `CACHE` phase layout; `make()` wastes work on quiet moves | **`−132 MiB` @ 1T**, **`+8–18%` NPS** (exact parity via `step_score_pair_nostore`, Port-5 balance, `(id,phase,orient,side)` Finny layout, 2 MiB hugepages, NUMA weight replication) |
| **P2** | `syzygy.mach:43–44, 284, 357, 660, 707, 1404` | Hard 5pc limit, eager `read_all()` into RAM, `MAX_TABLES=256`, `parse` leak, `root_moves` cap 64 | `mmap`/`CreateFileMapping` + dynamic tables for 6–7pc CCC TBs |

### D. Clean-Room Multi-Generation Self-Play (`datagen2`) — Next Wave After Tonight's H200
Once **N3** is wired into Mach (with `nnue.mach:1596` unlocked for `eval_scale=360–400` and `label.mach`'s castling/EP stripping fixed), launch **Track M (100% clean-room Machete self-play)** so future H200 nights never re-read stale BT4 shards:
- **32 B packed game format** (`viriformat`-style), **50% 8-ply random** (`|eval| ≤ 400 cp`) + **30% DFRC** + **20% disjoint book**, **10k–25k softnodes**, filtering `in_check` + **capture/promotion bestmoves** + `|score| > 3200` + cross-game deduplication.
- Mix **~25% deduplicated interior qsearch stand-pat leaves** (targeting the 59.7% runtime gap) and **10–15% depth-handicap (`10k vs 40k`) / MultiPV-softmax horizon-breaker games** while keeping `≥85%` ordinary distribution.
- Scale **300M → 2B → 10B UNIQUE positions** across 2–3 fresh-init vs. warm-start ablated generations.

---

## 3. Competitive Elo Bridge Summary

- **Lichess 2900+ Blitz:** RC3 (`~3450–3570` CCRL plausible based on Velvet `−29 ± 54`, to be pinned in Phase 0) is likely **already near raw strength parity for 2900+ Lichess Blitz** once operational leaks are sealed (ply-958 & strict NNUE checks, local 3–5pc Syzygy controller patch, Lichess RTT `MoveOverhead`, Node-TM + clock-floor fix, persistent SMP pool + voting).
- **CCC 2027 Finals (`~3635–3650+` CCRL 1T + 128T+ HW scaling):** Bridging the remaining `~+150 to +280 Elo` sub-additively comes from **Phase 1 Search + TM + SMP + SPSA (`+60–120 Elo`)** + **Phase 2 Compact Deep + Small/Big + `FullThreats` NNUE on clean-room self-play (`+80–160 Elo`)** + **Phase 3 64–192T NUMA/Hugepages/TT/6–7pc `mmap` TB (`+30–80 Elo` on CCC hardware)**.
