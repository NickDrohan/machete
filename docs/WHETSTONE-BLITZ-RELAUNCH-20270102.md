# Whetstone blitz relaunch — 2 January 2027

The owner authorized one two-hour Secure 8×H100 pod for Whetstone blitz. Pod `h7ed0i20hhenfd` began at 16:46 UTC; the provider stop was verified as 18:44:40 UTC and the controller is configured to drain at 18:27:40 UTC. Compute price $35.12/hour plus 20 GB container disk at $0.10/GB-month. Eight GPUs are idle; the rental supplies the CPU host. The account should not fall back to RabbitPC.

The pod reported 256 visible vCPUs and 217.6 CPU equivalents in cgroup quota. It runs the prior named Whetstone Linux executable SHA256 `e3cc70aa7ac846c9a8b2a7b67dfd7d9032a6771031ac296397ca8ddf13ecd63f`, and D70 network SHA256 `a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63`. Rated standard 3+0, up to two games, 96 search workers per game, ponder enabled, existing opening book and draw policy, opponent rating floor 150 below current blitz rating and no ceiling. No local Syzygy files. The live baseline was 2858.

First two server-verified games:
- [MpzTn3ta](https://lichess.org/MpzTn3ta), Black vs Esperimental (2947), rated draw, +1. A game stream ended with an HTTP error and reconnected to the completed result. One move used about 23 seconds; investigate clock allocation across more games.
- [l9k1bqtP](https://lichess.org/l9k1bqtP), Black vs sunsnake-engine (2777), rated checkmate win, +5. Rating became 2864.

The first two PGNs, controller log and ponder telemetry are preserved at `E:/machete/experiments/whetstone-blitz-relaunch-20270102/whetstone-live-checkpoint-2.tar.gz`, SHA256 `2f8734ba1c304c32b9260e4d2eb3f13f393eb1b8d981ee87cf9e7b5ecec72676`. This is a running operational checkpoint, not a claim of strength improvement. Several 3+0 challenges were declined due to time control or opponents' own daily limits; Whetstone's restored quota state did not show an own-account lock. Follow-up monitoring and end-of-session recovery have been scheduled. Final game outcomes and charges are not yet known.
