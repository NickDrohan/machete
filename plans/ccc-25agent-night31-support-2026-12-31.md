# Machete · 25-Agent Gemini Helium CCC Competitive Intelligence & Night31 H200 Support Brief

**Prepared by:** AGY (25 parallel read-only `Gemini Helium (High)` agents: `H01`–`H25`)  
**Context revision:** `NickDrohan/machete dev` at `ef125b4723b174b1db60e1566db2053ca1199080` (31 December 2026)  
**Baseline audited:** **0.7.4 RC3** (`release/0.7.4-rc.3` `33c6991d`; published `v0.7.3`) + Astra's live `night31-20261231` H200 pipeline (`diagnose.py`, `witnesses.tgz`, `project.py` → `A.nnue`, `qat.py` → Arm B, `arena.py`, `inventory.py`) + Muse Issue #74 + Grok PR #75 (`d35c404f`).  
**Sanitization:** Public-safe technical analysis only (zero credentials, pod IDs, balances, or private host paths).

---

## 1. URGENT REAL-TIME FINDINGS FOR ASTRA'S LIVE `night31` H200 SESSION

### A. Empirical Answer to `MACHETE.md`'s Next Question (`H02` Audit of `witnesses.tgz`: 213 Roots, 81 Velvet Disagreements)
Astra's completed `diagnose.py` replay across all 48 Velvet 8.1.1 games (`213` roots, `132` agree, `81` independent Velvet disagreements at 350k vs RC3 `50k/200k/1M/4M`) decisively answers the brief's central question:

| Classification (`N = 81` Velvet Disagreements; `diff = forced(Velvet_m) - forced(played)`) | Count | Share | Notes |
|---|---:|---:|---|
| **Persistent NNUE eval blindness (`diff < 0` at 4M / depth 18)** | **55 / 81** | **67.9%** | **43 / 81 (53.1%)** at *both* 1M & 4M; median RC3−Velvet bias on `played` is **`+19 cp`** (systematic optimism!). Worst: `011-1:68` (`−138 cp`), `017-0:29` (`−97 cp`), `024-1:47` (`−78 cp`) |
| **Other `diff > 0` at 4M (non-monotonic / weak)** | 13 / 81 | 16.0% | Free RC3 picks Velvet at 50k/200k in 24/81, but only 8/24 stay Velvet at 4M |
| **Exact tie at 4M (`diff == 0`)** | 6 / 81 | 7.4% | Equal continuations |
| **Horizon flips (`diff ≤ 0` at 50k/200k → `> 0` at 1M/4M)** | 5 / 81 | 6.2% | Notable: `015-0:63` (`[−26,−16,+63,+95]`), `016-1:55` (`[−27,−20,+54,+58]`) |
| **Early search rejection (`≥ +30 cp` at 50k/200k, missed free, stays `> 0` at 1M/4M)** | **2 / 81** | **2.5%** | **`0 / 81`** sustain `≥ +30 cp` at both 1M & 4M! Both (`007-1:40`, `026-0:62`) were already won games |

- **6 Targeted Black Loss Roots:** `4/6` actually *agreed* with Velvet (`005-0:33`, `005-0:35`, `013-0:31`, `016-1:41`); **both** disagreements (`015-0:57` `Rb2` vs `f6c3` `[-58,-124,-115,-34]`; `024-1:47` `Qc7` vs `d4e3` `[-30,-17,-26,-78]`) are **persistent NNUE eval blindness** even at 4M nodes.
- **Strategic takeaway for tonight:** Spending H200 hours on NNUE evaluation is empirically validated (**27.5-to-1** eval blindness vs. early search rejection on Velvet!).

### B. Six Live Bugs & Throughput Leaks Found in `night31` Scripts (`H01`, `H04`, `H05`, `H25`)

| Severity | Script & Line | Exact Issue | Minimal Fix for Arm C / Tonight |
|---|---|---|---|
| **P0 Crash** | `qat.py:33` vs `prepare.py:13` | `assert w.abs().max()<=600` while `prepare.py:13` states weights reach **`627`** (and `wd=0`, no clamp). Crashes `export()` *after* `save()` writes `resume.pt`, causing resume to re-crash! | Raise assert/clamp to `<= 1024` (exact in int16 & FP16 up to 2048); remove/guard `assert not path.exists()` on re-export (`:35`). |
| **P0 Cutoff** | `arena.py:8` | Hardcodes `END = 13:37 UTC`, **12 min past** `HANDOFF.md`'s `13:25 UTC` recovery deadline (`match.py:42` drops interrupted pairs as `.partial`). | Lower `END` to `13:20 UTC`. Also pass `MoveOverhead=20`/`Ponder=false` explicitly to Velvet (`:31–32`) and un-hardcode `net=NET` for `.exe31` (`:34`). |
| **P1 LR Bug** | `qat.py:107` | `cos(min(total/6.5e9,1)*pi/2)**2` over default `parts=8` (`1.074B` rows) ends at **`fac = 0.950` (95% of peak LR!)** with `weight_decay=0` and no EMA/SWA → noisy integer freeze. | Set `horizon = args.parts * args.window`; decay floor `0.23 → 0.005–0.05×` (`bullet` uses `0.0024×`); add `wd=1e-4` on `w,c`; export FP32 **EMA/SWA** (`τ=0.999`); use fresh `--seed 563211` (current `463211` reuses Arm A's exact 268M rows!). |
| **P1 Target / Echo** | `qat.py:17`, `inventory.py` | `tgt = .53*qb + .40*t.sigmoid() + .07*result` underweights real game result **~4×** vs SOTA (`25–30%`), caps Arm B to `teacher`, and reuses `t91` (both `dense` & `teacher` already trained on T91; HLL unique starts `89.9%` on pilot 1 and decays toward `70–80%`). | Interleave **T80 (`17.6B`) + T91**, rebalance toward `0.45*qb + 0.30*t + 0.25*result` (or `0.80` eval / `0.20` result with smaller teacher weight), test `pow=2.5` or BCE, and guard `full.sd` within `±8%` of `dense`. |
| **P1 Gram Noise** | `project.py:42, 68` | `allow_tf32=True` runs FP32 `x.T@x` in TF32 (`~1e-3` matmul noise) before summing into `float64` `g[k]`, degrading Schur conditioning at `lam=0.015625` (hardcoded in `qat.py:58`). | Set `allow_tf32=False` in `project.py`; verify `A.json` `head_counts[0]` (`if k<1: continue`). |
| **P1 GPU Stalls** | `qat.py:100–120`, `fp16.py` | Two **per-step CPU–GPU syncs** (`float(loss.detach())`, `assert torch.isfinite(loss)`), blocking unpinned CPU→GPU copies, `201 MB` dense `hot` tensor on 95.8%-zero inputs, `44,816` dead rows updated every AdamW step (22.8% waste), and live 4096-wide `teacher` recompute every batch instead of caching scalar `t` (`268 MB`/window). | Sync only every 256 steps, pin host chunks, cache scalar `t` per window (fp16), parallelize `screen.cpp` dedup (`workers=12+`), and adopt sparse CUDA / **`bullet`** (`8–20×` faster on H200: `~$0.08–$0.19/B` unique vs `qat.py`'s `~$1.05–$2.30/B`). |

### C. Recommended Night31 Arm C, Arm D & Parallel `.exe31` Schedule (`H03`, `H04`, `H25`)
1. **Arm C (`qat_c.py`, ~1–2 h, drop-in `MCHPRN01`):** Apply all 4 P0/P1 fixes above (`w<=1024`, full cosine decay to `0.01×` over `parts*window`, `wd=1e-4` on `w,c`, EMA/SWA shadow export, T80+T91 interleaved, `20–25%` WDL result, fresh seed, `full.sd` ±8% guard, remove per-step syncs + cache scalar `t`).
2. **Arm D (`Shared-FT Deep` + `SmallNet` Scout, ~2–4 h + 30 min, zero Mach hot-path edits yet):**
   - **MainNet (`~34.6–69.2 MB` int16 FT):** `HalfKAv2_hm` (`16` or `32` king buckets × `704`) + zero-init folded factorizer → **`L1 = 1536`** (3,072 B anti-4K-alias) → **Pairwise SCReLU** → 8 phase heads `L2(16/32) → L3(32) → 1` + 8-bucket PSQT.
   - **SmallNet companion (`~2.9–5.8 MB`, 30 min):** Same `HalfKAv2_hm` → `L1 = 128` or `256` → `L2(16) → 1` + PSQT (targeting RC3's verified **59.7%** qsearch stand-pat share).
   - **Gate before Mach loader:** Must beat Arm B/C on held-out `t80`/`t91` `full.wd` + `mid.q` AND improve on the 81 Velvet disagreements in `witnesses.tgz` at ≤11% of RC3's size!
3. **Disjoint-block `arena.py` CPU gating (471 fresh CCC-valid openings, hard stop `13:20 UTC`, satisfies Muse Issue #74):**
   - Screen `[0..159]` (`160p`, `10+0.1`, ~20 min/arm at `K=10` lanes): `A`, `B01/B04/B08`, `C`, plus 3 surgical `.exe31` builds: **(1)** `s.correction` persistence (`search.mach:562–567`) + `quiesce` `corrected()` (`1152`), **(2)** post-cache `rule50` + material scaling (`eval.mach:250–258`), **(3)** `tt_move` preserve (`tt.mach:263–284`) + TM `EarlyAim`/clock-floor fix (`search.mach:1886–1896, 2121`).
   - Semi `[160..299]` (`140p`, `20+0.2`): top 2–3 survivors vs RC3.
   - Replication `[300..470]` (`171p` held-out, **`30+0.3`**): winner vs RC3 + winner vs Velvet (**mandatory** per Muse Issue #74 / `DECISIONS.md`; never promote on `15+0.15` or 96 pairs alone!).

---

## 2. Full 2026 CCC Competitor Census & The `3450 → 3650+` Separation Frontier (`H06`–`H20`)

### A. Verified 2026 CCC Standings & Breakthrough Stories
- **Torch `v4`/`v4d` (`H08`, Closed-Source C++):** **Won CCC 26 Rapid Final (Dec 29, 2026) `257.5–242.5`** (+119/−104/=277, 10+3, 500 games), snapping Stockfish's 6-year CCC streak. Averaged **~201M NPS vs Stockfish 18's ~222M (~10% LOWER NPS)** while spotting forced mates ~5 moves sooner—proving search selectivity, calibrated imbalance eval, and 128–256T SMP scaling beat raw NPS. Stockfish retained shorter Bullet/Blitz CCC titles and Chess960 (FRD 5).
- **Stockfish `18` (`SFNNv10`, Jan 31, 2026; `H06`, `H07`, `H09`):** Up to **`+46 Elo`** over SF17 (`~3650` CCRL). Replaced `L1=3072` (`SFNNv9`, 133 MB) with **`HalfKAv2_hm` (`22,528` `i16`, 44 MiB) + `FullThreats` (`79,856` `i8`, 78 MiB) → `L1 = 1024`** (`122 MiB` raw FT—**5× smaller than RC3 Direct16B!**) + Pairwise + `L2(16/32)→L3(32)→1` + PSQT + `SmallNet` (`L1=128`, 6 MB, gated at `|simple_eval| > ~962–1150 cp`). Search added multi-table `corrhist` + **"corrplexity"** (`abs(corr)` modulating RFP/LMR), 1024-fractional LMR + `doDeeper/doShallower` + hindsight ext/red, double/triple/negative SE, threat-indexed butterfly history, `nodesEffort` TM, and NUMA shared weight replication.
- **Reckless `0.9.0` (Rust; `H15`):** **#2 globally (`~3644` CCRL 40/15, TCEC S29 Superfinal `41–59` vs Stockfish, CCC S25 #3 Rapid).** Jumped +100–200 Elo in one year via **threat inputs (`bullet`), multi-key `corrhist` (pawn/non-pawn/STM/clock), threat-indexed history, OpenBench, PGO + AVX-512**—proving a non-C/C++ systems language (like **Mach**) reaches Superfinal parity!
- **PlentyChess `7.0 TI / 8.0.0` (`H11`):** **#4 CCC S25 Rapid (`~3642–3645` CCRL)** on **100% original self-generated data (`15B+` std + FRC, partial self-distillation, `bullet`)**. Pioneered **Threat Inputs (`src/threat-inputs.cpp`, ~60k `i8`)** + **pawn-pair inputs** (v8.0), fractional depth, **shared SMP `corrhist`**, Linux NUMA, and built-in `spsa.cpp`.
- **Integral `v8.0` (`H15`):** Jumped **+315 Elo (`v5`) + +105 Elo (`v8`)** to **`~3638` CCRL** with `[768×16hm + 1×11 HMC + 59808hm threats + 4560hm pawn-pairs → 768]×2 → (16→32→1)×8` trained via `bullet` on **16.7B self-play positions** (5-man Syzygy + UHO) + **SMP-specific SPSA**.
- **Obsidian `16.0 / dev-16.15` (`H12`):** **#3/#4 CCC (`~3636` CCRL)**. Multi-layer `bullet` NNUE (Lc0-distilled data). Critically, **v16.0 gained `+38.72 ± 3.60 Elo` at `60+0.6s` with the EXACT SAME NETWORK** (pure search/perf/bugfixes), and `dev-16.15` shrunk `sizeof(MovePicker)` **−65%** (`5,480 → 1,896 B`).
- **Alexandria `v9.1` & Caissa `v2.0` (`H14`):** **`~3633–3635` CCRL**. Compact `L1=1536` (16–32 king buckets) + deep `L2(16)→L3(32)→1` + dual/paired activation + sparse `find_nnz` + AVX-512 VNNI + **prefetching `corrhist` alongside TT probe (`+2.40 Elo` STC)** + gravity `corrhist` + LTC (`80+0.8`) & SMP retuning.
- **Viridithas `v20.0.0` (`H13`):** **#8 CCC S25 Rapid (`~3632` CCRL)**. Pioneered **32 B `viriformat`**, DFRC (`921,600` starts) + softnode 100% self-play + `bullet`; v20.0 jumped **`+61 Elo`** by adding **threat + pawn-pawn inputs** onto `2048×2→16→32→1` (16 in / 8 out).
- **Berserk `v14` & Clover `v9.1` (`H15`):** **`~3620–3630` CCRL**. Berserk v14: `2×(12288 + 60144 threats → 512) → Pairwise → 512 → 16 → 32 → 32 → 1` (`bullet`). Clover v9.1: factorized 7-king-bucket `bullet` net on mixed `5k+20k` + DFRC self-play + continuous OpenBench SPRT.
- **Lc0 (`BT4` Chessformer + Smolgen) & Ceres (`H17`):** Lc0 fell to #5 Rapid / #9 Blitz/Bullet in CCC25 (`BT5` regressed −12/−50 Elo and 20–50% slower than `BT4`). Transferable clean-room ideas for H200: **training-only auxiliary policy / moves-left / value-error heads** (dropped at CPU inference) and **own-engine MCTS/MultiPV-softmax discovery data**.
- **Velvet `8.1.1 / 9.x` (`H16`, Machete's Immediate Rival):** Rust, `2×1024` (v9: `2×1536`) with **`i8`-quantized input weights** (~2.59M NPS — **3–4× faster** than RC3's 621 MB `i16` net!) + smooth low-clock TM down to `28.5 ms` vs Machete's `search.mach:1886–1896, 2121` **`EarlyAim=200` + `0.125*rem` fixed-point trap** (`1,018.5 ms` floor!).
- **Remainder of CCC Roster (`H18`):** Q3/Main (`Stormphrax` — 100% self-play `bullet` + threats + pawn-pairs; `RubiChess`, `Ethereal`, `Dragon`, `rofChade`, `Halogen`, `Pawnocchio`; CCRL peers `Horsie`, `Motor`, `Quanticade`); Q2 (`Seer` — threat MLP seeded from 6-man Syzygy retrograde learning; `Uralochka`, `Igel`); Q1/Entry (`Akimbo` — author of `bullet`; `Patricia` — aggressive EAS eval; `Weiss`, `Sirius` — pure HCE w/ minor/major `corrhist`, `Carp`).

### B. 12-Pillar Feature Adoption Matrix (`H20`)
Legend: `✓` confirmed · `◐` partial/older · `✗` absent · `?` closed-source/unverified

| # | Elite Pillar | RC3 | SF18 | Torch | Plenty | Obs | Alex | Viri | Bers | Caissa | Velvet 8.1.1 |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 1 | **Threat Inputs** (`60k–80k` `i8`) | **✗** | ✓ | ? | ✓ | ◐ | ◐ | ✓ | ✓ | ✓ | ◐ |
| 2 | **Deep L2/L3 or Pairwise NNUE** | **✗** | ✓ | ? | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ◐ |
| 3 | **Small+Big Dual-Net** | **✗** | ✓ | ? | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| 4 | **Factorized Virtual Features** | **✗** | ✓ | ? | ✓ | ◐ | ◐ | ◐ | ◐ | ◐ | ✗ |
| 5 | **Clean-Room Multi-Gen Self-Play** | **✗** | ◐ | ? | ✓ | ◐ | ◐ | ✓ | ✓ | ✓ | ✓ |
| 6 | **Multi-Table Persistent `corrhist`** | **◐** | ✓ | ? | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ◐ |
| 7 | **1024-Frac LMR + Hindsight** | **✗** | ✓ | ? | ✓ | ◐ | ◐ | ✓ | ◐ | ◐ | ✗ |
| 8 | **Double / Negative Singular Ext** | **✗** | ✓ | ? | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ◐ |
| 9 | **Threat / Capt / Cont[4+] History** | **◐** | ✓ | ? | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ◐ |
| 10 | **Node-TM + Continuous Instability** | **✗** | ✓ | ? | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ◐ |
| 11 | **>64T SMP Voting + NUMA** | **✗** | ✓ | ? | ✓ | ◐ | ◐ | ◐ | ◐ | ✓ | ✗ |
| 12 | **Pentanomial SPRT + SPSA** | **◐** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ◐ |

---

## 3. Concrete Mach Engineering & Clean-Room Scaling Specs (`H10`, `H19`, `H21`–`H24`)

1. **CCC 2027 Originality & Provenance (`H19`, `H25`):** Dual-socket AMD EPYC (up to 128C/256T), 6-man Syzygy confirmed (7pc unconfirmed), `Ponder false`, UHO paired suites. While Stockfish converts Lc0 T78–T80 self-play, **TCEC requires 100% engine-generated data** and Chess.com publishes no blanket clearance for new entrants trained on BT4 Q-labels (`Direct16B`). **Action:** Request explicit CCC admin sign-off on BT4 lineage AND launch **Track M (`datagen2`)** for 100% original self-play.
2. **Clean-Room `datagen2` (`H21`):** In-process Mach multithreaded generator emitting **32 B `viriformat` `PackedBoard` + 4 B `(u16 move, i16 score)`** (king-takes-rook castling, fixing `label.mach`'s `"- - 0 1"` bug!). Opening mix: `50%` 8-ply random (`|eval|≤400cp`) + `30%` DFRC + `20%` quarantined book; **15k softnodes**; skip `in_check`, capture/promo bestmoves, `|score|>3200`, and contradictions; **25% qsearch stand-pat leaf sampling**; `10–15%` MultiPV/handicap horizon-breakers; 512 MiB Bloom dedup + HLL. **Cost/rate:** Home farm (`mac`+`laptop`+`pi-01/02`) ≈ `2.0–2.5M` unique/hr (`50–60M/day`); 128-vCPU pod ≈ `26–30M` unique/hr (`~$115–$135/B` unique at 15k softnodes). Cadence: Gen 1 (`300M`, ~$40) → Gen 2 (`2B`, ~$260) → Gen 3 (`10B`, ~$1,300) into `bullet` on H200 (`10–25M+ pos/s`, `~$0.08–$0.19/B`!).
3. **Mach 8.24 Next-Gen SIMD Kernels (`H22`):**
   - **`N3` (`L1=1536` Pairwise SCReLU → `L2(16/32)→L3(32)→1` + PSQT):** `a = (clamp(v0,0,255)*clamp(v1,0,255))>>9` (`[0,127]`, zero `vpmaddubsw` saturation → bit-exact AVX2 == AVX-512 `vpdpbusd`!), `192` `u32` chunks `find_nnz` into thread-local `nnz: [192]u16` (no stack arrays `>128 B`!), `3,072 B` anti-4K-alias stride, `3,264 B` 64B-aligned Finny entries (`408 KiB`/thread = `13.15 MiB` @ 33T).
   - **`SmallNet` (`L1=128/256`):** Zero-asm portable Mach `#[extension("avx2")]` + `#[vectorize("require")]` + `#[param(..., "apart")]` (`MUL_SUM_S` → `vpmaddwd`); plus immediate `step_score_pair_nostore` for RC3 stand-pat cutoffs.
   - **`FullThreats` (`L1=1024`, `i8`):** Occupied-XOR magic ray attack-diff in `position.mach` + `vpmovsxbw`/`vpaddw` (`0.65–0.85×` AVX2, `0.80–1.05×` AVX-512 VNNI vs RC3).
4. **64–256T CCC SMP, NUMA, TT & `mmap` Syzygy (`H23`):**
   - **`smp.mach`:** Dynamic `1..256` persistent `futex` worker pool (0 spawn/join cost), `#[align(64)]` on `WorkerSlot`/`GLOBAL_STOP`/`Frame`, warm decayed helper histories (`next_search()` instead of `reset_as()`), odd/even depth stagger, and Stockfish-style weighted root voting `vote[m] += (score - min_score + 14) * depth`.
   - **NUMA + Hugepages:** Per-socket read-only weight replication via `mmap` + `mbind(MPOL_BIND)` + `MADV_HUGEPAGE` (shrinks `196,608` 4 KiB TLB entries → **`384`** 2 MiB entries), NUMA-local worker `Acc`/`Cached`/`CONT`, O(1) epoch-bumped `forget()`.
   - **`tt.mach`:** Decouple mutable `kept` from 64 B TT buckets; pack **6×10 B + 4 B = 64 B** (`key16, move16, score16, eval16, depth8, gen5_pv1_bound2`: +60% density + `ttPv`), preserve `tt_move` on `mv.NONE`, Lemire `u128` (`mul.words.u`) non-Po2 indexing, parallel NUMA-interleaved `CLEAR_TT`.
   - **`syzygy.mach` & `uci.mach`:** `mmap(PROT_READ, MAP_SHARED)` + dynamic tables for 6–7pc TBs; anchor history compaction on last `halfmove==0` past ply 958; strict CRC32/SHA-256 + fail-fast NNUE load.
5. **TM Clock-Floor Fix, Eval Scaling & Lichess 2900+ (`H24`):**
   - Verified root cause in `search.mach:1808, 1854, 1886–1896, 2121`: `EarlyAim=200` + flat `moves=25` doubles `b.soft` from move 1 (`spare/12.5 + 1.5*inc`), and `b.hard = min(b.soft*5, rem/4)` + `spent*2 >= aim` halts at `0.125*rem` → fixed-point trap at `~2.4s` (`1,018.5 ms` floor!).
   - Replace with move-number-tapered `mtg` (`42→24` Blitz, `50→26` CCC), `nodesEffort` (`0.55–1.45×`), continuous EWMA `bestMoveInstability`, 4-iter `fallingEval`, `timeAdvantage`, `spent >= soft`, and 256-node clock polling `<500 ms`.
   - Add post-cache `scale_eval` (`eval.mach:248–254`): material scaling, OCB endgame dampening, linear `rule50` (`(200-hmc)/200`), and WDL optimism. Pair with `research/agy-syzygy`, `research/claude-titan-hash`, and live RTT-calibrated `MoveOverhead` for 2900+ Lichess Blitz.
6. **Grok PR #75 & Red-Team Kill-Gates (`H10`, `H25`):**
   - **Never repeat unchanged:** `dg200m` Mach-only scaling (`−44 ± 24`, LLR −3.01), ES1–ES3 output-only (`−2 ± 7` to `−14 ± 18`), unanchored `p13` (`−58` to `−446`), distributed farm search, or `400g` screens `< +20 Elo`.
   - **Five mandatory kill-gates:** (1) Patch `qat.py` (`w<=1024`, full LR decay, `wd>0`, EMA) before burning multi-part Arm B/C hours; (2) hard `13:20 UTC` `arena.py` cutoff; (3) never promote on `15+0.15` or 96 pairs — require replicated `30+0.3` pentanomial + Velvet check; (4) land RC3 P0/P1 chassis fixes & `fastchess` pentanomial harness before major `N3`/`FullThreats` spend; (5) ship 100% clean-room self-play for CCC/TCEC release eligibility.
