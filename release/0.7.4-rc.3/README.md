# Machete 0.7.4 RC3 · Titan II Direct16B Compact

[Download the playable ZIP](https://media.githubusercontent.com/media/NickDrohan/machete/release/0.7.4-rc.3/release/0.7.4-rc.3/Machete-0.7.4-rc.3.zip) · [Archive SHA-256](SHA256SUMS) · [Extracted file hashes](CONTENTS.sha256) · [Source](../../src/)

The original 622,755,787-byte ZIP is stored in Git LFS. It includes one compact network, Windows, Linux and macOS x86-64 executables, instructions, license and checksums. This is an offline research candidate. The last stable release for this comparison is [v0.7.3](https://github.com/NickDrohan/machete/releases/tag/v0.7.3).

## Fetch and verify

With Git LFS installed, clone the candidate into a separate directory.

```sh
git clone --single-branch --branch release/0.7.4-rc.3 https://github.com/NickDrohan/machete.git machete-rc3
cd machete-rc3
git lfs pull --include="release/0.7.4-rc.3/Machete-0.7.4-rc.3.zip"
cd release/0.7.4-rc.3
```

A small text file beginning with the Git LFS spec URL is only a pointer. Verify the ZIP before extraction. In PowerShell run `Get-FileHash .\Machete-0.7.4-rc.3.zip` and compare against SHA256SUMS. On Linux run `sha256sum -c SHA256SUMS`. On macOS run `shasum -a 256 -c SHA256SUMS`.

Extract the whole folder. Leave `machete.nnue` beside the executable. On Linux or macOS give the matching binary execute permission. In a new UCI profile verify the engine identifies as `machete 0.7.4-rc.3 Titan II Direct16B`. Check the default EvalFile and issue `position startpos` followed by `directeval`. If direct evaluation is unavailable, check the network path before playing.

## Build or reproduce the compact network

The branch root contains the tested RC3 Mach project. Using Mach 8.24.3 from the repository root, run these commands.

```sh
mach dep pull .
mach dep verify .
mach test .
mach build . -p release -a machete
```

For a source-only checkout without downloading the ZIP, set `GIT_LFS_SKIP_SMUDGE=1` during clone. To recreate the compact network from the [v0.7.3 original](https://github.com/NickDrohan/machete/releases/download/v0.7.3/machete.nnue), use a new output path and Python 3.

```sh
python release/0.7.4-rc.3/compact.py pack original.nnue machete.nnue
```

| Network | SHA-256 |
|---|---|
| Original MCHTWIN2 | `ad55eb3bb3514255c3ec8255bd0142508dd53b65f30990b91944bbcb47e020e8` |
| Compact MCHPRN01 | `8c5e981711b8501156f37aca1180be274b791b6124c24fafae5d17f4906680b8` |

Keep the dense file for older engines and training. RC3 omits 44,816 structurally unreachable rows, saving 183,566,336 bytes on disk. Memory savings depend on the workload. RC3 retains RC1 search. The original Windows build passed 108 Mach tests and matched RC1's normalized traces on 96 openings. The package also includes cross-built Linux and Intel Mac binaries. No Elo gain is claimed.
