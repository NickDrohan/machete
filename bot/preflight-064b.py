"""Offline match smoke test. Requires python-chess.

    python bot/preflight-064b.py path/to/machete.exe

Add --lichess to check the separate profile and book locally with PyYAML.
"""

import argparse
import csv
import hashlib
from pathlib import Path

import chess
import chess.engine
import chess.polyglot


HERE = Path(__file__).resolve().parent
H = "df10ffa5b69ba19fa2ff5b7bc4de96260988564e0230352ffc8eac2569fa48a1"
MATES = {
    "8/8/5K1k/8/R7/8/8/8 w - - 99 84": "a4h4",
    "k1B5/n1K5/8/8/8/8/8/8 w - - 0 1": "c8b7",
    "k1B5/b1K5/8/8/8/8/8/8 w - - 0 1": "c8b7",
    "7k/5K1n/8/4N3/8/8/8/8 w - - 0 1": "e5g6",
}


def check(ok, message):
    if not ok:
        raise SystemExit(message)


def book_test():
    with (HERE / "machete-064b.tsv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    keys = set()
    kept = 0
    with chess.polyglot.open_reader(str(HERE / "machete-064b.bin")) as book:
        for row in rows:
            board = chess.Board()
            for move in row["moves"].split():
                board.push_uci(move)
            key = chess.polyglot.zobrist_hash(board)
            check(board.fen() == row["fen"] and key == int(row["key_hex"], 16)
                  and key not in keys and row["net_sha256"] == H, "Invalid prep record")
            keys.add(key)
            move = board.parse_uci(row["move"])
            stable = (int(row["depth"]) >= 8 and int(row["prior_depth"]) + 1 == int(row["depth"])
                      and row["move"] == row["pv_move"] == row["prior_move"])
            check(stable == bool(int(row["keep"])), "Incorrect stability decision")
            check([e.move for e in book.find_all(board)] == ([move] if stable else []),
                  "Book mismatch at " + board.fen())
            kept += int(stable)
        check(len(book) == kept and kept > 0, "Unexpected book entries")
    print("Book verified for {} of {} positions".format(kept, len(keys)))


def engine_test(exe, options):
    net = exe.with_name("machete.nnue")
    check(hashlib.sha256(net.read_bytes()).hexdigest() == H, "Wrong adjacent network")
    engine = chess.engine.SimpleEngine.popen_uci(str(exe), timeout=20)
    try:
        check(engine.id["name"] == "machete 0.6.4b", "Wrong UCI engine")
        check(Path(engine.options["EvalFile"].default or "").resolve() == net,
              "The engine did not load the adjacent network")
        if options:
            engine.configure(options)
        else:
            for name, expected in [("Threads", 1), ("Hash", 128), ("MoveOverhead", 20),
                                   ("Repertoire", 0), ("Ponder", False)]:
                check(engine.options[name].default == expected, "Unexpected UCI default for " + name)
        engine.ping()
        print(engine.id["name"], "loaded H with", options or "native UCI defaults")
        for fen, wanted in MATES.items():
            board = chess.Board(fen)
            result = engine.play(board, chess.engine.Limit(depth=4), game=object())
            check(result.move == board.parse_uci(wanted), "Missed mate at " + fen)
            board.push(result.move)
            check(board.is_checkmate(), "Expected a mate at " + fen)
        print("All four mate regressions passed")
        for base, inc in [(60, 0), (180, 2), (600, 5), (1800, 0), (0, 0)]:
            board = chess.Board()
            # Bound longer probes by depth. Bullet and zero use only the clock.
            limit = chess.engine.Limit(white_clock=base, black_clock=base,
                                       white_inc=inc, black_inc=inc,
                                       depth=12 if base > 60 else None)
            result = engine.play(board, limit, game=object(), info=chess.engine.INFO_BASIC)
            check(result.move in board.legal_moves, "Illegal clock response")
            print("{}+{} {} depth {} time {} s".format(
                base, inc, result.move, result.info.get("depth"), result.info.get("time")))
    finally:
        engine.quit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", type=Path)
    parser.add_argument("--lichess", action="store_true",
                        help="also check the optional book and use the bot profile's UCI settings")
    args = parser.parse_args()
    options = {}
    if args.lichess:
        import yaml
        cfg = yaml.safe_load((HERE / "competition-064b.yml").read_text(encoding="utf8"))
        options = cfg["engine"]["uci_options"]
        check("EvalFile" not in options, "Remove the EvalFile override")
        book_test()
    engine_test(args.engine.resolve(), options)
