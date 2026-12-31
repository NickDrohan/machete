# Machete decisions

Read the [current brief](MACHETE.md) first. Each entry gives the reason for a decision and the evidence that would reopen it. The December experiment names refer to offline research records. Request the original report for precise numbers or replication. [RESULTS.tsv](RESULTS.tsv) covers earlier work through 3 October 2026.

## Strength and release

- **Clock sensitivity.** The same pruning stack changed sign at 40 and 300 ms per move (HIST-01/02). In December the Direct16B advantage at 20+0.20 failed to replicate clearly at 30+0.30. Use fixed nodes to diagnose, then test on fresh openings with swapped colors, equal resources, uncertainty, flags and replayable PGNs. Replicate at a relevant longer clock and include independent opponents.
- **Packaging.** RC3 omits structurally impossible rows while preserving RC1 search. Require integer parity and unchanged traces for equivalent optimizations. Measure sustained throughput and memory separately. Rare legal rows stay live. The older three-phase mask does not describe Direct16B.
- **Preflight.** The December campaign review reproduced silent truncation after ply 958 on a synthetic legal move stream and an unavailable network with no adjacent file. Check history boundaries, explicit load status, direct evaluation and recovery on the intended build before competition. Verify tablebase files and probe behavior on the actual host.

## Search and learning

- **Allocation.** Reserve's early result did not hold across the fresh repeats. Split436 isolated TT and null-move rejections without a clear winner. Retain the reference search until an intervention repeatedly recovers good alternatives at equal total cost.
- **Move ordering.** See SPRT-CAPTHIST and the later capture-history variants. The implementations, clocks and verdicts differ. Identify the changed mechanism before another trial. Staged generation and lazy scoring that preserves ordering need different tests.
- **Labels and scale.** Direct Q error, a P14 judge and greater training volume were insufficient promotion criteria. Distinguish unique positions from repeated exposures. Preserve ordinary game and search distributions, hold out whole openings and exclude decisions guaranteed by book or tablebase. Clock28/29 showed why access to complete tables matters. Reopen endgame training for measured misses, transitions or uncovered positions.
- **Matching rivals.** Sweep1, Focus436 and Mid31 showed that targeted edits can change moves without establishing stronger play. Mid31B agreed more often with Torch on the rapid sample. The loss replay favored the baseline by testing many moves it had itself proposed at that budget. Use independent case discovery and confirmation. Reopen weight fitting for recurring evaluation errors that persist after deeper search.

## Earlier December results (Grok Bot record, added 31 December 2026)

Evidence for this section is in the local archive `archives/grok-history-2026-12-31.md` on the shared evidence drive, which links the logs.

- **Mach-only volume scaling, 9–18 Dec.** Candidates trained on the dg200m self-play data lost to champion H at 10,000 nodes: candP-57M −51 ±25 (750 games), candP-100M −42 ±23 (925), candP-200M 852 games, 185W‑374D‑293L, −44 ±24, LLR −3.01. Held-out loss kept falling as data grew. On 22 Dec the dg200m and critical1 generators were stopped because the data would not age well. H itself descended from about 973M raw records (about 257M non-adjacent). Nick questioned rejecting a net by SPRT rather than testing it live, and noted that volume was not disproven for other architectures. Reopen only with a different architecture, label source or distribution, and judge by games.
- **Evolution strategies, 12–14 Dec.** Three pilots (ES1, ES2, ES3; output layer only, arXiv 2509.24372) showed no trend beyond game noise. ES1 ended 9,001 games against H at −2 ±7 (LLR −2.97). ES2 and ES3 ran 40 generations each; their generation tests stayed within about ±23 Elo of H, and generation 40 scored −6.5 ±18.6 and −14.3 ±18.4. Work moved to supervised training, and ES games were saved for the training set. Reopen with a larger search space or a trend that clears the per-generation error.
- **Label replacement, 22 Dec.** In the first Runpod campaign, nets trained without Stockfish 19 anchoring lost 58 to 446 Elo to cand064a-sf19mix. Anchored hybrids stayed near the baseline without beating it. Two 400-game leads of about +8 fell to −21.2 and −8.7 over 1,000 games, so treat 400-game leads under about +20 Elo as noise.
- **0.6.4a search and phase3, 21–23 Dec.** d342e14 (LMP base 7 to 4, IIR depth 5 to 3) passed an 8+0.08 SPRT against eefab1d: 1,757 games, 285W‑1259D‑213L, +14 ±16, LLR +3.03. The same change scored −7 ±48 over 200 games at 15+0.1. The phase3 net (1,024 units, 6.18B positions) passed an 8+0.08 SPRT against the promoted w40 net. The saved log ends at 2,118 games, 424W‑1399D‑295L, +21.19 ±8.56, LLR +2.98. Grok Bot's record says 1,768 games, +24.01 ±9.00; the counts conflict, so cite the log. A later v5_full_gentle net was recorded as flat against phase3 (−1.91 ±4.86 at a 4,000-game cap), but no log was found.
- **Distributed search, 30 Nov.** Sharing one search across farm machines hurt Classical play. The bot returned to one local engine process. Reopen only with a measured latency comparison in Classical.

## Measurement and competition rules

- **Reporting (Nick, 18 Dec).** Give the draw rate and the win/loss split among decisive games in every match report, alongside Elo and uncertainty.
- **Label budgets (Nick, 6 Dec).** Scale labeling node budgets with position complexity, up to 200k nodes on rare sharp positions. A fixed 10k was judged insufficient.
- **Opponents (Nick, 12–14 Dec).** Self-play carries its own bias. Prefer a varied field of different opponents, and include independent opponents in promotion tests.
- **Competition (Nick, 17 Dec).** In the planned January head-to-head, anything legal on Lichess was allowed, including books, Syzygy, pondering and SMP/hash scaling. Confirm the rules for each new event.

## Live bot

- **Configured deployment, checked read-only 31 Dec.** The bot configuration names `TitanReclaim-036.exe` with `EvalFile` `Titan-036.nnue`. A HOLD file from 26 Dec asks to keep the bot offline until Nick requests resumption, and no bot process was running. The last bot log ends 29 Dec. Configuration is not proof of what ran: before attributing live results, check the running process and the engine's reported name and loaded network.
- **Timeline.** 13 Dec: reached 2800. 18 Dec: 0.6.4a eefab1d with sf19mix, after which blitz fell below 2800. 23 Dec: phase3 went live, reached 2900, and moved to blitz. 24 Dec: Titan checkpoint 36, then 0.7.1-rc.2, then TitanReclaim-036.
- **Known gaps.** `move_overhead` is 2000 ms. Log rotation raised `PermissionError` (WinError 32) repeatedly in the phase3 and Titan stderr logs. The bullet+blitz daily cap was 75 from 4 Dec and 125 from 22 Dec. Outgoing challenges were classical only from 4 Dec.

## Open questions

- **January head-to-head.** Nick set a 1 January 2027 match between 0.6.4a and 0.6.4b: 200 Lichess games across all formats. No record shows it scheduled, played or cancelled. Later work moved to 0.6.5 and the 0.7 Titan line. Ask Nick whether it still stands.
- **Unchanged weights (Nick, 23 Dec).** In the weight difference from sf19mix to phase3, are the unchanged weights already right, or did training fail to use them? The midpoint and extrapolated nets were never match-tested.
- **Seven-piece Syzygy (Nick, 23 Dec).** Should the roughly 17–18 TB seven-piece tables tune endgame search? No local 6–7 piece tables were recorded.
- **Passed pawns (Nick, 23 Dec).** In [guitarfish vs Machete](https://lichess.org/game/Bto2xjst1lN8), Machete lost with passed pawns against it. A later probe found the static evaluation undervalued passers in the queenless endgame, while search closed most of the gap by depth 8–12. No fix was tested.

## Reference index (added 31 December 2026)

- **Failed experiments, do not repeat unchanged.** ES1–ES3 (no trend); candP-57M/100M/200M (volume scaling on dg200m); dg200m and critical1 data (stopped 22 Dec); unanchored label replacement (p13); distributed farm search in Classical (30 Nov); 0.6.4a from-scratch and pairwise nets p11b (−196 ±62) and p11c (−138 ±50). Details are in the sections above and the local archive.
- **Net and checkpoint names.** H / candH-tail: 0.6.2 network, 1,024 wide, 3 phase input layers. candP-*: H fine-tuned on dg200m volume milestones. cand064a-sf19mix: H warm start plus 116M Stockfish 19 positions, the 0.6.4a best net. w40: p14 kb16-h1536 net promoted on 0.6.4a at 4f27eb3. phase3: p14-phase3-h1024-6b-s1, released as 0.6.5. Titan-036: Titan checkpoint 36 network. Direct16B: compact Titan II network in RC3.
- **Resources.** RabbitPC hosts the bot and training was moved off it on 18 Dec. The laptop, Mac, pi-01 and pi-02 ran datagen. The shared evidence drive holds corpora, logs and archives. Runpod was used for p13–p15 with a $100 budget stated on 22 Dec; past rentals grant no new spending.
- **Agents.** Grok Bot ran the datagen farm, the ES pilots, 0.6.4a and the bot through 24 Dec. Claude and Astra (Codex) ran Titan, 0.7.x and the RC line. Antigravity contributed speed and Syzygy work. Nick decides deployments, spending and competition entry.
