"""Audit a completed five-player Machete league from PGN and signed deltas.

    python harness/rl/verify_online.py RUN_DIR [--activations] [--after GAME --export NEW_DIR]

The optional pass replays each decisive game through the independent NumPy
network. The fixed-node budget is checked as recorded, not inferred from moves.
"""

import argparse
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

import chess
import chess.pgn
import numpy as np

os.environ.update(MACHETE_LAYERS="phase3", MACHETE_PIECE_ROLES="0", MACHETE_KING_ZONES="8")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nnue"))
import reference as ref

NAMES = ("Frozen", "Pulse1", "Pulse2", "Pulse4", "Pulse8")
H = "df10ffa5b69ba19fa2ff5b7bc4de96260988564e0230352ffc8eac2569fa48a1"
# Format 5 stores little-endian i16 output weights after the input rows and bias.
OFFSET = 32 + (3 * 768 + 1) * 1024 * 2
WIDTH = 2 * 1024
SIZE = 8 * WIDTH


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def weights(data):
    return np.frombuffer(data, dtype="<i2", count=SIZE, offset=OFFSET)


def replay(game, result, net):
    board = game.board()
    require(type(board) is chess.Board and not board.chess960 and board.is_valid(), "invalid opening")
    start = board.fen(en_passant="fen")
    active = None
    if net is not None and result != "1/2-1/2":
        active = np.zeros((2, 8, WIDTH), dtype=bool)
    for ply, move in enumerate(game.mainline_moves(), 1):
        require(not board.is_game_over(claim_draw=True) and board.is_legal(move), f"illegal or extra ply {ply}")
        if active is not None:
            # Only the player's positions immediately before their own moves.
            stm = ref.WHITE if board.turn == chess.WHITE else ref.BLACK
            pieces = ref.pieces_of(board)
            acc = ref.accumulate(net, pieces)[[stm, stm ^ 1]].astype(np.int64)
            x = (np.clip(acc, 0, 255) ** 2) >> 8
            active[stm, ref.bucket(len(pieces))] |= x.ravel() > 0
        board.push(move)
    outcome = board.outcome(claim_draw=True)
    require(board.move_stack and outcome and outcome.result() == result, "unearned or incorrect result")
    return start, active, outcome.termination.name, len(board.move_stack)


def patch(data, initial, changes, sign, active):
    require(isinstance(changes, list), "expected delta list")
    require(bool(changes) == bool(sign), "missing update or forbidden change to Frozen/draw")
    table = weights(data)
    seen = set()
    for change in changes:
        require(isinstance(change, list) and len(change) == 2, "malformed delta")
        i, delta = change
        require(type(i) is int and 0 <= i < SIZE and i not in seen, f"invalid or repeated index {i}")
        seen.add(i)
        require(type(delta) is int and sign * delta > 0, f"wrong update sign at {i}")
        if active is not None:
            require(active[i], f"inactive weight {i}")
        value = int(table[i]) + delta
        require(abs(value - int(initial[i])) <= 16, f"drift exceeds 16 at {i}")
        table[i] = value


def audit(root, activations, after=None, export=None):
    require((after is None) == (export is None), "use --after and --export together")
    paths = {name: root / name / "machete.nnue" for name in NAMES}
    seed = paths["Frozen"].read_bytes()
    require(digest(seed) == H, "Frozen differs from candidate H")
    net = ref.load(paths["Frozen"]) if activations else None
    initial = weights(seed)
    data = {name: bytearray(seed) for name in NAMES}
    snapshot = dict.fromkeys(NAMES, seed) if after == 0 else None
    heads = dict.fromkeys(NAMES, H)
    games = {}
    with (root / "league.pgn").open(encoding="utf-8-sig") as pgn:
        while (game := chess.pgn.read_game(pgn)) is not None:
            n = int(game.headers["Round"])
            require(not game.errors and n not in games, f"invalid or duplicate PGN round {n}")
            games[n] = game
    require(games and len(games) % 20 == 0, "expected complete 20-game cycles")
    totals = {name: Counter() for name in NAMES}
    versions = Counter()
    endings = Counter()
    budget = None
    pairs = {}
    with (root / "steps.jsonl").open(encoding="utf-8") as log:
        for n, line in enumerate(log, 1):
            try:
                row = json.loads(line)
                require(type(row["game"]) is int and row["game"] == n, "nonconsecutive step")
                game = games.pop(n)
                hdr = game.headers
                players = row["white"], row["black"]
                result = row["result"]
                require(players == (hdr["White"], hdr["Black"]) and result == hdr["Result"], "PGN mismatch")
                pair = frozenset(players)
                require(len(pair) == 2 and pair.issubset(NAMES), "invalid pairing")
                for field in ("pre", "post", "delta"):
                    require(isinstance(row[field], dict) and set(row[field]) == pair, f"wrong {field} keys")
                if budget is None:
                    budget = row["nodes"]
                require(type(row["nodes"]) is int and row["nodes"] == budget > 0, "unequal node budget")
                start, active, reason, plies = replay(game, result, net)
                require(row.get("plies", plies) == plies and row.get("ending", reason) == reason,
                        "wrong move count or ending")
                expected = dict(Ending=reason, Nodes=str(budget), WhiteNet=heads[players[0]],
                                BlackNet=heads[players[1]])
                for field, value in expected.items():
                    require(hdr.get(field, value) == value, f"wrong PGN {field}")
                endings[reason] += 1
                if (n - 1) % 20 < 10:
                    require(pair not in pairs, "duplicate pairing in first half")
                    pairs[pair] = (players[::-1], start)
                else:
                    require(pairs.pop(pair, None) == (players, start), "missing colour or opening reversal")
                white = {"1-0": 1, "0-1": -1, "1/2-1/2": 0}[result]
                for side, name in enumerate(players):
                    score = white if side == 0 else -white
                    totals[name][score] += 1
                    require(row["pre"][name] == heads[name], f"{name} wrong pre hash")
                    sign = 0 if name == "Frozen" else score
                    mask = active[side].ravel() if active is not None else None
                    patch(data[name], initial, row["delta"][name], sign, mask)
                    if sign:
                        versions[name] += 1
                        heads[name] = digest(data[name])
                    if "version" in row:
                        require(row["version"][name] == versions[name], f"{name} version mismatch")
                    require(row["post"][name] == heads[name], f"{name} wrong post hash")
                if n == after:
                    snapshot = {name: bytes(raw) for name, raw in data.items()}
            except (ValueError, KeyError, TypeError) as error:
                raise ValueError(f"Game {n}: {error}") from error
    require(not games and not pairs, "missing steps or unfinished cycle")
    count = sum(endings.values())
    if (root / "config.json").exists():
        spec = json.loads((root / "config.json").read_text())
        require(spec["nodes"] == budget and spec["cycles"] * 20 == count and
                spec["H"] == H and spec["cap"] == 16, "configuration mismatch")
    scores = {}
    for name, c in totals.items():
        require(paths[name].read_bytes() == data[name], f"{name} final network mismatch")
        scores[name] = dict(wins=c[1], draws=c[0], losses=c[-1], points=c[1] + c[0] / 2,
                            updates=versions[name], sha=heads[name])
    if (root / "scores.json").exists():
        require(json.loads((root / "scores.json").read_text()) == scores, "standings mismatch")
    if export is not None:
        require(snapshot is not None, "requested game outside the log")
        export.mkdir(parents=True, exist_ok=False)
        for name, blob in snapshot.items():
            (export / name).mkdir()
            (export / name / "machete.nnue").write_bytes(blob)
    print(f"Verified {count} games at {budget} nodes, activations={activations}")
    print(dict(endings))
    print("Player\tW\tD\tL\tPoints\tScore")
    for name, c in sorted(totals.items(), key=lambda item: item[1][-1] - item[1][1]):
        points = c[1] + c[0] / 2
        print(f"{name}\t{c[1]}\t{c[0]}\t{c[-1]}\t{points:.1f}\t{100*points/sum(c.values()):.2f}%")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--activations", action="store_true")
    parser.add_argument("--after", type=int, help="snapshot after this many games in log order")
    parser.add_argument("--export", type=Path, help="write five networks to a fresh directory")
    args = parser.parse_args()
    audit(args.run_dir, args.activations, args.after, args.export)
