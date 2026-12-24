# Combined Titan candidates against P14, 24 December 2026

One thread per player, 64 MiB each and 16 seconds plus 160 ms per move. Each opening was played twice with the colors reversed. Both matches used Titan checkpoint 036 and the frozen P14 network. Intervals resample whole opening pairs.

| Build and host | Opening indices | W/D/L | Score | Paired 95% | Flags |
|---|---|---|---:|---:|---:|
| [Reclaim on Windows](reclaim.pgn) | 32100–32115 | 8/22/2 | 59.38% | 53.13–67.19% | 0 |
| [Round 3 on Intel Mac](round3.pgn) | 32300–32311 | 7/16/1 | 62.50% | 50.00–75.00% | 0 |

Reclaim combines Claude c5ae7e4 and Gemini 05fce76 at 0ae8d07, formatted in 213742c. Round 3 combines 502a48c and adcff50 at c95c17e, formatted in bfea2c5. These exploratory samples use different hosts, binaries and openings. They cannot rank the candidates against each other or predict rapid and classical ratings.

On Windows, Round 3 matched Reclaim on all 64 fixed-node comparisons at 50,000 nodes over 32 roots. Its total wall speed ratio was 0.980 (root bootstrap 0.959–1.001). Reclaim is the Windows trial choice because its exact executable played the longer Windows sample and the newer build has no demonstrated Windows speed advantage. The laptop supports AVX-512. The live CPU uses AVX2. With Avx512 disabled and Avx2 enabled on both laptop engines, all 128 comparisons matched at 100,000 nodes across the same 32 roots. Round 3 ran at 0.9935 times Reclaim speed (0.9810–1.0065). The laptop still differs from the live processor.

## SHA-256

- Titan 036 weights dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328
- P14 weights 5d58d1a2b54609a5a2a01a7b1798377dfaaa8b5735bbce2e1ae5a684eda5063e
- Windows Reclaim a2a569b553f05b8405a46e6844746386eae25d3a3c8e444547dfa44bfb67270a
- Intel Mac Round 3 af09f33d5a1946d67107bab29b1a347ed2ae9a0994738128ebf6ba18839d26b8
- Windows Round 3 de46d1c242b439e2be0bbce86e2e8c7a2b686727b5377422bc14023086f17f82
- Opening book 771cd6a00fd622e9a3bcd7cbc21ae4c227fee7d8f51d90ef88fdd4411ac09725

## Round six follow-up

[Windows games](round6.pgn) from b443847 against the same P14 binary and weights scored 3 wins, 11 draws and 2 losses (53.13%, paired 95% interval 40.63–65.63%, no flags). Eight fresh opening pairs began at 33500. The sample uses the clock and settings above. It leaves strength relative to P14 unresolved.

Against Reclaim, all 128 fixed-node comparisons per setting matched across 32 laptop roots at 100,000 nodes. AVX2 gained 3.12% (root bootstrap 1.46–4.79%). Native settings gained 3.26% (1.82–4.60%). These speed gains do not establish an Elo gain. Both candidates kept checkpoint 036.

Windows binary SHA-256 39e7dbe54bdb24a5fb46e62d887c9383c559f3c5380174b2cb7b67741fa24e27
