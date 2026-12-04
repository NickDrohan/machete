<div align="center">

# ♞ machete 0.6.2

**A UCI chess engine written in [Mach](https://github.com/briar-systems/mach)**
*named for what it does to a variation tree*

![version](https://img.shields.io/badge/version-0.6.2-2ea44f?style=for-the-badge)
![platform](https://img.shields.io/badge/windows-x86--64-0078D6?style=for-the-badge&logo=windows)
![language](https://img.shields.io/badge/written%20in-Mach%207.0-8a2be2?style=for-the-badge)
![protocol](https://img.shields.io/badge/protocol-UCI-f39c12?style=for-the-badge)

</div>

---

## 🎯 What changed

**A new network: candidate H.** It is candidate E (the network of 0.6.0 and 0.6.1) trained three more epochs at a lower learning rate: 2.5e-5, halved each epoch, on every 16th record of E's own 134 training corpora, 60.8 million positions. No new data was generated. The trainer and the games that tested it are all Mach (`train tune`, `arena`). The engine, the search and the options are 0.6.1's, and the network file has the same format and width as E's.

| network test, 0.6.1's engine on both sides | games | result |
|---|---|---|
| H against E, 10,000 nodes a move, `book_v2`, SPRT [0,5] | 4,583 | **+11 ± 10 Elo** (1,330 wins, 2,068 draws, 1,185 losses), LLR +2.94, H1 accepted |
| H against E, 20+0.2, one thread, 64 MB, `book_v2`, SPRT [0,5] | 3,251 | **+7.6 ± 5.7 Elo** (410 wins, 2,502 draws, 339 losses, 51.1%), LLR +2.98, H1 accepted |

On 3.03 million held-out positions made after E's data was cut, H's loss is 0.0133299 against E's 0.0133634 (-0.25%). The trainer's float network and the engine's integer network agree to 1.21 cp on average and 7 cp at most over 41,011 positions (E's: 1.41 and 8).

## 📦 What's in the box

The **`-complete.zip`** holds `machete.exe`, `machete.nnue` (candidate H, SHA-256 `DF10FFA5B69BA19FA2FF5B7BC4DE96260988564E0230352FFC8EAC2569FA48A1`), `README.txt` and `SHA256SUMS.txt`. The other archives are CI's builds for Windows, Linux and macOS; they need `machete.nnue` beside them. 0.6.1 loads this network too, and 0.6.2 loads E.

Tablebase files are not included. The 3-4-5 man set is about 1 GB from any Syzygy mirror: put the `.rtbw` and `.rtbz` files in one folder and give it as `SyzygyPath`.

---

<div align="center">

Built with **Mach 7.0.0**, **mach-std 10.1.1** and **mach-json 0.1.0** · network candidate H · tablebase probing after Fathom (MIT); no engine's code is linked

</div>
