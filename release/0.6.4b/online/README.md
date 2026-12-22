# Machete 0.6.4b learning tournament

22 December 2026 · [Competition parent](https://github.com/NickDrohan/machete/commit/dc5dc7a2692e3a82c00a093cca0d6b17ff30a710) · [Results ledger](RESULTS.tsv)

**Keep H for competition.** Pulse1 won the learning tournament. Pulse2
came closest to reproducing the control's strength with fixed weights.
No final checkpoint showed an improvement over H in the retests.

## Standings during learning

Each player played 160 games, 40 against each opponent, 20 per color.
The table reports the whole trajectory of each player. Updating between
games means that even the two legs of a color pair can have different weights.

| Player | W | D | L | Points | Updates | Final weights changed | Mean absolute shift in cp |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pulse1 | 49 | 76 | 35 | 87 | 84 | 1,009 | 0.999 |
| Pulse8 | 47 | 69 | 44 | 81.5 | 91 | 4,248 | 7.963 |
| Pulse2 | 44 | 72 | 44 | 80 | 88 | 1,735 | 1.981 |
| Pulse4 | 40 | 73 | 47 | 76.5 | 87 | 2,695 | 3.989 |
| Frozen | 44 | 62 | 54 | 75 | 0 | 0 | 0.000 |

The following table gives points out of 40 for the row player.

| Player | Pulse1 | Pulse8 | Pulse2 | Pulse4 | Frozen |
|---|---:|---:|---:|---:|---:|
| Pulse1 | — | 20 | 20 | 23.5 | 23.5 |
| Pulse8 | 20 | — | 19.5 | 20.5 | 21.5 |
| Pulse2 | 20 | 20.5 | — | 18.5 | 21 |
| Pulse4 | 16.5 | 19.5 | 21.5 | — | 19 |
| Frozen | 16.5 | 18.5 | 19 | 21 | — |

## Fixed checkpoints against Frozen

All six matches used the same unmodified executable and original H as
opponent. Each row covers 400 games from 200 positions with reversed
colors. Each search had one thread and 32 MiB of hash. No repertoire,
tablebases, or live service was used.

| Player | Nodes per move | W | D | L | Points | Elo vs H | Approx. 95% interval |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pulse1 | 6,000 | 87 | 215 | 98 | 194.5 | -9.6 | -30.8 to +11.7 |
| Pulse2 | 6,000 | 79 | 242 | 79 | 200 | +0.0 | -20.9 to +20.9 |
| Pulse4 | 6,000 | 74 | 223 | 103 | 185.5 | -25.2 | -47.1 to -3.5 |
| Pulse8 | 6,000 | 51 | 208 | 141 | 155 | -79.5 | -102.5 to -57.3 |
| Pulse1 | 12,000 | 86 | 200 | 114 | 186 | -24.4 | -45.3 to -3.5 |
| Pulse2 | 12,000 | 107 | 185 | 108 | 199.5 | -0.9 | -20.4 to +18.7 |

The 6,000-node test used [balanced_200.epd](../../../harness/books/balanced_200.epd).
Its existing balance filter used Stockfish. All moves here came from
Machete, and the only learning signal was the game result. No teacher
scores, moves or weights were supplied for training. The 12,000-node
follow-up selected the league winner and the strongest first retest
after seeing those results. It used the [next 200 unused starts](next200.epd)
from the shuffled league pool. The three sets of played starts are disjoint
by board, turn, castling rights and legal en passant. Transpositions later
in a game remain possible.

Estimate the standard error from the sample variance of the 200 two-game
score fractions. Convert the mean and the endpoints at ±1.96 standard
errors to Elo with `400 log10(p / (1-p))`. Intervals are exploratory,
per match, and unadjusted for multiple comparisons. The search budget
and openings changed across stages. No clock results or external ratings
can be inferred. Three validation games reached the arena's 300-ply cap
and were drawn. No learning game used a cap.

## Learning rule

The [driver](../../../harness/rl/online.py) starts five UCI processes from
the same Mach 8.17.1 competition binary and network H. The tournament
ran on Linux x86-64. A separate 20-game dry run was discarded. For the
official run it shuffled [1,000 starting positions](starts.epd) with seed
20261222 after excluding two with immediate mates. The first 200 draws
from the deck supplied 20 double round robins at 3,000 nodes per move.
The board was checked for a claimable draw before each move. An entrant
could never have two games in progress. Each game started with fresh
search state and the most recent confirmed network load.

For each player's own pre-move boards, reconstruct the exact quantized
hidden activations from the NNUE reference. These are played positions,
excluding hypothetical nodes in the search. Only the 8 × 2,048 signed
output weights can move. The feature transform and all biases stay fixed.
For each output, average its clipped, squared and shifted activation
across those turns, counting zero for other material buckets. Multiply
by the network scale divided by 255 squared to obtain a trace t in cp
per unit of weight.

Give a win sign +1 and a loss sign −1. Among active weights with room in
that direction, target a magnitude of `rate * t[i] / sum(t²)`. Rates
of 1, 2, 4 and 8 target the mean shift of the unrounded evaluation over
that player's turns. Apply seeded systematic rounding, a per-game limit
of two units per weight and a total drift limit of 16 units from H.
If all steps round to zero, move the strongest eligible activation by
one. Check accumulator bounds, reload and confirm the new network.
Leave draws and Frozen untouched.

The league had 224 checkmates and 176 draws. The independent replay
verified all 350 signed updates, active indices, results, pairing, and
pre/post hashes through the final five files. Mach and NumPy agreed on
113 positions per final network. The archive includes all 2,800 official
games, the signed deltas, and the interactive standings.

## Reproduce or inspect

For the supplied archive, run the following at the extracted root using
Python 3.12 with chess 1.11.2 and NumPy 2.3.5. These are the tested versions.

```sh
python harness/rl/verify_online.py . --activations
python harness/rl/score_online.py . --deep
python harness/rl/verify_online.py . --after 200 --export halfway
```

The last command reconstructs all five files in a fresh directory.
Change 200 to any number from 0 through 400 in logged game order.
Choose multiples of 20 for an equal game count per contender.
The signed delta log is sufficient for exact checkpoint recovery.

To run a new tournament in a competition checkout, point ENGINE and NET
at the absolute paths of the baseline executable and H. Use a fresh
output path. Submit through the repository queue with an available runner.

```sh
python harness/jobqueue.py submit --team owner --id ON-REPLAY --change "Repeat online league" \
  --test Pulse --against Frozen --tc 3000 --predicted 0 -- \
  python -u harness/rl/online.py "$ENGINE" "$NET" release/0.6.4b/online/starts.epd new-league \
  --cycles 20 --nodes 3000 --seed 20261222
```

A rerun may vary across builds and hardware. The archive uses the
following SHA-256 identifiers.

```text
91c39742b36581a160e183e3ca9ec10246b401ad17f555a45403a8427e6af4bd  Linux x86-64 competition executable
df10ffa5b69ba19fa2ff5b7bc4de96260988564e0230352ffc8eac2569fa48a1  Frozen/machete.nnue
03aba8bc855214e115aef41327678ea060093ccf3f80f1cb1c60acca8260f268  Pulse1/machete.nnue
1f00d1b3b52ef628bab67834d6e2a0dcb8a6561ea1f631eda37600865497cc82  Pulse2/machete.nnue
1f35b9df34430e644ebccf746b71f3694529e9b35deff6f83f5d9f8d851dafd3  Pulse4/machete.nnue
d4e491a22ffe265306389becfb2b916e910b03ff1cd26006c77fb2dff9d159ed  Pulse8/machete.nnue
```
