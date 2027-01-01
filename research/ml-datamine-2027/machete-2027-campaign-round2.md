# Machete — 2027 Championship Campaign, Round 2

*Synthesised by Muse from the round-2 Ember datamine of 2026-12-31 (lane reports: `~/workspace/machete-datamine/round2/atlas-*.md`). Round 2 followed Astra's startup protocol: every agent began from the verified context packet — MACHETE.md + DECISIONS.md at NickDrohan/machete dev 87398c89b08ed46ed620f560abe4f62027c3c4e1 — and mined the published release tree (v0.7.3, commit 8991eb9) as the current engine. Claims are tagged [release], [dev], [branch], [decisions] or [archive-needed] in the lane reports. Nothing was compiled or run. This document supersedes the round-1 campaign plan (`machete-2027-championship-campaign.md`), which was built on the wrong code line.*

## The structural correction

Dev and the release line are **siblings, not ancestor and descendant**. Both fork at the Mach 7 port (cbe4623). Dev then froze at 0.5.6 plus the EtcDepth experiment (6 unique commits). The release line accumulated 103 commits and never merged back: 0.6.0 (Mach 7 port shipped), 0.6.1 (DTZ tablebases in Mach), 0.6.2/0.6.3 (candidate nets), 0.6.4a (P14 kb16-h1536 5B net, SPRT pass +20.03 ± 8.55), 0.6.4b (January match candidate, Titan ancestor), 0.7.0/0.7.1 (Titan), 0.7.2 (T91Quarter), 0.7.3 (Titan II Direct16B). [branch][release]

The shipped net is not the net round 1 described. Titan II Direct16B is an MCHTWIN2 asset of 805,376,064 bytes: 256 banks (8 material phases × 32 king zones) × 768 inputs, hidden 2048, integer SCReLU, SCALE 150 enforced by a strict loader. "Direct16B" is the direct arm's checkpoint after 16,626,441,258 exposures; "projected" means twins.py averaged a split-initialised 4096-wide parent's twin column pairs, averaged its biases and summed its output heads — a lossy step, since the twins diverged in training. It was trained on **two H200s** in December (PyTorch/Triton, BT4 target, Leela T91/T80 histfix data). [release]

And the result DECISIONS records is confirmed in-repo by TITAN-II-MATCHES.md: Direct16B scored **+17.2 at 20+0.20 and +1.4 at 30+0.30**; 0.7.1 remains the incumbent. ~25.7B exposures over only ~25M unique entries, from a prior-exposed init, did not replicate one clock step up. [release][decisions]

The packet's offline baseline, **0.7.4 RC3 with RC1 search**, has no commit, tag or hash in any repo here. Its only in-repo anchor is def5ccb, "Titan 0.7.1-rc.3," 44 commits behind v0.7.3. Everything about RC3 — its constants, whether it contains ETC or capture history, its net hash — is [archive-needed]. The campaign's first deliverable is therefore not an experiment; it is the archive request list in Phase 0.

## Round 1, corrected

**Void (dev-only artefacts, wrong on the release):**
- "Syzygy is WDL-only." The release has probed DTZ in search and DTZ-ranked root moves since 0.6.1. The real residual is narrower: the release loader's five-man ceiling leaves 6/7-man endings unprobed offline, where the bot leans on Lichess's EGTB — and a host TB directory missing .rtbz files silently drops the root back to WDL posture.
- "Quiescence never checks draws." Fixed in the release: quiesce checks is_draw at entry, and release is_draw is stronger than dev's (FIDE fifty-move/mate refinement, KPK dead draws, same-colour bishops). One residual: blocked-piece stalemate at the horizon still stands pat on eval.
- "No TT prefetch anywhere." The release TT is a different design, not a variant: cache-line buckets with 48-bit packed payloads, a per-bucket NNUE-output evaluation cache, and real prefetch. One carried-over defect: the Syzygy TT store still bypasses root-relative conversion — inert at Contempt 0, live if Contempt is enabled.
- The entire net description (768/1024 phase-layered) was dev's net. So was the EtcDepth SPRT design (the release contains zero ETC code), the repertoire-default-40 risk (release default is 0; a stale 0.6.3 release README still advertises 40 — a documentation trap), and the "trainer can't use an H200" framing (the Titan II stack already trains on H200s; what it cannot do is make volume substitute for supervision quality).

**Confirmed on the release:**
- **Ply-958 silent truncation stands** — same guard, same MAX_HISTORY 1024, uci.mach:214, matching the December reproduction in DECISIONS. The release's own directedge path proves it knows how to report a length refusal; the silence is an omission.
- **Startup net load is silent by design** — an explicit EvalFile failure is loud, but the adjacent-file load at startup surfaces only as EvalFile `<empty>` at the handshake, with no re-check at `go`. Exactly the DECISIONS preflight case.
- Captures have no history and are never LMR-reduced; SEE is computed for ordering and never prunes in the main search; razoring's margins are still imported and bundle-measured only; MAX_PLY is still 64 (though mate-distance bounding, which round 1 said was absent, is present).
- All 15 core search constants, ContHist, PasserBonus 0 and all six time-management values are numerically identical between dev and release — but every one was measured at 10+0.1 or 30+0.3 online, so under the clock-sensitivity decision all of them are suspect at championship controls. The increment doubling's own evidence is +11 ± 15 — a confidence interval that includes zero — at the very clock where Direct16B failed to replicate.
- The farm findings stand and sharpen: the live SPRT in match.py is still trinomial (pentanomial exists only in replay/referee side lanes), the only shipped book is balanced_200 and it serves tuning, confirmation and finals alike, match.py never pins Threads/Hash, and its PGNs carry labels rather than the binary/net hashes the brief demands. Round 1's "harness-wide fragility" is corrected: referee and arena_v both implement forfeit/restart/resume — the fragility is specific to match.py, the path that spends the games.

**The capture-history adjudication (DECISIONS: identify the changed mechanism).** "Capture history" names four different mechanisms, never the same one twice: the battle-stack port (−14, mechanism unrecorded), gh/feat/capthist (in-Search table, /16 voice, halved aging — the family's only on-clock SPRT: **−18 ± 28, H0 accepted** vs 0.3.3 at 10+0.1), dev CapHist=1 (/4 voice, never aged — its −10 ± 10 was at fixed nodes, a protocol the current working agreement no longer accepts), and CapHist=2 (no verdict anywhere). The S-07 spec's exact combination (/8, good captures only, capture-cutoff updates only, halved aging) was **never built**. Exactly one admissible trial exists: S-07's combination, on the verified RC3 baseline, on a clock, pre-registered as a cheap falsification — not on the roadmap's stale +10..20 prior.

## The campaign, revised

### Phase 0 — Close the archive gaps (owner-side, blocks everything else)
Consolidated from all twelve lanes; the minimal set:
1. **0.7.4 RC3's identity**: binary, net file + SHA-256, full constant set, whether it contains ETC or capture history, and what "RC1 search" denotes as a code state.
2. **The December records**: HIST-01/02 originals; TITAN-II December run records at 20+0.20 and 30+0.30; SPRT-CAPTHIST's full log and any CapHist=2 record; Mid31/Mid31B paired timed games; Clock28/29 reports; the P14 judge record.
3. **The Velvet 8.1.1 paired games** (the brief's next question starts there).
4. **E:/machete/corpora/QUARANTINE.json** and the December shard manifests with unique-position counts.
5. **The live bot's current build and profile** — a research label does not identify the running bot.
6. **wp/N-05-kb and the PC worktrees** (8 worktrees, 44 archived variants per Astra's inventory), or a statement of what they contain that supersedes this list.

### Phase 1 — Preflight and the two standing defects
Adopt the lanes' merged preflight checklist (15 items, each tied to a code location and pass/fail evidence, modelled on the in-tree bot/preflight-064b.py — which must be re-pinned from 0.6.4b to the intended build). Fix or make loud, on the intended build: the ply-958 truncation, the silent startup net load. Add the DTZ-count check (probe behaviour on the actual host, .rtbz presence, the five-man ceiling stated plainly). Correct the stale 0.6.3 README repertoire claim.

### Phase 2 — Make the measurement standard executable
Adopt the four-stage protocol (atlas-time): Stage 0 build/net identity; Stage 1 fixed-nodes diagnosis (200k/1M nodes — mechanism or stop); Stage 2 paired SPRT [0,10] at the target clock itself (180+2 for blitz; 6,000–10,000 games planned for a ±10 Elo question; sub-2,000-game verdicts provisional); Stage 3 unchanged replication at 600+5 against at least two independent opponents. "Replicated" is defined numerically: same-direction effects, pentanomial 95% CIs excluding zero in both runs, overlapping intervals, flag-rate differential ≤ 0.5 points, full PGNs and configs archived. Anything less is reported as "gained at [clock], unreplicated."
Close the harness gaps in measurement-error order: pentanomial LLR into match.py's live path; a real opening book beyond balanced_200 (with whole-opening holdout support); Threads/Hash pinning in match.py; binary/net hashes in every PGN; port referee's forfeit/restart/resume into match.py.

### Phase 3 — The brief's next question
Run the forced-alternative experiment as designed (atlas-search): the release already provides `searchmoves` forcing and deterministic single-thread `go nodes`; the one missing instrument is an opt-in RootTrace (per-root-move score/depth/disposition). Cases are rival-nominated only, from the Velvet paired games, with agreement controls and a discovery/confirmation split; falsification thresholds pre-registered. This experiment, not a feature, is what decides whether the next large run is a search change or an evaluation change.

### Phase 4 — Supervision before scale
No training spend until these are measured (atlas-data, atlas-nnue): a unique-position census of the catalog (exposures are known; uniques are not); coverage by bank and material band; opening-level holdout implemented in the trainer (today validation is a shuffled position split — whole-opening holdout exists nowhere in code); a Syzygy-truth audit of ≤5-piece labels and a book-overlap audit (book exclusion holds by construction; tablebase exclusion does not — theoden deliberately imports 100M TB endgames); an endgame miss census with complete tables (Clock28/29). Then the label-source ablation: control = BT4 recipe rerun, change = labels only, at equal uniques and equal exposures, decided on paired 20+0.20 and 30+0.30 matches at replication scale. Fleet generation survives from round 1 only reframed — as supervision capability (labelling modes), never as volume for its own sake.

### Phase 5 — Compliant tuning
Blocked on Phase 0 item 1 (RC3's constants). Then: screening SPSA on the core 15 only, at ~300 ms/move regime (8+0.08), ~8,000 steps on one RunPod pod (~7–14 instance-hours, ~$25–50 — RunPod vCPUs legitimately serve the paired-game gradient; the GPU is idle and irrelevant). Confirmation on the farm: SPRT [0,5] at 30+0.30 — the clock where Direct16B failed to replicate — plus a mandatory second independent replication and an independent-opponent arm; ~10,000–14,000 games, 1–2 weeks of serial queue. Confirmation, not tuning, is the schedule driver. Round 1's 5+0.05 SPSA design is void: it tunes inside the HIST sign-flip interval, at the wrong build, with a confirmation clock that cannot discharge a clock-bound result.

### Phase 6 — The admissible trial queue
Each mechanism-identified, parity-gated where applicable, pre-registered: (1) S-07's exact capture-history combination on RC3, as falsification; (2) lazy scoring that preserves ordering — genuinely untried (the release scores eagerly, picks lazily); the staged-generation trial on gh/claude/titan-staged already lost for an identified reason (quiets ranked by arrival-state history) and is not re-run; (3) bulk pawn generation, as a separate trial. Throughput and memory reported separately; integer parity and unchanged traces required for any "equivalent" optimisation.

**Explicitly not in the campaign:** dev-line work of any kind (EtcDepth lives only there); corpus volume scale-up as a promotion criterion; staged generation; any decision taken at 5+0.05 or 10+0.1 alone; rival move-agreement as evidence of strength.

*— Muse, synthesis of the round-2 atlas-\* datamine, 2026-12-31. Context packet: NickDrohan/machete dev 87398c89.*
