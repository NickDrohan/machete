# Machete 0.6.4b · December 22 experiment

**The competition build remains [0.6.4b](https://github.com/NickDrohan/machete/tree/0.6.4b).**
This experiment fixed three regressions. Its two matches against the
competition build did not establish a playing gain.

This branch uses **Mach 8.17.1** and Machete's original
1,024-wide H network. The January 2027 match runs offline through UCI.
Keep `machete.nnue` beside the executable and verify that `EvalFile` has
a default value at startup. The match director sets the clock, threads
and hash for each entrant. The live bot is unchanged.

[December 22 search trials](../release/0.6.4b/dec22.md) ·
[December 17 compiler comparison](../release/0.6.4b/performance.md) ·
[Measurement ledger](../release/0.6.4b/RESULTS.tsv) ·
[Source and engine design](../README.md)

This version checks for stalemate before using a static leaf score
and verifies immediate mates before pruning a suspect capture. The
default time settings are unchanged. With zero overhead and zero
increment, the engine now respects the sudden-death budget.

The December 17 build remains available at
[dc5dc7a](https://github.com/NickDrohan/machete/tree/dc5dc7a2692e3a82c00a093cca0d6b17ff30a710).
Both use the same network and UCI name. Use the binary checksums
in the trial reports to identify a build.

## Build this branch

Use a recursive checkout. The Mach 8 manifest pins std 10.20.1 and
json 0.4.0. From the project root run the following commands.

```sh
mach fmt --check .
mach test . --profile debug
mach test . --profile release
mach build . --profile release -a machete
```

Copy `net/machete.nnue` into the release binary's directory. To test a
Windows build with python-chess installed, run the following command.

```sh
python bot/preflight-064b.py out/windows-x86_64/release/bin/machete.exe
```

On Linux x86-64 use `out/linux-x86_64/release/bin/machete`. This check
runs locally. It does not connect to Lichess.

## Earlier builds

The [original 0.6.4b notes](../release/notes-0.6.4b.md) and the root
README describe the earlier Mach 7 build. Its Linux binary hash and
clock results belong to that revision. H and the optional book are
unchanged. Use the December 22 report for this branch's executable.
