machete 0.6.5
=============

A UCI chess engine written in Mach (https://github.com/briar-systems/mach),
a low-level, explicitly typed systems language. Windows x86-64.

  machete.exe     the engine (no runtime or installer needed)
  machete.nnue    its evaluation network; keep it in the same folder


Using it in Arena (or any UCI GUI)
----------------------------------
1. Put both files in one folder, e.g. Arena\Engines\machete\.
2. Engines > Install New Engine > choose machete.exe; type UCI.
3. That's it. The engine loads machete.nnue from its own folder on start-up;
   the EvalFile option shows the path it loaded. If it shows <empty>, the
   network was not found and the engine is playing on its much weaker
   fallback evaluation - check the file is beside machete.exe.

Options:
  Threads   1 to 32 (default 1). Lazy SMP.
  Hash      the transposition table, 1 MB to 32 GB (default 128), rounded down to a power of two.
  EvalFile  path to a network file; defaults to machete.nnue beside the exe.
            0.5.0 reads three-layer networks (768 wide, inputs chosen by the
            phase of the game); 0.4.1's and earlier (king zones) do not load.
            0.5.4 also reads SCReLU networks (format 5). 0.5.5 reads only
            1,024-wide networks; 0.5.4's (768 wide) do not load.
  Ponder    supported: go ponder, ponderhit and stop.
  Repertoire  0 to 100 (default 40): prefer the author's openings - White the
            Vienna, English and Catalan; Black the Marshall, Nimzo-Indian and
            Grunfeld - by this many centipawns. 0 plays without it.
  Contempt  0 to 100 (default 0): against an opponent rated at or below the
            engine, score draws this much against it. Needs UCI_RatingAdv.

  SyzygyPath  a folder of Syzygy tablebase files (.rtbw and .rtbz, up to five
            men); the search then knows the result of such endings exactly,
            and the root plays them out by DTZ. Empty by default.
  UCI_Chess960  plays Chess960 (Fischer Random): castling is sent and read as
            the king taking its own rook, as Chess960 GUIs expect.

Not supported yet: opening books.


What changed since 0.6.3
------------------------
p14: the d342e14 search with the phase3 network trained on 6.18 billion
positions (format 5, SCReLU, 1,024 wide). Against the w40 kb16-h1536 network
on 0.6.4a, phase3 scored +24.01 +/- 9.00 Elo over 1,768 games at 8+0.08
(332 wins, 210 losses, 1,226 draws; SPRT [0,5] passed at LLR +2.97).


What changed since 0.6.2
------------------------
A new network, candidate P-200M: candidate H (0.6.2's) fine-tuned on the 200M
self-play data campaign, 2 epochs on 212.8 million positions an epoch. Its
held-out loss on H's 3.03 million positions is 0.0124161, against H's 0.0133299.
At 10,000 nodes a move it scored -44 +/- 24 Elo against H over 852 games (185
wins, 374 draws, 293 losses; SPRT [0,5] accepted H0 at LLR -3.01). The engine is
the faster 0.6.2 build that has played on Lichess since 15 December 2026: the
same search, move for move, about 9% faster. The network file format and width
are unchanged, so 0.6.2 loads P-200M and 0.6.3 loads H.


What changed since 0.6.1
------------------------
A new network, candidate H: candidate E (0.6.0's and 0.6.1's) trained for three
more epochs at a lower learning rate (2.5e-5, halved each epoch) on every 16th
record of E's own training corpora, 60.8 million positions, no new data. The
engine, its search and its options are 0.6.1's; the network file format and
width are unchanged, so 0.6.1 loads H and 0.6.2 loads E. Against E on the same
search: +11 +/- 10 Elo over 4,583 games at 10,000 nodes a move (1,330 wins,
2,068 draws, 1,185 losses; SPRT [0,5] accepted at LLR +2.94), and +7.6 +/- 5.7
Elo over 3,251 games at 20+0.2 on one thread (410 wins, 2,502 draws, 339
losses; SPRT [0,5] accepted at LLR +2.98).


What changed since 0.6.0
------------------------
With SyzygyPath set, the engine now reads the DTZ tables (.rtbz) beside the
WDL ones and plays a tablebase ending itself: at the root it searches only
the moves that keep the best result and, in a won ending, keep it winnable
inside the fifty-move rule. Against 0.6.0 on 21 tablebase wins that need 40
to 100 plies to the next capture or pawn move, each played twice with colours
swapped: 0.6.1 won about 20 of its 21, 0.6.0 about 4 (20 wins, 18 draws, 4
losses). Put the .rtbz files in the same folder as the .rtbw files. New
debugging commands: tbdtz and tbroot. The network, the options and the search
elsewhere are 0.6.0's.


What changed since 0.5.6
------------------------
Built with Mach 7.0. The search is the same move for move (the same node
count on every position tested) and 5.3% faster; the executable is 187 KB
where it was 321 KB. The network kernels are now written as instructions,
not bytes. The network is candidate E: 0.5.6's recipe trained again with
every position labelled up to 18 November, including deeply searched
middlegames and games played on from positions the bot lost. Against
0.5.6's network on the same search: -1 +/- 15 Elo at 10+0.1 over 2,000
games. It finds the right move in 403 of 691 positions from lost games,
where 0.5.6's network finds 387 (16 more; not significant on its own).
Options, the repertoire and the network file format are unchanged.


What changed since 0.5.5
------------------------
Continuation history: a quiet move is ordered by how it has done after the
same reply, as well as in general. +10 Elo against 0.5.5 over 6,000 games at
10+0.1, same network. Syzygy tablebases of up to five men are read in the
search (SyzygyPath), decoded in Mach. Chess960 (UCI_Chess960).


What changed since 0.5.4
------------------------
The network is 1,024 wide (was 768), trained on 0.5.4's data plus this
week's deeply labelled middlegame positions and positions from the bot's
own lost games: +13 Elo against 0.5.4's network on the same search, 10+0.1,
1,355 games, and every 1,024-wide network measured was ahead of it. A forced
move on a clock is searched only far enough to ponder. 0.5.4's network does
not load in 0.5.5.


What changed since 0.5.3
------------------------
With an increment, each move aims for twice the time it did (sudden death is
unchanged). Three search changes: a table score whose bound lies past the
evaluation replaces it, a ply more reduction at expected cut nodes, and
ProbCut at 200. Together: +25 +/- 15 Elo against 0.5.3's search at 30+0.3
over 2,000 games. The network is SCReLU (clipped and squared hidden values,
file format 5): +9 +/- 15 against 0.5.3's network on 0.5.4's search, 10+0.1,
2,000 games. 0.5.3's network still loads.


What changed since 0.5.1
------------------------
The network and search are 0.5.1's (the same tree with an increment and the
repertoire off). The repertoire's Vienna Gambit against 2...Nf6 gave way to
3.Bc4: three top engines won a bishop the same way after 3.f4 (7.Bb5+ c6
8.O-O cxb5). Without an increment each move takes a twentieth of the clock,
not a twenty-fifth, since the search spends less than half its aim (+2 +/- 22
at 30+0, no losses on time). New options, off by default: Hash (1 MB to
32 GB), PasserBonus and SuddenMoves.


What changed since 0.5.0
------------------------
Two search changes and a network, each measured on its own, then together:
razoring in the last two plies (+15 +/- 12 alone); losing captures searched
after the quiet moves (+10 +/- 12); the network C33F280P3ALL, 0.5.0's recipe
plus rook endings, more ordinary positions and deep self-play (+13 +/- 12).
As packaged against 0.5.0 as released: +19 +/- 12 Elo at 10+0.1 over 3,000
games. Against Koivisto 9.0 over 1,200 games: -228 +/- 24, where 0.5.0 scored
-255 +/- 25.

The clock: time spent pondering counts toward the reply when the opponent
plays the expected move (PonderCredit, PremoveChain); games without increment
keep a reserve for lag (MoveOverhead, default 20 ms); EndgameTime and
EndgameMen give endings more time, off by default.


What changed since 0.4.1
------------------------
One thing in play: the network. Each side's inputs are now chosen by the
phase of the game - the opening (queens on, 28 or more men), the middlegame
(queens on) and the endgame (queens off) - where 0.4.1 chose them by where
its king stood, among eight zones. The network, C33F280P3, is 3.5 MB where
0.4.1's was 9.4 MB, trained on 644 million positions: 0.4.0's recipe with
280 million Fischer Random positions where it had 140 million. The search is
0.4.1's. As packaged against 0.4.1 as released, +26 +/- 18 Elo at 10+0.1 over
1,500 games (346 wins, 920 draws, 234 losses). The network
against 0.4.1's on the same search: +19 +/- 18 at 10+0.1 (1,500 games),
+18 +/- 28 at 60+0.6 (600).

It is also faster, playing the same moves: the smaller network stays in
cache, and a move's changes to the network's sums are applied in one pass
(two new AVX2 kernels). 1.24 times 0.4.1's nodes per second on one thread.


What changed since 0.4.0
------------------------
One thing, in the search: thirteen of the fifteen constants that decide how
hard it prunes and reduces, tuned by SPSA in self-play (about 31,000 games).
They had been inherited from other engines when machete still evaluated by
hand. Against 0.4.0's search with the same network: +31 +/- 18 Elo at 10+0.1
over 1,500 games, +14 +/- 28 at 60+0.6 over 600. Against Koivisto 9.0 over
1,200 games at 10+0.1: 0.4.0 -308 +/- 28, 0.4.1 -291 +/- 27. The network is
0.4.0's. Every constant is still a UCI option (RfpMargin, LmrDiv and so on).


What changed since 0.3.6
------------------------
One thing: the network. C33F140 is 0.3.6's recipe (364 million positions) plus
140 million of a new kind: games Stockfish 19 played from Fischer Random
(Chess960) starting positions in which one side begins at a real but not
decisive disadvantage - a pawn or two, the exchange, a queen for a rook and a
minor piece, two dozen kinds of trade in all - with 20 million from balanced
trades. 504 million positions, the same 768-wide shape. Trained on that data
alone a network was far weaker than 0.3.6's; added to 0.3.6's data it is the
first network to beat it. Against 0.3.6's network on the same engine: +20 +/-
22 Elo at 10+0.1 over 988 games and +32 +/- 34 at 60+0.6 over 409 games, both
sequential tests accepted (at least 10 Elo); as packaged against 0.3.6 as
released, +22 +/- 23 over 853 games, accepted. The search, the repertoire and
the options are 0.3.6's; it is built with Mach 6.10.1, which plays the same
moves a little faster.


What changed since 0.3.5
------------------------
One thing, in the search: when the side to move has its queen within two
squares of the enemy king, its quiet moves are no longer pruned near the
horizon and are reduced one ply less. On lichess 0.3.3 took a pawn and was
mated in five by quiet moves it had pruned; 0.3.4 needed depth 22 to see it,
0.3.6 sees it at depth 18. Against 0.3.4 with the same network: +2 +/- 17
Elo over 1673 games, no cost. The network is 0.3.5's.


What changed since 0.3.4
------------------------
One thing: the network. C33 is 0.3.4's recipe plus 10.5 million more of the
data farm's positions (Stockfish 19 at 1500 nodes a move from a broad opening
book): 364 million in all. Against 0.3.4's network on the same engine at
10+0.1: +18 +/- 21 Elo over 1096 games, SPRT accepted; the packaged engines
head to head, +5 +/- 11 over 4000 games. The search, the repertoire and the options are 0.3.4's.


What changed since 0.3.3
------------------------
One thing: the network. C30 is trained on 0.3.3's positions plus 40 million
new ones that the data farm's Raspberry Pis made, Stockfish 19 against itself
at 1500 nodes a move from a broad opening book: 353 million in all, the same
768-wide shape. Head to head at 10+0.1 against 0.3.3 as released: +24 +/- 24
Elo over 824 games (204 wins, 474 draws, 146 losses), SPRT accepted. The
search, the repertoire and the options are 0.3.3's.


What changed since 0.3.2
------------------------
One thing in how it plays: the repertoire above, on by default. Measured at
no cost: +3 +/- 22 Elo against the same engine without it, from the start
position (1000 games). The network and search are 0.3.2's. New options:
Contempt, UCI_RatingAdv and Variety, off by default, and Avx2, on (turning it
off forces the SSE2 kernels, for timing).


How strong
----------
0.4.0 is 0.3.6 plus about +20 (three tests, 2250 games in all). 0.3.6
plays as strongly as 0.3.5 against itself (+2 +/- 17) and sees attacks on its
king sooner. 0.3.5 was 0.3.4 plus about +5 (4000 games); 0.3.4 was 0.3.3 plus +24. 0.3.2 changed one thing from 0.3.1, the
network: head to head at 10+0.1, +28 +/- 27 Elo over 659 games (176 wins, 360
draws, 123 losses). Against three outside engines at 2+1, on the openings
0.3.1 and 0.3.0 played:
  Spike 1.4      51 wins,  8 draws,  1 loss     (0.3.1: 49,  9, 2)
  Rybka 2.3.2a   45 wins, 12 draws,  3 losses   (0.3.1: 43, 11, 6)
  Koivisto 9.0    0 wins, 17 draws, 43 losses   (0.3.1:  1, 15, 44)
63.6% against them together where 0.3.1 scored 61.4%: about +15 Elo, inside
the noise of 180 games but in the direction the head-to-head test measured.
On the CCRL Blitz scale (2+1, one CPU) that is still somewhere around
3050-3150; ASSESSMENT.md in the repository explains why only a range.


What changed since 0.3.1
------------------------
Network: C22 - 8 king buckets x 768 inputs -> 768 -> 8 output layers, half
again 0.3.1's width, trained on 282 million positions: 0.3.1's 262 million
plus 20 million from the engine's own games labelled by Stockfish 19. At
equal time, 768 wide beat 512 wide on the same data by +13 +/- 17 Elo
(SPRT accepted, 10+0.1). 1024 wide lost (-17 +/- 26): at that width the
slower evaluation costs more than the network adds.

Nothing else changed: the search, options and AVX2 kernels are 0.3.1's, the
kernels generated for the new width.

Built with Mach 6.5.0 and mach-std 9.2.0.


Credits
-------
Built with the Mach compiler 7.0.0, mach-std 10.1.1 and mach-json 0.1.0. The
network's training positions were labelled by Stockfish, Berserk, Alexandria,
Obsidian, Caissa, PlentyChess and Reckless, and by the theoden8 corpus; no
engine's code is used.
