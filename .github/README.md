# Machete 0.6.4b

This competition branch uses **Mach 8.17.1** and Machete's original
1,024-wide H network. The January 2027 match runs offline through UCI.
Keep `machete.nnue` beside the executable and verify that `EvalFile` has
a default value at startup. The match director sets the clock, threads
and hash for each entrant. The live bot is unchanged.

[Current results and reproduction](../release/0.6.4b/performance.md) ·
[Measurement ledger](../release/0.6.4b/RESULTS.tsv) ·
[Source and engine design](../README.md)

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
unchanged. Use the current results above for this branch's executable.
