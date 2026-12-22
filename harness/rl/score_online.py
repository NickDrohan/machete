"""Score the learning league and independently replay the frozen rematches.

Run after verify_online.py. The first argument names the run directory
containing the PGNs, networks, scores and steps. Pass one or more learner
names to check just those rematches. Redirect stdout to save the JSON.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import mean, variance

import chess
import chess.pgn

from verify_online import NAMES, require, weights


def pos(board):
    return board.fen().rsplit(" ", 2)[0]


def book_keys(source):
    return [pos(chess.Board(s.strip())) for s in source.read_text().splitlines()
            if s.strip() and not s.lstrip().startswith("#")]


def league(root, opening_keys, reserved):
    with (root / "league.pgn").open() as pgn:
        played = Counter(pos(h.board()) for h in iter(lambda: chess.pgn.read_headers(pgn), None))
    require(set(played.values()) == {2} and set(played) <= set(opening_keys), "bad training starts")
    require(set(played).isdisjoint(reserved), "reused training start in deeper test")
    stats = json.loads((root / "scores.json").read_text())
    require(set(stats) == set(NAMES), "bad participants")
    shifts = {n: [] for n in stats}
    progress = {n: [] for n in stats}
    cross = {n: Counter() for n in stats}
    with (root / "steps.jsonl").open() as file:
        for line in file:
            row = json.loads(line)
            w, b = row["white"], row["black"]
            score = {"1-0": 1, "0-1": 0, "1/2-1/2": 0.5}[row["result"]]
            cross[w][b] += score
            cross[b][w] += 1 - score
            for name, cp in row["shift_cp"].items():
                if cp:
                    shifts[name].append(abs(cp))
            if row["game"] % 20 == 0:
                for n in stats:
                    progress[n].append(sum(cross[n].values()))
    base = weights((root / "Frozen/machete.nnue").read_bytes())
    for n, s in stats.items():
        data = (root / n / "machete.nnue").read_bytes()
        require(sha256(data).hexdigest() == s["sha"], f"wrong network for {n}")
        require(s["updates"] == len(shifts[n]) and s["points"] == progress[n][-1],
                f"bad totals for {n}")
        diff = weights(data).astype(int) - base
        s.update(changed=int((diff != 0).sum()), max_drift=int(abs(diff).max()),
                 mean_abs_shift=round(mean(shifts[n]), 4) if shifts[n] else 0,
                 vs=cross[n], cycles=progress[n])
    return stats


def elo(score):
    score = min(1 - 1e-9, max(1e-9, score))
    return round(400 * math.log10(score / (1 - score)), 2)


def replay(path, name, fens):
    scores = {}
    endings = Counter()
    with path.open(encoding="utf-8") as handle:
        while game := chess.pgn.read_game(handle):
            header = game.headers
            white = header["White"] == name
            key = (game.board().fen(), white)
            require(not game.errors and key not in scores, f"bad or repeated game at {key}")
            require({header["White"], header["Black"]} == {name, "Frozen"}, f"wrong players at {key}")
            board = game.end().board()
            result = header["Result"]
            outcome = board.outcome(claim_draw=True)
            if outcome is None:
                require(header.get("Termination") == "ply cap" and board.ply() == 300
                        and result == "1/2-1/2",
                        f"unfinished game at {key}")
                endings["ply cap"] += 1
            else:
                require(result == outcome.result(), f"incorrect result at {key}")
                endings[outcome.termination.name] += 1
            points = {"1-0": 1, "1/2-1/2": 0.5, "0-1": 0}[result]
            scores[key] = points if white else 1 - points
    require(set(scores) == {(fen, side) for fen in fens for side in (False, True)},
            "missing color pair or unexpected start")
    pairs = [(scores[fen, False] + scores[fen, True]) / 2 for fen in fens]
    avg = mean(pairs)
    delta = 1.96 * math.sqrt(variance(pairs) / len(pairs))
    result = Counter(scores.values())
    return dict(wins=result[1], draws=result[0.5], losses=result[0], points=sum(scores.values()),
                pairs=[pairs.count(i / 4) for i in range(5)], elo=elo(avg),
                interval95=[elo(avg - delta), elo(avg + delta)], endings=endings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--deep", action="store_true", help="also audit the two deeper rematches")
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    train = repo / "release/0.6.4b/online/starts.epd"
    spec = json.loads((args.root / "config.json").read_text())
    require(sha256(train.read_bytes()).hexdigest() == spec["book"], "training book hash differs")
    starts = book_keys(train)
    test = repo / "harness/books/balanced_200.epd"
    keys = book_keys(test)
    require(len(set(keys)) == len(keys) == 200 and set(keys).isdisjoint(starts),
            "repeated or overlapping validation starts")
    fens = [chess.Board(s.strip()).fen() for s in test.read_text().splitlines()
            if s.strip() and not s.lstrip().startswith("#")]
    extra = train.with_name("next200.epd")
    reserved = set(book_keys(extra)) if args.deep else set()
    if args.deep:
        require(len(reserved) == 200 and reserved <= set(starts), "wrong deeper opening pool")
    report = dict(league=league(args.root, starts, reserved), validation={})
    for n in args.names or NAMES[1:]:
        require(n in NAMES[1:], "unknown learner")
        report["validation"][n] = replay(args.root / "validation" / (n + ".pgn"), n, fens)
    if args.deep:
        fens = [chess.Board(s.strip()).fen() for s in extra.read_text().splitlines() if s.strip()]
        require(len(fens) == 200, "wrong number of deeper starts")
        report["deep"] = {n: replay(args.root / "deep" / (n + ".pgn"), n, fens)
                          for n in ("Pulse1", "Pulse2")}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
