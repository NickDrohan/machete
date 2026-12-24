#!/usr/bin/env python3
"""Serial, fixed-work Titan A/B. Requires python-chess on a Linux worker."""
import argparse
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import random
import re
import signal
from statistics import median
import struct
import subprocess
import sys
import tempfile
import time

import chess


# One root per material phase. The external book adds a second opening sample.
ROOTS = (
    chess.STARTING_FEN,
    "r2q1rk1/pp3ppp/2np4/2p1p3/2P1P3/2NP4/PP3PPP/R2Q1RK1 w - - 0 12",
    "3q1rk1/pp3ppp/3p4/2p1p3/2P1P3/3P4/PP3PPP/3Q1RK1 b - - 0 18",
    "3q2k1/pp3p1p/3p4/4p3/4P3/3P4/PP3P1P/3Q2K1 w - - 1 23",
    "r4rk1/pp3ppp/2np4/2p1p3/2P1P3/2NP4/PP3PPP/R4RK1 w - - 0 14",
    "5rk1/pp3ppp/3p4/4p3/4P3/3P4/PP3PPP/5RK1 w - - 0 23",
    "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
    "8/8/4k3/3p4/1P1P4/3K3r/8/1R6 w - - 0 42",
)
DEPTH = re.compile(r"info depth (\d+) score (cp|mate) (-?\d+) nodes (\d+) nps (\d+) tbhits (\d+) time (\d+) pv(?: (.*))?")
DIRECT = re.compile(r"info string directeval (\d+) (-?\d+)")
BAD = re.compile(r"fallback|hand-written|unavailable|could not|failed|illegal|error|classical", re.I)


def need(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def phase(b):
    n = len(b.piece_map())
    return sum(n < limit for limit in (28, 24, 19)) if b.queens else 4 + sum(n < limit for limit in (20, 14, 9))


def get_positions(args):
    roots = {f"phase-{i}": fen for i, fen in enumerate(ROOTS)}
    for i, fen in enumerate(ROOTS):
        b = chess.Board(fen)
        need(b.is_valid() and phase(b) == i and not b.is_game_over(), f"invalid phase-{i}: {fen}")
    if args.book:
        candidates = {}
        with args.book.open(encoding="utf-8-sig") as f:
            for num, line in enumerate(f, 1):
                if not line.strip() or line.lstrip().startswith(("#", ";")):
                    continue
                b = chess.Board(" ".join(line.split()[:4]) + " 0 1")
                need(b.is_valid() and not b.is_game_over(), f"invalid book root at {num}")
                fen = b.fen(en_passant="fen")
                if fen not in ROOTS:
                    candidates.setdefault(fen, num)
        n = min(len(candidates), args.book_count)
        need(n > 0, "empty book")
        for fen in random.Random(64128).sample(list(candidates), n):
            roots[f"book-{candidates[fen]}"] = fen
    return roots


def timeout(signum, frame):
    raise TimeoutError("UCI reply timeout")


class Engine:
    def __init__(self, path, args):
        self.path = path
        self.args = args
        self.proc = subprocess.Popen([str(path.resolve())], text=True, bufsize=1,
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT)

    def close(self):
        p = self.proc
        if p.poll() is None:
            try:
                p.stdin.write("quit\n")
                p.stdin.flush()
                p.wait(timeout=5)
            except (BrokenPipeError, subprocess.TimeoutExpired):
                p.kill()
                p.wait()
        p.stdin.close()
        p.stdout.close()

    def ask(self, cmd, end="readyok", *, negative=False):
        lines = []
        signal.alarm(self.args.timeout)
        try:
            self.proc.stdin.write(cmd + "\n")
            self.proc.stdin.flush()
            while True:
                raw = self.proc.stdout.readline()
                need(bool(raw), f"{self.path} EOF: {lines[-3:]}")
                line = raw.strip()
                if not negative and BAD.search(line):
                    raise RuntimeError(f"{self.path} unexpected message: {line}")
                lines.append(line)
                if line.startswith(end):
                    return lines
        finally:
            signal.alarm(0)

    def load(self):
        net = self.args.net
        reply = self.ask(f"setoption name EvalFile value {net}\nposition startpos\ndirecteval\nisready")
        label = "SSE2" if self.args.sse2 else "AVX2"
        need(f"info string network loaded from {net}, {label} accumulator" in reply, reply)
        return self.direct(reply, chess.Board())

    def setup(self, truncated):
        hello = self.ask("uci", "uciok")
        options = dict(Threads=1, Hash=self.args.hash_mb, Ponder="false", Contempt=0,
                       Repertoire=0, Variety=0, Avx2="false" if self.args.sse2 else "true")
        for key in (*options.keys(), "EvalFile"):
            need(any(row.startswith(f"option name {key} ") for row in hello), f"missing {key}")
        self.ask("\n".join(f"setoption name {k} value {v}" for k, v in options.items()) + "\nisready")
        start = self.load()
        reply = self.ask(f"setoption name EvalFile value {truncated}\nposition startpos\ndirecteval\nisready", negative=True)
        need(reply == [f"info string could not read {truncated}, keeping the hand-written evaluation",
                       "info string directeval unavailable", "readyok"], f"bad rejection: {reply}")
        # No search is requested with the bad net. Explicitly recover the intended file.
        need(self.load() == start, "reload changed startpos")
        return dict(options=options, start=start, rejected_truncated=True, recovered=True)

    @staticmethod
    def direct(lines, board):
        matches = [m for line in lines if (m := DIRECT.fullmatch(line))]
        need(len(matches) == 1, lines)
        phase_id, cp = map(int, matches[0].groups())
        need(phase_id == phase(board), f"wrong phase {phase_id} at {board.fen()}")
        return [phase_id, cp]

    def search(self, fen, limit):
        board = chess.Board(fen)
        position = "startpos" if fen == ROOTS[0] else "fen " + fen
        lines = self.ask(f"ucinewgame\nposition {position}\ndirecteval\nisready")
        direct = self.direct(lines, board)
        begin = time.perf_counter_ns()
        reply = self.ask(f"go nodes {limit}", "bestmove ")
        elapsed = time.perf_counter_ns() - begin
        depths, nps, millis = [], None, None
        for line in reply[:-1]:
            m = DEPTH.fullmatch(line)
            need(m, f"unexpected search line: {line}")
            d, unit, score, nodes, nps, tb, millis, pv = m.groups()
            depths.append([int(d), unit, int(score), int(nodes), int(tb), pv])
        need(depths, f"no completed depths: {reply}")
        moves = reply[-1].split()
        need(len(moves) == 2 or (len(moves) == 4 and moves[2] == "ponder"), moves)
        for move in moves[1::2]:
            need(chess.Move.from_uci(move) in board.legal_moves, f"illegal move: {reply[-1]}")
            board.push_uci(move)
        return dict(wall_ns=elapsed, last_complete_nps=int(nps), last_complete_ms=int(millis),
                    trace=dict(direct=direct, depths=depths, best=reply[-1]))


def summarize(pairs):
    totals = {}
    for row in pairs:
        pair = totals.setdefault(row["root"], [0, 0])
        for i, key in enumerate(("base", "fast")):
            pair[i] += row[key]["wall_ns"]
    values = list(totals.values())
    def speedup(sample):
        return sum(x[0] for x in sample) / sum(x[1] for x in sample)
    rng = random.Random(64128)
    boot = sorted(speedup(rng.choices(values, k=len(values))) for _ in range(5000))
    return dict(pairs=len(pairs), speedup=speedup(values),
                descriptive_95pct_root_bootstrap=[boot[124], boot[4874]],
                median_pair_speedup=median(p["base"]["wall_ns"]/p["fast"]["wall_ns"] for p in pairs),
                by_root={name: a/b for name, (a, b) in totals.items()})


def run(args, report):
    signal.signal(signal.SIGALRM, timeout)
    args.net = args.net.resolve(strict=True)
    with args.net.open("rb") as f:
        header = f.read(32)
    need(struct.unpack("<8s6I", header) == (b"MCHPHSE5", 98304, 2048, 255, 64, 150, 8), "wrong Titan header")
    paths = dict(base=args.base, fast=args.fast, net=args.net)
    if args.book:
        paths["book"] = args.book
    need(not args.base.samefile(args.fast), "two paths resolve to the same engine")
    if args.cpu is not None:
        os.sched_setaffinity(0, {args.cpu})
    roots = get_positions(args)
    report.update(cpu_affinity=sorted(os.sched_getaffinity(0)), positions=roots,
                  files={name: dict(path=str(path.resolve()), sha256=digest(path)) for name, path in paths.items()},
                  setup={}, pairs=[], warmup=[], command=sys.argv, nodes_requested=args.nodes, rounds=args.rounds)
    with ExitStack() as stack:
        truncated = Path(stack.enter_context(tempfile.TemporaryDirectory())) / "truncated.nnue"
        truncated.write_bytes(header)
        engines = {}
        for name in ("base", "fast"):
            e = engines[name] = Engine(paths[name], args)
            stack.callback(e.close)
            report["setup"][name] = e.setup(truncated)
        need(report["setup"]["base"] == report["setup"]["fast"], "reload mismatch")
        repeat = {}
        for r in range(-1, args.rounds):
            nodes = min(4096, args.nodes) if r < 0 else args.nodes
            for i, (label, fen) in enumerate(roots.items()):
                order = ("base", "fast") if ((r % 4 in (0, 3)) ^ bool(i % 2)) else ("fast", "base")
                row = dict(root=label, round=r, order=order)
                report["warmup" if r < 0 else "pairs"].append(row)
                for name in order:
                    row[name] = engines[name].search(fen, nodes)
                a, b = row["base"]["trace"], row["fast"]["trace"]
                need(a == b, f"search differs at {label} round {r}, see output")
                if r >= 0:
                    need(a == repeat.setdefault(label, a), f"nonrepeatable search at {label} round {r}")
                row["trace"] = a
                del row["base"]["trace"], row["fast"]["trace"]
            if r >= 0:
                print(f'round {r+1} cumulative wall speedup {summarize(report["pairs"])["speedup"]:.4f}x', flush=True)
    report["summary"] = summarize(report["pairs"])
    print(json.dumps(report["summary"], sort_keys=True), flush=True)
    report["pass"] = True


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("net", type=Path, nargs="?", default=Path("out/net-002.nnue"))
    ap.add_argument("--base", type=Path, default=Path("./titan"))
    ap.add_argument("--fast", type=Path, default=Path("./titan-fast"))
    ap.add_argument("--book", type=Path)
    ap.add_argument("--book-count", type=int, default=8)
    ap.add_argument("--cpu", type=int, help="pin this benchmark and both children to a single idle worker CPU")
    ap.add_argument("--sse2", action="store_true")
    ap.add_argument("--hash-mb", type=int, default=64)
    ap.add_argument("--nodes", type=int, default=100000)
    ap.add_argument("--rounds", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=90)
    ap.add_argument("--output", type=Path, default=Path("fast-comparison.json"))
    args = ap.parse_args()
    if min(args.rounds, args.nodes, args.timeout, args.hash_mb, args.book_count) < 1:
        ap.error("positive arguments required")
    report = {"pass": False}
    with args.output.open("x", encoding="utf8") as out:
        try:
            run(args, report)
        except BaseException as ex:
            report["error"] = repr(ex)
            raise
        finally:
            json.dump(report, out, indent=2)
            out.write("\n")


if __name__ == "__main__":
    main()
