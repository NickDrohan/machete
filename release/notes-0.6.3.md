<div align="center">

# ♞ machete 0.6.3

**A UCI chess engine written in [Mach](https://github.com/briar-systems/mach)**
*named for what it does to a variation tree*

![version](https://img.shields.io/badge/version-0.6.3-2ea44f?style=for-the-badge)
![platform](https://img.shields.io/badge/windows-x86--64-0078D6?style=for-the-badge&logo=windows)
![language](https://img.shields.io/badge/written%20in-Mach%207.0-8a2be2?style=for-the-badge)
![protocol](https://img.shields.io/badge/protocol-UCI-f39c12?style=for-the-badge)

</div>

---

## 🎯 What changed

**A new network: candidate P-200M.** It is candidate H (the network of 0.6.2) fine-tuned on the 200M self-play data campaign: 2 epochs at a learning rate of 2e-5, multiplied by 0.8 after the first epoch, batch 16,384, on 212.8 million positions an epoch. The network file has the same format and width as H's (format 5, SCReLU, 1,024 wide), so 0.6.2 loads it and 0.6.3 loads H.

**The engine is the faster 0.6.2 build** that has played on Lichess since 15 December 2026: the same search, move for move (the same node counts), with move ordering scored in one pass, buffered UCI input, and move parsing that checks king safety only for the moves that spell the same. It is about 9% faster in search than the 0.6.2 release build. Its 73 tests pass, and on three positions to depth 13 with the new network it gives the same node counts and moves as that build.

### Training data

The `dg200m` campaign ran on five machines (RabbitPC, a laptop, a Mac, pi-01 and pi-02), every chunk checked by SHA-256. The corpus was built when the finished `dg200m` chunks passed 200 million positions.

| stream | chunks | records | unique after dedupe | copies |
|---|---|---|---|---|
| dg200m (self-play, labelled by search) | 1,375 | 200,128,894 | 175,505,529 | 1 |
| critical1 (critical positions) | 904 | 53,914,816 | 37,289,371 | 1 |
| field (Machete against an engine field) | 1 | 3,651 | 3,559 | 1 |
| lichess (the live bot's public games) | 1 | 2,584 | 2,273 | 1 |
| weak (weakness set, in-sample) | 1 | 448 | 448 | 16 |
| **per epoch** | | | **212,807,900** | |

Records are deduplicated on position and score, dg200m first. Two chunks are held out and never trained on: dg200m `mac_adaptive2_c00035.bin` and critical1 `mac_critical1_c00001.bin`. This is the same recipe as the 57M and 100M milestones (candP-57M, candP-100M); only the amount of dg200m data changes.

### Training

Fine-tuned from `candH-tail.nnue` with the reference PyTorch trainer on an RTX 4060 Ti (CUDA), streaming the corpus in windows of 60 million positions. It ran from 18:48:56 to 19:19:26 ET on 17 December 2026, 30.5 minutes, about 343,000 positions a second.

| epoch | training loss | validation loss (500,000 held out) |
|---|---|---|
| 1 | 0.00627 | 0.00606 |
| 2 | 0.00601 | 0.00594 |

Output: `candP-200M.nnue`, SHA-256 `66B2AD3F60E41FB1CB368D06AF47616126D7C77E91F70870CA7BB266839673D0`.

### Held-out loss

| held-out set | positions | H (0.6.2) | P-200M | candP-100M |
|---|---|---|---|---|
| H's 3.03M set | 3,030,267 | 0.0133299 | **0.0124161** | 0.0125140 |
| dg200m holdout | 418,859 | 0.0071242 | **0.0060964** | |
| critical1 holdout | 67,583 | 0.0071288 | **0.0063214** | |
| weak set (in-sample) | 448 | 0.0374282 | 0.0191349 | |

The trainer's float network and the engine's integer network agree to 1.08 cp on average and 3 cp at most over 40 positions.

### Games

SPRT [0,5], P-200M against H, 0.6.2's engine on both sides, 10,000 nodes a move, `book_v2`:

| games | wins | draws | losses | score | Elo | LLR | verdict |
|---|---|---|---|---|---|---|---|
| 852 | 185 | 374 | 293 | 0.437 | **-44 ± 24** | -3.01 | H0 accepted: worth at most 0 Elo |

The earlier milestones scored the same way: candP-57M -51 ± 25 (750 games) and candP-100M -42 ± 23 (925 games). The held-out loss keeps falling with more data, but at fixed nodes the new networks have not beaten H in games. A 17-opponent field gauntlet was still running when the owner chose to release 0.6.3 and put it live, so its result is not included here. 0.6.3 goes live on Lichess for live testing.

## 📦 What's in the box

The **`-complete.zip`** holds `machete.exe`, `machete.nnue` (candidate P-200M, SHA-256 `66B2AD3F60E41FB1CB368D06AF47616126D7C77E91F70870CA7BB266839673D0`), `README.txt` and `SHA256SUMS.txt`. The other archives are CI's builds for Windows, Linux and macOS; they need `machete.nnue` beside them.

Tablebase files are not included. The 3-4-5 man set is about 1 GB from any Syzygy mirror: put the `.rtbw` and `.rtbz` files in one folder and give it as `SyzygyPath`.

---

<div align="center">

Built with **Mach 7.0.0**, **mach-std 10.1.1** and **mach-json 0.1.0** · network candidate P-200M · tablebase probing after Fathom (MIT); no engine's code is linked

</div>
