# Machete 0.7.4 · Titan II Riposte

[Download the complete x86-64 bundle](https://github.com/NickDrohan/machete/releases/download/v0.7.4/Machete-0.7.4-Riposte.zip) · [All platforms and weights](https://github.com/NickDrohan/machete/releases/tag/v0.7.4) · [Changes, training and evidence](docs/RELEASE-0.7.4.md)

Machete is Nick Drohan's UCI chess engine written in [Mach](https://github.com/briar-systems/mach). Riposte is the compact Titan II network trained through window 70 of the December 31 mixed pass. It won 32 games, drew 99 and lost 21 against RC3 at 3+2. The paired interval reaches equality.

## Play

Extract the ZIP. It contains the weights and separate Windows, Linux and Intel Mac executables. Choose the executable for your system in a UCI chess GUI and keep `machete.nnue` alongside it. On Unix, grant execute permission if necessary. For other supported targets, download the appropriate engine archive and the [network](https://github.com/NickDrohan/machete/releases/download/v0.7.4/machete.nnue) separately.

Start with a fresh engine profile. Check the name `machete 0.7.4 Titan II Riposte` and verify the absolute EvalFile path. In a UCI console send these lines.

```text
uci
isready
position startpos
directeval
go depth 10
```

With the supplied weights, expect `info string directeval 0 40` and a legal best move. If direct evaluation is unavailable or differs, check EvalFile and the network digest before playing. A missing network can leave the engine on classical evaluation.

## Build

The release bundle was built with Mach 8.24.3. Use the tagged source and keep the pinned dependencies. The network is a release asset.

```sh
mach dep pull .
mach dep verify .
mach fmt --check .
mach test .
mach build . -p release -a machete
```

[License](LICENSE) · [Training history](docs/TITAN-II-MATCHES.md) · [Current project context](CONTEXT.md)
