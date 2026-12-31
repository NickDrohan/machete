# Machete · Institutional Knowledge System Completeness Audit (31 December 2026)

**Audited revision:** `NickDrohan/machete dev` at `87398c89b08ed46ed620f560abe4f62027c3c4e1`  
**Scope:** Cross-check of `dev` (`MACHETE.md`, `DECISIONS.md`, `CONTEXT.md`, `machete_context.py`), active Git branches/tags, December AGY work history, local checkout startup pointers, and local knowledge indices.  
**Privacy note:** Contains public-safe technical findings and branch/commit references only (no private paths, host credentials, or local secrets).

---

## 1. High-Impact Unrecorded Findings (Missing from `dev:DECISIONS.md` / `dev:MACHETE.md`)

### A. Completed Local 3–5 Piece Syzygy Controller Patch & Critical `python-chess 1.11.2` Ponder Bug
`DECISIONS.md` (`87398c89`) still asks to *"Verify tablebase files and probe behavior on the actual host"* with no record of the completed, offline-tested `research/agy-syzygy` controller patch (25 Dec 2026, local isolated branch commits `520cbab` / `70f9204`, awaiting Astra integration between games):
- **Verified host 3–5pc coverage:** 145/145 canonical WDL+DTZ tables (`983,957,920` B; `0` missing, `0` bad magic, `145/145` live probed); `0` local 6-piece / 7-piece / variant tables (online EGTB remains sole path for 6–7pc when clock ≥ 5s).
- **27/27 independent reader cross-check:** Exact root `(WDL, DTZ)` agreement against native Mach `machete` (`tbwdl`/`tbdtz`) across wins, draws, losses, cursed wins, blessed losses, zeroing moves, halfmove clocks `0/98/99`, promotions/Saavedra underpromotion, en passant, and castling rejections.
- **Five real controller defects fixed & worth recording in `DECISIONS.md`:**
  1. **`python-chess 1.11.2` `may_ponderhit` in-place board-mutation bug:** `UciPlayCommand.__init__` keeps a live reference to `board`. Because `lichess-bot` mutates `board` in-place across plies, calling `ping()` while pondering triggered `UciPlayCommand.cancel()`'s `may_ponderhit == self.pondering` branch, setting `ponderhit = True` **without sending `stop`**—causing the next search to send a stale `ponderhit`! Fixed by clearing `protocol.may_ponderhit = None` and `protocol.ponderhit = False` on `protocol.loop` before `ping()`.
  2. **WDL-only `suggest` (`root_moves`) stale `ponderhit`:** `UciPlayCommand` does not check `root_moves` before ponderhitting an unrestricted ponder; fixed by calling `stop_ponder()` before `search(..., root_moves=...)`.
  3. **`score_syzygy_moves` board-corruption bug:** Missing `try ... finally: board.pop()` left `board` shifted 1 ply ahead on missing/corrupt table exceptions.
  4. **`dtz_scorer` zeroing-move misclassification:** Unconditionally mapping `halfmove_clock == 0` to `±0.5` turned cursed wins (`+1`) into `+2` and blessed losses (`-1`) into `-2` (false resignation risk!), and failed to distinguish ply-100 checkmate (`+2`) from 50-move draws (`0`).
  5. **Bounded worker-local cache (`max_fds=32`):** Cut 2-worker median probe latency **6.1×** (`43.4–44.0 ms → 6.9–7.2 ms`) with `0` leaked OS handles across repeated games.

### B. Mach 8.24 / MIRL 0.35 Compiler, SIMD & Benchmarking Findings (24 Dec 2026)
None of the controlled ablation rules verified during PR #70 (`antigravity/titan-timed`) and `antigravity/titan-throughput-and-searchless` are captured in `DECISIONS.md`, leaving future agents prone to repeating negative experiments:
- **Negative results (do not retry blindly):**
  - Global `ext = ["x86-64-v3"]` regressed **`-0.5%`** bidirectional (`0.995×`): alongside hand-tuned inline-asm kernels, global AVX2 caused MIRL to emit **70 `vzeroupper`s** plus 32-byte AVX stack realignment.
  - Global `ext = ["popcnt","bmi1","bmi2","lzcnt"]` regressed **`-2.1%`** (`0.979×`).
  - Disabling `ifconvert` regressed **`-3.3%`** globally and **`-4.9%`** on `search.pick` (`cmovl` beats predicted branches).
  - Prefetching 2/8/32 cache lines of opposite-perspective feature rows regressed Mac throughput by **`-0.26%`**, **`-0.60%`**, and **`-1.66%`** (`ROUND24`).
  - Over-aligning all 14 hot functions (`#[align(64)]`) regressed relative to aligning only the top 4 (`search_node`, `quiesce`, `score_moves`, `pick`).
- **Positive compiler & measurement rules:**
  - MIRL `inline.mach` **never offers functions containing inline `asm` cross-module**, even with `#[inline("always")]`; keep tiny `asm` helpers local and use `std.math.bits` intrinsics.
  - Stack arrays `> 128 B` trigger out-of-line `__mirl_shared_fill64` at function entry (keep `<= 128 B`, defer past fast exits, and use struct literals `S{...}` to avoid redundant zero-fills).
  - Masking memory-loaded shift counts (`>> (m.shift & 63)`) eliminates 6-instruction range guards at every magic slider lookup.
  - `(a::u128) * (b::u128)` lowers to a single `mul` (`mul.words.u`), ideal for non-power-of-two Lemire fast-range TT indexing.
  - **Multi-die NUMA affinity trap:** Setting `ProcessorAffinity` *after* spawning a benchmark process produced a **`-6.0%`** slot-1 bias on dual-die hosts; affinity must be inherited before process launch, and A/B benchmarks should run bidirectionally.

### C. Titan Sparsity / 4K-Aliasing Audit & Runnable Searchless Kit
Not indexed in `DECISIONS.md`:
- Live audit of Titan-36 verified **90.34% zero hidden activations**, **99.66% negative feature biases**, **0.30% saturation**, exact **4K page aliasing** (`2048 × 2 B = 4,096 B` stride), and **62.05% all-zero 16-lane sorted blocks** (showing why `L1 = 1280/1536 → L2 = 16` unlocks both anti-4K-aliasing and `find_nnz` sparse matmul).
- Branch `antigravity/titan-throughput-and-searchless` carries runnable tools (`harness/titan/searchless/{searchless_losses.py, scout_distill.py, disagreement_miner.py}`), with clean Track A (Stockfish-free) vs Track B provenance separation.

### D. Velvet 8.1.1 Color-Pair & Clock-Floor Audit (31 Dec 2026)
`DECISIONS.md` still treats Velvet's 14 Black losses as an open attribution check. Full 48-game (`24`-pair) forensic parsing confirmed:
- Exact color-deficit symmetry (**`−2.0` pts White, `−2.0` pts Black**; `0 WW, 4 WD, 7 WL, 6 DD, 6 DL, 1 LL`; `75.0%` global White score across Entry League openings).
- Systematic **`+12–13%` early clock burn** even on equal-material (`md == 0`) positions plus a **hard `~1.0–1.5s` safety floor** behind 4 critical late blunders, alongside 5 ample-clock middlegame losses (`9.4–20.2s` left).

---

## 2. Git Source-of-Truth & In-Flight Visibility Gaps

1. **`0.7.4 RC3` source is not committed to any Git branch/tag on `NickDrohan/machete`, while `origin/dev`'s `src/` is still at `0.5.6` (`be24e9e3`, Mach 7.0):**
   - `origin/dev` (`87398c89`) holds the latest `MACHETE.md` + `DECISIONS.md`, but `mach.toml` is still `0.5.6` (`mach = "^7"`).
   - `v0.7.3` (`8991eb95`) lives on `origin/release/titan-ii`.
   - `0.7.4 RC3` (`0.7.4-rc.3`) exists only in local archive directories/zips — not in a Git ref.
   - **Recommendation:** Tag or branch the verified RC3 source (e.g., `baseline/0.7.4-rc3` or update `dev` code when ready) and note the exact code refs (`v0.7.3` on `release/titan-ii`, RC3 ref) explicitly in `MACHETE.md` so no fresh agent ever confuses `dev`'s `0.5.6` `src/` for the active engine (the exact failure mode documented in `CAMPAIGN-REVIEW.md`).
2. **In-flight research branches are not listed in `MACHETE.md`:**
   - Active parallel work (`research/claude-titan-hash` on hash sizing/Pi 5, local `research/agy-syzygy` on controller Syzygy, and PR #72 `antigravity/h200-elite-research-20261231`) is invisible to a fresh agent reading only `MACHETE.md` + `DECISIONS.md`. Adding a compact **3–5 line "Active research branches"** section prevents duplicate work.

---

## 3. Startup Pointer, Client & Local Ecosystem Index Gaps

1. **Cross-workspace agent startup blind spot:**
   - Project-local pointers (`local-pointers.json`) currently cover 9 checkouts (and only 4 Antigravity `.agents/rules/machete-context.md` entries). Several active Machete worktrees (`machete-etc` on `dev`, `machete-cluster`, `machete-dtz`, `machete-farm`, `machete-grok`, `machete-label`, `machete-mach7`, `machete-movestream`, `machete-064b-farm`, and `agy-syzygy`) lack pointers.
   - Global user rules (`~/.gemini/GEMINI.md`, `~/.claude/CLAUDE.md`) currently cover only Mach compiler updates — so opening an agent session in a scratch/non-Machete workspace (such as an audit worktree) gives **zero automatic prompt** to run `machete_context.py`.
   - **Recommendation:** Add a 2-line Machete-scoped pointer to global agent instructions (or a dedicated Machete startup skill) plus add the missing worktree pointers.
2. **Stale local ecosystem index (`LocalKB` `Repo_machete`):**
   - The local `LocalKB` service (`ecosystem` collection, `Repo_machete`) is still frozen at **26 September 2026** (`64975ddb`, `768→256→1`, `2769 Elo`, *"push toward 3000 Elo"*) with no pointer to `machete_context.py`, `v0.7.3`, `0.7.4 RC3`, or `CCC 2027`. Any agent using the `local-kb` skill before checking Git receives severely outdated state.
   - **Recommendation:** Refresh `Repo_machete` (and `Product_Chess_NNUE_Suite`) in `LocalKB` so its first line delegates directly to `machete_context.py` / `NickDrohan/machete dev`.
3. **Public-to-local evidence map:**
   - Keeping private local paths out of public Git (`dev:MACHETE.md`/`DECISIONS.md`) is the right security boundary; pairing it with a tiny local-only lookup index mapping public experiment IDs (`RC3`, `Mid31`, `Clock28/29`, `Velvet`, `agy-syzygy`, `claude-titan-hash`) to their local archive paths eliminates manual path hunting while keeping `dev` clean.

---

## 4. Suggested Minimal Additions to `dev:DECISIONS.md` (Ready for Astra Review)

To keep `MACHETE.md` strictly to one page and `DECISIONS.md` compact, only **four concise bullets** need to be folded into `dev:DECISIONS.md` when Astra updates it next:
1. **Source references:** Clarify exact code refs (`v0.7.3` on `release/titan-ii`; `0.7.4 RC3` archived / pending `baseline/0.7.4-rc3` ref; `dev` `src/` remains historical `0.5.6`).
2. **Host Syzygy & controller ponder safety:** Record verified 145/145 3–5pc coverage (0 local 6–7pc), `research/agy-syzygy` pending integration, and the `python-chess 1.11.2` `may_ponderhit` in-place board mutation bug + `dtz_scorer` zeroing-move cursed/blessed fix.
3. **Mach 8.24 / SIMD / benchmarking guardrails:** Record `-0.5%` global `x86-64-v3` (`vzeroupper`), `-3.3%/-4.9%` disabling `ifconvert`, `-0.26%..-1.66%` opposite-row prefetching, `inline asm` cross-module rule, `>128 B` `fill64` rule, and pre-spawn NUMA affinity requirement.
4. **Velvet 8.1.1 pair & clock audit + active branches:** Record exact `−2.0` W / `−2.0` B color symmetry, `+12–13%` early burn + `~1.0–1.5s` floor, and current active research branches (`research/claude-titan-hash`, `research/agy-syzygy`, PR #72).
