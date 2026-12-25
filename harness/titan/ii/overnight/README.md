# Dual H200 run, 25 December 2026

The original full-width EmbeddingBag gradient failed with a CUDA illegal access. Use fast.py and grouped2.py here. The 256-bank Triton transform was tested against independent full-width forward sums and gradients with dense and highly skewed bank populations. The paired objective is auxiliary. Its 18 examples are small enough to memorize. Keep evaluation games isolated.

Use a dedicated empty Linux training directory. Copy this directory's contents to its root, with the enclosing harness/titan tree available at harness/titan. Use Python 3.12, PyTorch 2.8 CUDA 12.8 with Triton, NumPy, chess 1.11.2 and a C++17 compiler. Run with assertions enabled. Provide the frozen parent as net-036.nnue, the two first-round training archives as mac.npz and laptop.npz, and the compiled Mach engine as titan2. The reader pins [Leela T91](https://huggingface.co/datasets/xushawn/t91-lgs) and [T80](https://huggingface.co/datasets/xushawn/test80-bt4-relabel) BT4 histfix measurements and rejects changed file hashes. Respect upstream dataset terms. The smoke fixture is external. The per-source audit runs directly on downloaded data.

~~~bash
export PYTHONPATH=.:harness/titan:harness/titan/ii OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TITAN_SOURCES="$PWD/sources"
bash data/build.sh
for stage in t91 bt4; do
    python -m data.ingest fetch "$stage"
    python -m data.ingest audit "$stage"
done
python check.py
python harness/titan/ii/expand.py net-036.nnue init.nnue
python verify2.py init.nnue
python -u feed.py >feed.log &
torchrun --standalone --nproc-per-node=2 campaign.py
~~~

Set TRAIN_END to a UTC Unix timestamp before the run. The job checks it at shard boundaries. Use a separate provider cutoff with recovery time. Keep the reader alive during training. Each rank consumes identical shuffled shards. Shards are discarded when both optimizer states are durably beyond them. Resume a failed trainer with the same command, directory, reader and inputs. A reader restart requires reconstructing its stream and cursor. Do not restart it blindly. Each export occupies 1.61 GB and each optimizer file about 9.7 GB. Allow space for temporary files and archive old exports with verified checksums.

The two ranks run independently. Both regress mover-relative Q, and rank one also compares played versus alternative child evaluations every 32 steps. No search labels from other engines enter this preference set. The final promotion criterion is a separate clock match. The same test openings across intermediate screens support paired development comparisons only.

The secondary worker script night.py uses decisions.py and the earlier selfplay/self1.py. Stage these alongside pack.py, expand.py, the arena and watchdog. Supply an unused opening book as nightbook.epd. The second collection restricts candidate decisions to positions with a plausible earlier evaluation and caps swing priority to reduce already-lost examples.

twins.py is a separate compression experiment with a distinct MCHTWIN2 layout. It requires a 2048-wide Mach build with 256 banks and matching header. Exact equivalence holds only for identical hidden twins before training. Test quantized projections independently.
