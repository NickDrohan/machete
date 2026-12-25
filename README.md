# Machete 0.7.3 · Titan II Direct16B

This is the projected direct BT4 checkpoint after 16,626,441,258 training exposures. At 20+0.20 it scored 37 wins, 329 draws and 18 losses against 0.7.1 (+17.2 Elo, paired 95% interval +4.5 to +29.9). On new openings at 30+0.30 it scored 40 wins, 434 draws and 38 losses (+1.4 Elo, −10.9 to +13.6). The short-clock gain did not replicate.

These network releases share the same search. Version numbers identify the weights. Neither has demonstrated a decisive longer-clock improvement over 0.7.1. The two candidates have not been ranked by a direct match here.

## Play

Download **machete.nnue** and the matching engine from [v0.7.3](https://github.com/NickDrohan/machete/releases/tag/v0.7.3). This 805,376,064-byte MCHTWIN2 network needs the 2,048-wide Titan II loader. The original 0.7.1 loader is incompatible. Keep each release in its own directory. Set UCI EvalFile to the absolute path of the network and confirm the network loaded message before playing. The reference Linux x86-64 binary **twinengine** is the exact match executable. Its original UCI banner says 0.7.1 Titan II twins. The release build updates the banner.

Network SHA-256 is **ad55eb3bb3514255c3ec8255bd0142508dd53b65f30990b91944bbcb47e020e8**.

[Training and paired clock results](https://github.com/NickDrohan/machete/blob/v0.7.3/docs/TITAN-II-MATCHES.md) · [Projection source](https://github.com/NickDrohan/machete/blob/v0.7.3/harness/titan/ii/overnight/twins.py) · [Arena](https://github.com/NickDrohan/machete/blob/v0.7.3/harness/titan/arena_v.py)

## Build from source

Use Mach 8.17.1. Run **mach dep pull .** followed by **mach build . -p release -a machete**. The network is a separate release asset. The training scripts use the 4,096-wide parent architecture in revision 1d10c6d before projection.
