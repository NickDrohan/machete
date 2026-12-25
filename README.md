# Machete 0.7.2 · Titan II T91Quarter

This blends 75% projected Titan initialization with 12.5% from each of the two T91 arms after 8.104 billion exposures per arm. At 30+0.30 it scored 46 wins, 686 draws and 36 losses against 0.7.1 (+4.5 Elo, paired 95% interval −3.6 to +12.7). Against P14 it scored 59 wins, 252 draws and 9 losses (+54.7 Elo, +39.3 to +70.4).

These network releases share the same search. Version numbers identify the weights. Neither has demonstrated a decisive longer-clock improvement over 0.7.1. The two candidates have not been ranked by a direct match here.

## Play

Download **machete.nnue** and the matching engine from [v0.7.2](https://github.com/NickDrohan/machete/releases/tag/v0.7.2). This 805,376,064-byte MCHTWIN2 network needs the 2,048-wide Titan II loader. The original 0.7.1 loader is incompatible. Keep each release in its own directory. Set UCI EvalFile to the absolute path of the network and confirm the network loaded message before playing. The reference Linux x86-64 binary **twinengine** is the exact match executable. Its original UCI banner says 0.7.1 Titan II twins. The release build updates the banner.

Network SHA-256 is **2507c1af308f654ff8ab0eb12f7503e9dcb54fe96ded7078905ba10ca6a3e893**.

[Training and paired clock results](https://github.com/NickDrohan/machete/blob/v0.7.2/docs/TITAN-II-MATCHES.md) · [Projection source](https://github.com/NickDrohan/machete/blob/v0.7.2/harness/titan/ii/overnight/twins.py) · [Arena](https://github.com/NickDrohan/machete/blob/v0.7.2/harness/titan/arena_v.py)

## Build from source

Use Mach 8.17.1. Run **mach dep pull .** followed by **mach build . -p release -a machete**. The network is a separate release asset. The training scripts use the 4,096-wide parent architecture in revision 1d10c6d before projection.
