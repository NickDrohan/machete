# Whetstone blitz relaunch — 2 January 2027

The owner authorized one two-hour Secure 8×H100 pod for Whetstone blitz. Pod `h7ed0i20hhenfd` began at 16:46 UTC; the provider stop was verified as 18:44:40 UTC and the controller is now configured to drain at 18:14:40 UTC. Compute price $35.12/hour plus 20 GB container disk at $0.10/GB-month. Eight GPUs are idle; the rental supplies the CPU host. The account should not fall back to RabbitPC.

The pod reported 256 visible vCPUs and 217.6 CPU equivalents in cgroup quota. It runs the prior named Whetstone Linux executable SHA256 `e3cc70aa7ac846c9a8b2a7b67dfd7d9032a6771031ac296397ca8ddf13ecd63f`, and D70 network SHA256 `a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63`. Initially rated standard 3+0; now 3+0 through 3+2. Up to two games, 96 search workers per game, ponder enabled, existing opening book and draw policy, opponent rating floor 150 below current blitz rating and no ceiling. No local Syzygy files. The live baseline was 2858.

First two server-verified games:
- [MpzTn3ta](https://lichess.org/MpzTn3ta), Black vs Esperimental (2947), rated draw, +1. A game stream ended with an HTTP error and reconnected to the completed result. One move used about 23 seconds; investigate clock allocation across more games.
- [l9k1bqtP](https://lichess.org/l9k1bqtP), Black vs sunsnake-engine (2777), rated checkmate win, +5. Rating became 2864.

The first two PGNs, controller log and ponder telemetry are preserved at `E:/machete/experiments/whetstone-blitz-relaunch-20270102/whetstone-live-checkpoint-2.tar.gz`, SHA256 `2f8734ba1c304c32b9260e4d2eb3f13f393eb1b8d981ee87cf9e7b5ecec72676`. This is a running operational checkpoint, not a claim of strength improvement. Several 3+0 challenges were declined due to time control or opponents' own daily limits; Whetstone's restored quota state did not show an own-account lock. The current operator is monitoring and plans to recover evidence before the provider stop. Final game outcomes and charges are not yet known.

## Later checkpoint

Third game [SoYEmVPI](https://lichess.org/SoYEmVPI): White vs pichichusautomatico (2754), rated win on time, +4; blitz 2868. The controller log shows an online Lichess endgame-tablebase move; no local Syzygy files are present. PGNs and telemetry for the first three games are in `E:/machete/experiments/whetstone-blitz-relaunch-20270102/whetstone-live-checkpoint-3.tar.gz`, SHA256 `9c0d3f57f1b9cf332b492d808849be24b260fb568fcc0534a62925cbb636fa99`.

A separate scheduled monitoring attempt could not authenticate to Runpod and paused itself; the separate recovery task was paused as well. Do not assume scheduled monitoring or recovery will occur. The current operator is monitoring this session directly. The provider-side stop remains configured.

## Clock acceptance adjustment, 17:26 UTC

Repeated 3+0 challenges were declined for being too fast and incoming blitz challenges were declined by the 3+0-only filter. With no active game or pending challenge, the controller drained and restarted after an authenticated no-active-game check. It now seeks 3+2 and accepts 3+0 through 3+2; bullet and 3+3 were rejected by an offline admission test. The opponent rating floor, 96-worker lanes and pondering are unchanged. A second authenticated check found no active games before reconnection. To leave enough time for 3+2 games, controller drain moved from 18:27:40 to 18:14:40 UTC; provider stop remains 18:44:40 UTC. Outcome impact is unmeasured.
