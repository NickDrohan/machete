"""Five independent Machete entrants. Update active output weights after each decision.

Use a fresh output directory. All seats start with exactly H. Every game
uses the same executable. Replaying saved plies yields the exact network
features for the positions that occurred on the board, excluding search
branches. No evaluation from any other engine enters the update.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import dataclass
import hashlib
import json
import logging
import os
from pathlib import Path
import random
import shutil
import sys

import chess
import chess.engine
import chess.pgn
import numpy as np

os.environ["MACHETE_LAYERS"] = "phase3"
os.environ["MACHETE_PIECE_ROLES"] = "0"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nnue"))
import reference as ref

H = "df10ffa5b69ba19fa2ff5b7bc4de96260988564e0230352ffc8eac2569fa48a1"
RATES = {"Frozen": 0, "Pulse1": 1, "Pulse2": 2, "Pulse4": 4, "Pulse8": 8}
CAP = 16


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def rounds(book, cycles, seed):
    """One bye per round. Two independent games can run concurrently."""
    rng = random.Random(seed)
    deck = list(book)
    rng.shuffle(deck)
    for cycle in range(cycles):
        ring = list(RATES) + [None]
        rng.shuffle(ring)
        legs = []
        for turn in range(5):
            matches = []
            for a, b in zip(ring[:3], ring[::-1][:3]):
                if a and b:
                    if rng.randrange(2):
                        a, b = b, a
                    matches.append((a, b, deck.pop()))
            legs.append(matches)
            ring = [ring[0], ring[-1]] + ring[1:-1]
        yield from legs
        for pairs in legs:
            yield [(b, a, fen) for a, b, fen in pairs]


def opening_set(path):
    book = []
    seen = set()
    for line in path.read_text().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        board = chess.Board(line.strip())
        key = " ".join(board.fen().split()[:4])
        if key in seen or not board.is_valid() or board.is_game_over(claim_draw=True):
            continue
        # Every participant must have at least one played decision to credit.
        if any(board.gives_check(m) and mate_in_one(board, m) for m in board.legal_moves):
            continue
        seen.add(key)
        book.append(board.fen())
    return book


def mate_in_one(board, move):
    board.push(move)
    try:
        return board.is_checkmate()
    finally:
        board.pop()


def activation(net, positions):
    """Mean derivative of the unrounded centipawn output for our turns."""
    total = np.zeros_like(net["output_weights"], dtype=np.int64)
    require(positions, "no positions for a decisive game")
    for pieces, stm in positions:
        a = ref.accumulate(net, pieces)
        hidden = (np.clip(a[[stm, stm ^ 1]], 0, ref.QA) ** 2) >> 8
        total[ref.bucket(len(pieces))] += hidden.ravel()
    return total.astype(float) * (net["scale"] / (ref.QA ** 2 * len(positions)))


def step(w, original, trace, sign, rate, rng):
    """A positive update for our win, a negative one for our loss.

    Scale by activation energy, so a long game need not overwhelm a
    short one. Systematic stochastic rounding gives every active weight
    its fractional chance to move. Never round an entire decision away.
    """
    room = np.minimum(2, CAP - sign * (w - original))
    eligible = np.flatnonzero((trace > 0) & (room > 0))
    require(len(eligible), "no active output with room")
    x = trace.ravel()[eligible]
    expected = np.minimum(room.ravel()[eligible], rate * x / np.dot(x, x))
    cumulative = np.cumsum(expected)
    rounded = np.diff(np.floor(cumulative + rng.random()), prepend=0).astype(np.int32)
    if not rounded.any():
        rounded[int(x.argmax())] = 1
    delta = np.zeros_like(w)
    delta.ravel()[eligible] = sign * rounded
    new = w + delta
    require(np.abs(new - original).max() <= CAP, "weight drift")
    require(np.abs(new).max() < 32768 and
            np.abs(new.astype(np.int64)).sum(axis=1).max() * 254 < 2**31,
            "unsafe accumulator range")
    shift = float((trace * delta).sum())
    require(sign * shift > 0, "wrong reinforcement direction")
    return new, delta, shift


class CheckedUci(chess.engine.UciProtocol):
    """The engine can acknowledge readyok after falling back to classical."""
    loaded = None

    def line_received(self, line):
        if line.startswith(("info string network loaded", "info string could not read")):
            self.loaded = line


@dataclass
class Seat:
    name: str
    folder: Path
    engine: chess.engine.SimpleEngine
    weights: np.ndarray
    version: int = 0
    wins: int = 0
    losses: int = 0
    draws: int = 0

    def load(self, blob):
        self.path = self.folder / ("machete.nnue" if not RATES[self.name]
                                   else f"active-{self.version % 2}.nnue")
        self.path.write_bytes(blob)
        self.sha = digest(blob)
        self.engine.configure({"EvalFile": str(self.path)})
        self.engine.ping()
        require((self.engine.protocol.loaded or "").startswith(
            f"info string network loaded from {self.path}, "), "failed network load")
        self.verify()

    def verify(self):
        require(digest(self.path.read_bytes()) == self.sha, f"{self.name} file changed")
        if self.name == "Frozen":
            require(self.sha == H and self.version == 0, "control drift")

    def result(self, outcome, positions, net, base, rng):
        self.wins += int(outcome == 1)
        self.losses += int(outcome == -1)
        self.draws += int(outcome == 0)
        if not outcome or not RATES[self.name]:
            return [], 0.0
        trace = activation(net, positions)
        self.weights, delta, shift = step(self.weights, net["output_weights"], trace,
                                          outcome, RATES[self.name], rng)
        self.version += 1
        end = len(base) - 4 * ref.BUCKETS
        raw = self.weights.astype("<i2").tobytes()
        self.load(base[:end - len(raw)] + raw + base[end:])
        return [[int(i), int(delta.flat[i])] for i in np.flatnonzero(delta)], shift

    def summary(self):
        return dict(wins=self.wins, draws=self.draws, losses=self.losses,
                    points=self.wins + self.draws / 2, updates=self.version, sha=self.sha)


def play(number, white, black, fen, nodes):
    board = chess.Board(fen)
    seats = {chess.WHITE: white, chess.BLACK: black}
    turns = {white.name: [], black.name: []}
    token = object()
    pre = {}
    for seat in seats.values():
        seat.verify()
        pre[seat.name] = seat.sha
    limit = chess.engine.Limit(nodes=nodes)
    while not board.is_game_over(claim_draw=True):
        seat = seats[board.turn]
        turns[seat.name].append((ref.pieces_of(board), 0 if board.turn else 1))
        move = seat.engine.play(board, limit, game=token, ponder=False).move
        require(move in board.legal_moves, f"illegal move in game {number}")
        board.push(move)
    outcome = board.outcome(claim_draw=True)
    pgn = chess.pgn.Game.from_board(board)
    pgn.headers.update(Event="Machete online league", Round=str(number), White=white.name,
                       Black=black.name, Result=outcome.result(), Termination="normal",
                       Ending=outcome.termination.name, Nodes=str(nodes),
                       WhiteNet=pre[white.name], BlackNet=pre[black.name])
    row = dict(game=number, white=white.name, black=black.name, result=outcome.result(),
               pre=pre, nodes=nodes, plies=len(board.move_stack), delta={}, post={},
               shift_cp={}, version={}, ending=outcome.termination.name)
    return row, turns, str(pgn)


def run(args):
    # python-chess flags every extra UCI acknowledgement as unexpected.
    # CheckedUci validates these replies explicitly, including the path.
    logging.getLogger("chess.engine").addFilter(
        lambda r: "Unexpected engine output: 'info string network loaded from " not in r.getMessage())
    base = args.net.read_bytes()
    require(digest(base) == H, "expected competition network H")
    net = ref.load(args.net)
    book = opening_set(args.book)
    require(0 < args.cycles <= len(book) // 10 and args.nodes > 0, "insufficient openings or invalid limit")
    root = args.out.resolve()
    root.mkdir(parents=True, exist_ok=False)
    spec = dict(engine=digest(args.engine.read_bytes()), H=H, nodes=args.nodes,
                seed=args.seed, cycles=args.cycles, rates=RATES, cap=CAP,
                book=digest(args.book.read_bytes()), openings=len(book))
    (root / "config.json").write_text(json.dumps(spec, indent=2))
    seats = {}
    with ExitStack() as stack:
        for name in RATES:
            folder = root / name
            folder.mkdir()
            e = chess.engine.SimpleEngine.popen(CheckedUci, str(args.engine.resolve()), timeout=60)
            stack.callback(e.quit)
            require(e.id["name"] == "machete 0.6.4b", "wrong executable")
            e.configure({"Threads": 1, "Hash": 32, "Repertoire": 0, "Variety": 0})
            seat = Seat(name, folder, e, net["output_weights"].copy())
            seat.load(base)
            seats[name] = seat
        pgn = stack.enter_context((root / "league.pgn").open("w", encoding="utf-8"))
        log = stack.enter_context((root / "steps.jsonl").open("w", encoding="utf-8"))
        pool = stack.enter_context(ThreadPoolExecutor(max_workers=2))
        count = 0
        for pairs in rounds(book, args.cycles, args.seed):
            require(len({name for a, b, _ in pairs for name in (a, b)}) == 4, "seat collision")
            pending = [pool.submit(play, count + i + 1, seats[a], seats[b], fen, args.nodes)
                       for i, (a, b, fen) in enumerate(pairs)]
            for future in pending:
                row, turns, game = future.result()
                count += 1
                sign = {"1-0": 1, "0-1": -1, "1/2-1/2": 0}[row["result"]]
                for name, reward in [(row["white"], sign), (row["black"], -sign)]:
                    seat = seats[name]
                    rng = random.Random(f"{args.seed}-{count}-{name}")
                    delta, shift = seat.result(reward, turns[name], net, base, rng)
                    row["post"][name] = seat.sha
                    row["version"][name] = seat.version
                    row["delta"][name] = delta
                    row["shift_cp"][name] = shift
                print(game, end="\n\n", file=pgn, flush=True)
                print(json.dumps(row, separators=(",", ":")), file=log, flush=True)
            if count % 20 == 0:
                stats = {k: v.summary() for k, v in seats.items()}
                (root / "scores.json").write_text(json.dumps(stats, indent=2))
                print(count, {k: v["points"] for k, v in stats.items()},
                      "updates", sum(s.version for s in seats.values()), flush=True)
        for seat in seats.values():
            seat.verify()
            if RATES[seat.name]:
                shutil.copyfile(seat.path, seat.folder / "machete.nnue")
                require(digest((seat.folder / "machete.nnue").read_bytes()) == seat.sha, "copy failed")
    require(digest(args.net.read_bytes()) == H, "source file changed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("engine", "net", "book", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--cycles", type=int, default=20)
    parser.add_argument("--nodes", type=int, default=3000)
    parser.add_argument("--seed", type=int, default=20261222)
    run(parser.parse_args())
