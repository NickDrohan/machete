# Machete 0.7.1-rc.3 · Titan

**[Next contributor round](harness/titan/ROUND24.md)** · [Fresh 16+0.16 games and sustained speed tests](harness/titan/fresh-results/README.md)

RC3 scored 10 wins, 34 draws and 4 losses on 24 fresh opening pairs. The post-RC3 integration at ca4a984 gained about 1% on timed replays on both hosts. P14 remains faster on that workload. Use the Git revision to identify integration builds.

This integration branch combines [Claude's search work](harness/titan/SPEED.md) with Gemini's dual-perspective kernels, move generation and quiescence changes. [RC2](harness/titan/rc2/README.md) improved throughput by 37.0% over 0.7.0 on an Intel Mac mini. At 8+0.08 it scored 24 wins, 97 draws and 7 losses against P14 across two hosts.

RC3 gained another 1.36% over RC2 on identical Mac searches. It reached 97.37% of P14's fixed-budget throughput on the Mac and 98.21% on the Windows laptop. [Timing samples, paired games and separate RC3 screen](harness/titan/clock24/README.md).

Use the original 0.7.0 network. The x86-64 candidate requires POPCNT. The separate [research tools](harness/titan/searchless/README.md) have no effect on the released weights or engine.

A UCI chess engine written in Mach. This release pairs TitanFast search with the full 2,048-wide Titan network, checkpoint 36. The main research question is how to search more nodes per second while keeping the same decisions at a fixed node budget.

**[Download 0.7.0](https://github.com/NickDrohan/machete/releases/tag/v0.7.0)** · [Work on search speed](harness/titan/README.md) · [Network layout and results](release/titan-070/README.md) · [Older branch documentation](README-064b.md)

Download the archive for your platform **and** the separate [machete.nnue](https://github.com/NickDrohan/machete/releases/download/v0.7.0/machete.nnue) asset. Extract the executable and put the network alongside it. The network is 402,722,880 bytes. The old three-phase file is incompatible. Do not run rated games if the load fails.

## Build from source

This tree contains the optimized Mach sources. Use Mach 8.24.3 for the release build. The dependency revisions are in [mach.toml](mach.toml). An example for Linux x86-64 follows.

```sh
git clone -b integration/titan-0.7 https://github.com/NickDrohan/machete.git titan
cd titan
mach dep pull .
mach test .
mach build -p release -t linux-x86_64 .
gh release download v0.7.0 -R NickDrohan/machete -p machete.nnue -p SHA256SUMS
grep '  machete.nnue$' SHA256SUMS | sha256sum -c -
cp machete.nnue out/linux-x86_64/release/bin/
out/linux-x86_64/release/bin/machete
```

Send these commands in the engine console. Wait for the search to finish before quitting.

```text
uci
isready
position startpos
directeval
go nodes 12000
```

Look for `id name machete 0.7.1-rc.3 Titan`, an active network, `info string directeval 0 30` and a legal best move. A warning about classical fallback invalidates a performance measurement.

## Original 0.7.0 evidence

Against the P14 reference, TitanFast scored 63.77% with 40,000 nodes per move, then 51.17% with four seconds per side plus 40 ms per move on the same 256 paired openings. The clock result was inconclusive. These are offline tests, not an Elo rating or a claim of superiority over another engine. The [study](release/titan-070/README.md) links both PGNs.

The network is a separate release asset. The source tree includes historical training tools and research notes. The Titan guide above supersedes earlier version numbers, network formats and installation directions.
