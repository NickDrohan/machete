"""Replay the December 22 PGNs, check the pairings and report paired Elo.

From the extracted package run python release/0.6.4b/verify_games.py .
Requires python-chess. Pass one or more run IDs after the directory to
verify individual runs. Game order on disk depends on worker completion.
"""
import argparse
from collections import Counter
import math
from pathlib import Path
from statistics import mean, pvariance

import chess
import chess.pgn


RUNS = {"C22-Q": "qcor", "C22-Q15": "qcor", "C22-CF": "corrfix",
        "C22-T": "qfast", "C22-1000": "qfast", "C22-LT": "lean22", "C22-LEAN": "lean22"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def starts(path, size):
    fens = [chess.Board(line.strip()).fen() for line in path.read_text().splitlines()
            if line.strip() and not line.lstrip().startswith("#")]
    check(len(fens) == len(set(fens)) == size, f"wrong starting set in {path}")
    return fens


def elo(score):
    score = min(1 - 1e-9, max(1e-9, score))
    return 400 * math.log10(score / (1 - score))


def replay(path, name, fens, timed):
    scores = {}
    endings = Counter()
    with path.open(encoding="utf-8") as handle:
        while game := chess.pgn.read_game(handle):
            header = game.headers
            white = header["White"] == name
            key = (game.board().fen(), white)
            check(not game.errors and key not in scores, f"bad or repeated game at {key}")
            check({header["White"], header["Black"]} == {name, "m8f"}, f"wrong players at {key}")
            if timed:
                check(header.get("TimeControl") == "1+0.01", "wrong clock")
            board = game.end().board()
            result = header["Result"]
            outcome = board.outcome(claim_draw=True)
            if outcome is None:
                check(not timed and board.ply() >= 300 and result == "1/2-1/2",
                      f"unfinished game at {key}")
                endings["ply cap"] += 1
            else:
                check(result == outcome.result(), f"incorrect result at {key}")
                endings[outcome.termination.name] += 1
            points = {"1-0": 1, "1/2-1/2": 0.5, "0-1": 0}[result]
            scores[key] = points if white else 1 - points
    check(set(scores) == {(fen, side) for fen in fens for side in (False, True)},
          "missing color pair or unexpected start")
    pairs = [(scores[fen, False] + scores[fen, True]) / 2 for fen in fens]
    avg = mean(pairs)
    delta = 1.96 * math.sqrt(pvariance(pairs) / len(pairs))
    margin = (elo(avg + delta) - elo(avg - delta)) / 2
    result = Counter(scores.values())
    print(path.stem, "W/D/L", [result[k] for k in (1, 0.5, 0)], sum(scores.values()),
          "points, pair counts", [pairs.count(i / 4) for i in range(5)],
          f"Elo {elo(avg):+.2f} +/- {margin:.2f}", dict(endings), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    standard = starts(args.root / "harness/books/balanced_200.epd", 200)
    extra = starts(args.root / "release/0.6.4b/starts.epd", 1000)
    check({s.rsplit(" ", 2)[0] for s in standard}.isdisjoint(
        s.rsplit(" ", 2)[0] for s in extra), "overlapping starts")
    for job in args.ids or RUNS:
        replay(args.root / "data" / (job + ".pgn"), RUNS[job],
               extra if job in ("C22-1000", "C22-LEAN") else standard, job in ("C22-T", "C22-LT"))
