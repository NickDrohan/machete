# Titan II research branch

Build this branch separately from 0.7.1. The Mach executable requires MCHTITN2 weights for NNUE. Confirm the load message before search. The existing classical fallback still exists. These weights are incompatible with the released bot.

The eight Titan phases each use 32 own-king squares after vertical perspective normalization and horizontal reflection. Bank = 32 × phase + 4 × rank + file. Every row contains 4,096 int16 weights. The shared bias and eight material heads retain the same arithmetic as checkpoint 36. The initialization copies each old zone into its child ranks, duplicates the accumulator and splits each integer head coefficient between its two copies. This is a strength-neutral starting point by design.

## Offline collection

Use Python 3.11, chess 1.11.2 and NumPy. Set PYTHONPATH to harness/titan and harness/titan/selfplay. Run from an isolated worker directory. Keep one writer per output directory. The parent executable must be the official 0.7.1 build for the worker. The generator uses 32 MiB hash per engine and one thread. Set START to 37200 on Mac and 37800 on Windows for reproduction only. Reserve new ranges for future rounds.

~~~sh
python "$H/selfplay/self1.py" --engine "$PARENT" --net "$NET" --book book_v2.epd --exclude balanced_200.epd --workers 2 --nodes 16000 --start "$START" --count 600 --out games
python "$H/ii/losses.py" games
python "$H/ii/pack.py" games
~~~

The analyzer can start once games/manifest.json exists. It validates legal replay, draw rules and checkmate, then ranks losing-side decisions by mover-relative score swings. Up to five roots get a fresh 64k-node search. Each different move is compared to the original using the same child budget with cleared hash and reversible move history. Keep pairs only if both 64k and 128k child comparisons give the played move at most −100 cp, the alternative at least −75 cp and a gap of at least 100 cp. These are same-engine hypotheses. A mate score uses a signed sentinel. Forced losses, missing scores and unchanged moves cannot create positive labels. Draws are replayed but contribute no move pairs. A STOP file under games or games/losses stops its respective worker.

The saved order is played child, alternative child. Both scores are from the opponent's perspective, so the preferred child should have the lower score. Reserve game groups by the SHA256 of the opening index modulo ten within this fixed book and seed. Check normalized starting FENs with audit.py before merging collections. Use a separate untouched book for promotion.

## Dual H200 rehearsal

Use the same training-only, game-group filtered and pre-shuffled T91 shard on both GPUs. Supply int16 NumPy rows of shape (N,68) in the original history-corrected Titan layout with mover-relative Q in word 64. Verify provenance and game splits upstream. Row validation cannot recover game identities. The pair archives contain only corrections, no replacement for this broad training data.

~~~sh
python expand.py net-036.nnue init.nnue
torchrun --standalone --nproc-per-node=2 preflight.py mac.npz laptop.npz --net init.nnue --anchors train.npy --batch 16384 --steps 16
torchrun --standalone --nproc-per-node=2 train_pair.py --net init.nnue --anchors train.npy --pairs mac.npz laptop.npz --out trial --batch 16384 --steps 16 --window 16
~~~

Each GPU runs an independent model. Rank zero uses the direct Q objective. Rank one adds a pair ranking loss. They share the inherited Titan initialization, including historical P14 influence. This comparison isolates the preference term. Repeat with a larger step count in the same directory to resume after verifying exported networks. Each arm keeps the latest optimizer state and one network per window. Budget scratch for both optimizer states, their temporary replacements, snapshots and inputs. Transfer and verify snapshots before pruning. No script provisions capacity or deploys a bot.

This is a rehearsal harness. The small collection will repeat quickly. Expand it before sustained training and tune replay frequency on held-out games. Measure end-to-end throughput, GPU memory, export/load and resume parity before projecting cost. Both H200s, Linux SIMD dispatch, end-to-end dual training and on-clock candidate strength remain unverified. Do not promote on prediction error.
