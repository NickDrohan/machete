# Whetstone high-core clock screen — 2027-01-02

## Status and provenance

Whetstone is a 256-worker search/worker-pool candidate using the existing D70 network, not a newly trained network. This is an engineering screen, not evidence that it is stronger than Riposte. The clocked match executable was built from `bdddf7b1126caf1633be9e5230463ea926bf87e5` and had SHA256 `9883e63edfd5f10712c23ce012f166aef491bd336f2c84b88241445a546364e1`. Its UCI name still said Riposte. The later, named Whetstone build came from `5527ada`, passed 110 Mach tests, and has SHA256 `e3cc70aa7ac846c9a8b2a7b67dfd7d9032a6771031ac296397ca8ddf13ecd63f`. Both used D70 SHA256 `a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63`.

## Machine and lifecycle

Secure 8-H100 SXM pod 5my470qcxgd0vg advertised 256 vCPUs; Linux affinity exposed 256, but cgroup quota was 217.6 CPU equivalents. GPUs were not used. The engine ran, stopped, resized, and exited cleanly through 1, 8, 32, 64, 128 and 256 workers. A separate 96-worker test observed active pondering, no premature bestmove over the observation window, a legal response after ponderhit, and a legal response after stop. This is a short functional test, not sustained scaling or a strength claim.

## Timed test and limitations

Sequential same-engine 256-versus-32 test, 3+2, 256 MiB hash, no ponder, no tablebases, four constructed legal opening prefixes with historical overlap unknown. Games used only automatic draws; a 300-ply cap is unscored. Five of eight scheduled games completed before the screen was stopped to leave time for the live handoff:

* Games 1 and 2, a color-swapped pair: two automatic fivefold-repetition draws.
* Game 4, unmatched opening: automatic fivefold-repetition draw.
* Games 3 and 5: each hit the 300-ply cap and are unscored.

An independent audit replayed the five completed records and checked recorded clocks; no flag was reported. Four partial moves from the unfinished next game are excluded. The harness does not separately persist the elapsed flag event, limiting independent flag verification. The sample is too small to infer strength or thread scaling. Setup, software downloads and brief administrative activity overlapped the timed run; it was not perfectly isolated. Engine-reported NPS counters are not synchronized and should not be treated as a precise scaling measurement.

## Live trial

Following offline tests and an authenticated zero-active-game check, a temporary controller was started for rated standard 3+0 blitz with up to two 96-thread lanes, ponder enabled, no local Syzygy files, and a rating floor 150 below the bot's current blitz rating with no upper limit. The controller is on the same pod and is configured to drain before the provider's 16:21:20 UTC stop. Runtime games and results require separate monitoring; this note does not claim an Elo gain.

The recovered test package and matching SHA256 are stored at `E:/machete/experiments/whetstone-256-20270102/whetstone-final-evidence.tar.gz`, SHA256 `6ec6632db2b94491d67054702b13b329de6c667799445bef894414d84c4a9c15`. It contains the named binary, source archive, match and probe logs, audited PGNs, and controller configuration with a credential placeholder only.
