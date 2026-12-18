"""Compare UCI binaries at fixed depth, aborting on a different search trace.

Give each binary its own directory with the same adjacent machete.nnue.
Run via jobqueue on an idle machine, e.g. taskset -c 3 python harness/trace_speed.py
old/machete new/machete --sample 24 --seed 20270101 --rounds 3 --depth 12.
Requires python-chess and psutil. See release/0.6.4b/performance.md.
"""
import argparse
from contextlib import ExitStack
import hashlib
from pathlib import Path
import random
import statistics
import time

import chess
import chess.engine
import psutil

from speed_ab import FENS


def run(engine, process, positions, depth):
    trace = []
    cpu = sum(process.cpu_times()[:2])
    wall = time.perf_counter()
    for i, fen in enumerate(positions):
        tree = []
        with engine.analysis(chess.Board(fen), chess.engine.Limit(depth=depth),
                             game=object()) as analysis:
            for info in analysis:
                if "pv" in info:
                    tree.append((i, info["depth"], info["nodes"], str(info["score"]),
                                 [str(move) for move in info["pv"]]))
            move = analysis.wait().move
        if not tree or tree[-1][1] != depth or tree[-1][-1][0] != str(move):
            raise RuntimeError(f"incomplete search or inconsistent move on {fen}")
        trace.extend(tree)
    return sum(process.cpu_times()[:2]) - cpu, time.perf_counter() - wall, trace


def compare(args, resources):
    positions = FENS
    if args.sample:
        book = Path(__file__).parent / "books" / "balanced_200.epd"
        pool = [line.strip() for line in book.read_text().splitlines()
                if line.strip() and not line.startswith("#")]
        positions = random.Random(args.seed).sample(pool, args.sample)
    engines = []
    digests = set()
    for path in args.binaries:
        path = path.resolve()
        net = path.with_name("machete.nnue")
        digests.add(hashlib.sha256(net.read_bytes()).hexdigest())
        if len(digests) != 1:
            raise ValueError("network bytes differ")
        engine = chess.engine.SimpleEngine.popen_uci(str(path), timeout=90)
        resources.callback(engine.quit)
        default = engine.options["EvalFile"].default
        if not default or Path(default).resolve() != net:
            raise ValueError(f"check network next to {path}")
        engine.configure({"Threads": 1, "Hash": 32, "Repertoire": 0, "Avx2": args.avx2})
        engine.analyse(chess.Board(), chess.engine.Limit(depth=6), game=object())
        engines.append((engine, psutil.Process(engine.transport.get_pid())))
        print(len(engines), path.name, hashlib.sha256(path.read_bytes()).hexdigest())
    print("network", next(iter(digests)))
    times = [[] for _ in engines]
    ref = None
    for r in range(args.rounds):
        order = [(i + r) % len(engines) for i in range(len(engines))]
        for i in order + order[::-1]:
            cpu, elapsed, trace = run(*engines[i], positions, args.depth)
            if ref is None:
                ref = trace
                nodes = sum(t[2] for t in trace if t[1] == args.depth)
                print(len(trace), "iterations", nodes, "nodes",
                      hashlib.sha256(repr(trace).encode()).hexdigest())
            if trace != ref:
                first = next((a for a, b in zip(ref, trace) if a != b), None)
                raise RuntimeError(f"engine {i+1} diverged. Expected {first or 'same length'}")
            times[i].append((cpu, elapsed))
            print("round", r + 1, "engine", i + 1, f"{cpu:.3f} CPU {elapsed:.3f} wall", flush=True)
    for col, label in enumerate(("CPU", "wall")):
        for i, samples in enumerate(times):
            def paired(rows):
                return [a[col] + b[col] for a, b in zip(rows[::2], rows[1::2])]
            control, test = paired(times[0]), paired(samples)
            ratios = [a / b for a, b in zip(control, test)]
            print(label, "engine", i + 1, f"aggregate {sum(control)/sum(test):.4f}",
                  f"median {statistics.median(ratios):.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaries", nargs="+", type=Path)
    parser.add_argument("--rounds", type=int, default=4)
    parser.add_argument("--depth", type=int, default=13)
    parser.add_argument("--sample", type=int, default=0)
    parser.add_argument("--seed", type=int, default=1701)
    parser.add_argument("--avx2", action=argparse.BooleanOptionalAction, default=True)
    args = parser.parse_args()
    if len(args.binaries) < 2 or min(args.depth, args.rounds) < 1 or args.sample < 0:
        parser.error("provide two or more binaries, positive depth and rounds, and a nonnegative sample")
    with ExitStack() as stack:
        compare(args, stack)
