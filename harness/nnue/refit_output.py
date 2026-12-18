"""Small CPU experiment on the output layer of Machete H.

python refit.py H.nnue train.bin holdout.bin candidate.nnue
The input chunks must come from different self-play games. Keep the untouched
match network in a separate folder. Run with the repository's reference.py.
"""
import argparse
import hashlib
import os
from pathlib import Path

import numpy as np

os.environ["MACHETE_LAYERS"] = "phase3"
import reference as ref

H = "df10ffa5b69ba19fa2ff5b7bc4de96260988564e0230352ffc8eac2569fa48a1"


def extract(path, net, seen):
    """Deduplicate equivalent network inputs, including across chunks."""
    if path.stat().st_size % ref.RECORD.itemsize:
        raise ValueError("Truncated self-play record")
    rows = np.fromfile(path, dtype=ref.RECORD)
    if not len(rows) or rows["count"].max() > 32 or rows["count"].min() < 2:
        raise ValueError("Bad self-play data")
    features = np.empty((len(rows), 2 * net["hidden"]), np.uint8)
    matrix = np.pad(net["feature_weights"], ((0, 1), (0, 0)))
    keep = np.zeros(len(rows), bool)
    for start in range(0, len(rows), 128):
        idx = slice(start, start + 128)
        halves = ref.feature_indices(rows[idx])
        keys = np.hstack([np.sort(x, axis=1) for x in halves]).astype("<u2")
        for i, row in enumerate(keys):
            key = row.tobytes()
            if key not in seen:
                keep[start + i] = True
                seen.add(key)
        for j, half in enumerate(halves):
            acc = matrix[half].sum(axis=1, dtype=np.int32) + net["feature_bias"]
            x = np.clip(acc, 0, ref.QA)
            features[idx, j*1024:(j+1)*1024] = (x*x) >> 8
    print(path.name, len(rows), "rows,", keep.sum(), "distinct inputs retained", flush=True)
    if not keep.any():
        raise ValueError("No independent inputs")
    bucket = (rows["count"].astype(int) - 2) // 4
    return features[keep], bucket[keep], rows["score"][keep].astype(float)


def evaluate(x, w, bias):
    raw = (x.astype(np.int32) @ w).astype(np.int64) * 256 + int(bias)
    return np.trunc(raw * 150 / (ref.QA**2 * ref.QO))


def fit(net, data):
    features, groups, labels = data
    w = net["output_weights"].copy()
    b = np.array(net["output_bias"], np.int64)
    for k in range(8):
        rows = (groups == k) & (np.abs(labels) <= 500)
        x = features[rows]
        diff = labels[rows] - evaluate(x, w[k], b[k])
        usable = np.abs(diff) <= 180
        n = int(usable.sum())
        if n < 6000:
            print("freeze", k, n)
            continue
        x = x[usable].astype(float) * (150 / ref.QA**2)
        y = np.clip(diff[usable], -60, 60)
        mean = x.mean(axis=0)
        x -= mean
        gram = x.T @ x
        gram.flat[::len(gram)+1] += 0.03 * n
        delta = np.linalg.solve(gram, x.T @ (y - y.mean()))
        # A small step in integer weight space. Correct the intercept after
        # rounding and cap the training RMS change to four centipawns.
        for alpha in (1., .75, .5, .25, 0.):
            step = np.rint(np.clip(delta * alpha, -3, 3)).astype(np.int32)
            drift = np.clip(y.mean() * alpha, -2, 2)
            rms = float(np.sqrt(np.mean((x @ step + drift)**2)))
            if rms <= 4:
                break
        w[k] += step
        b[k] += round((drift - mean @ step) * ref.QA**2 * ref.QO / 150)
        print("bucket", k, "n", n, "weights", np.count_nonzero(step), "RMS cp", round(rms, 3))
    if (np.abs(w).max() >= 32768 or np.abs(b).max() >= 2**31 or
            np.abs(w).sum(axis=1).max() * 254 >= 2**31):
        raise ValueError("Output range exceeded")
    return w, b


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "train", "holdout", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.out.exists() or hashlib.sha256(args.base.read_bytes()).hexdigest() != H:
        parser.error("Use H and a fresh output path")
    net = ref.load(args.base)
    seen = set()
    w, b = fit(net, extract(args.train, net, seen))
    ref.set_scale(net["scale"])
    ref.save_screlu(args.out, net["feature_weights"], net["feature_bias"], w, b)
    new = ref.load(args.out)
    x, buckets, target = extract(args.holdout, net, seen)
    old_cp, new_cp = np.empty_like(target), np.empty_like(target)
    for k in range(8):
        idx = buckets == k
        for out, model in [(old_cp, net), (new_cp, new)]:
            out[idx] = evaluate(x[idx], model["output_weights"][k], model["output_bias"][k])
    def sigmoid(cp):
        return 1 / (1 + np.exp(-cp / net["scale"]))
    for name, pred in [("H", old_cp), ("refit", new_cp)]:
        print(name, "holdout MSE", np.mean((sigmoid(pred)-sigmoid(target))**2),
              "MAE cp", np.mean(np.abs(pred-target)))
    print("RMS change cp", np.sqrt(np.mean((old_cp-new_cp)**2)))
    print("Changed weights", np.count_nonzero(w != net["output_weights"]))
    print("SHA-256", hashlib.sha256(args.out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
