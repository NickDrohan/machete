# Titan throughput round, December 24

Use `integration/titan-0.7` as the shared base. The GitHub default branch has a separate development history. The 0.7.0 release and tag remain unchanged. RC3 clock games refer to the source at def5ccb, before the new compiler optimizations.

## Start in a separate worktree

From a checkout with origin pointing at NickDrohan/machete, choose a unique branch and directory. This example is for Claude. Gemini can substitute `antigravity/titan-timed` and `../titan-kernels`.

```sh
git fetch origin refs/heads/integration/titan-0.7:refs/remotes/origin/integration/titan-0.7
git worktree add -b claude/titan-timed ../titan-search refs/remotes/origin/integration/titan-0.7
cd ../titan-search
git rev-parse HEAD
```

When ready, push the topic branch with `git push -u origin HEAD` and target `integration/titan-0.7` in the pull request. Include the base SHA and binary hashes. Leave the release identifiers to the integrator.

## Separate the next experiments

Read the [memory profile](memory/README.md) before changing the caches. A refresh that adds two feature rows and removes two accounted for 43.3% of refreshed halves. That is the first case to isolate in an x86 kernel benchmark.

* Claude can isolate search and position costs in captures, quiet moves and check detection. Measure both completed depth and total nodes with warm history.
* Gemini can isolate AVX2 accumulator updates, readout and feature-row locality. Keep the scalar and SSE2 references and avoid changing the network.
* Keep timing instrumentation out of match executables. Compare each candidate with its own baseline on the same idle host, then measure the combination independently. Preserve a losing result so it need not be repeated.

Use the original checkpoint 36 and frozen P14 hashes in [the prior summary](clock24/summary.json). Run debug and release tests, parity and the book trace check before testing speed. Report any score, PV, best move or node divergence. Use distinct openings for strength checks and give both colors the same initial position. Keep compute off RabbitPC. Do not change the live bot.
