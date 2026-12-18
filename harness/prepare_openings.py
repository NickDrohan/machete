"""Build optional Polyglot prep using only Machete 0.6.4b and candidate H.

    python harness/prepare_openings.py ENGINE --workers 6 --nodes 2000000 --out prep.bin

Requires python-chess. The adjacent .tsv covers every search, including rejected
moves. Scores are from the side to move. Use the book only where rules allow it.
"""

import argparse
import csv
import hashlib
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path

import chess
import chess.engine
import chess.polyglot as polyglot


NAME = "machete 0.6.4b"
NET_SHA = "df10ffa5b69ba19fa2ff5b7bc4de96260988564e0230352ffc8eac2569fa48a1"
OPTIONS = {"Threads": 1, "Hash": 32, "Repertoire": 0, "Variety": 0, "Contempt": 0}

# Seeds specify positions to study. Only a searched move can enter the book.
REPLIES = {
    "e4": "e5 c5 e6 c6 d5 d6",
    "d4": "d5 Nf6 e6 f5 g6",
    "c4": "e5 c5 Nf6 e6",
    "Nf3": "d5 Nf6 c5",
}


def seeds():
    yield chess.Board()
    for first, replies in REPLIES.items():
        board = chess.Board()
        board.push_san(first)
        yield board
        for reply in replies.split():
            child = board.copy()
            child.push_san(reply)
            yield child


def search(engine, board, nodes):
    # A distinct game tells python-chess to send ucinewgame and wait for readyok.
    # Machete reports an exact PV only after an iteration finishes. The interrupted
    # next iteration consumes nodes that do not appear in the last info line.
    previous = last = None
    with engine.analysis(board, chess.engine.Limit(nodes=nodes), game=object()) as stream:
        for info in stream:
            if (info.get("pv") and "score" in info and "depth" in info
                    and not info.get("lowerbound") and not info.get("upperbound")):
                previous, last = last, info
        move = stream.wait().move
    if not move or not board.is_legal(move):
        raise ValueError("Illegal or missing bestmove at " + board.fen())
    last = last or {}
    previous = previous or {}
    depth = last.get("depth", 0)
    pv = last.get("pv", [None])[0]
    prior = previous.get("pv", [None])[0]
    keep = (depth >= 8 and previous.get("depth") == depth - 1 and prior == pv == move)
    return dict(move=move, keep=int(keep), depth=depth, pv_move=pv,
                prior_depth=previous.get("depth"), prior_move=prior,
                score_stm=str(last["score"].relative) if last else "",
                completed_nodes=last.get("nodes"), budget=nodes)


def generate(engines, nodes, plies):
    frontier = list(seeds())
    rows = {}
    with ThreadPoolExecutor(len(engines)) as pool:
        for step in range(plies):
            todo = {}
            for board in frontier:
                if not board.is_game_over():
                    key = polyglot.zobrist_hash(board)
                    if key not in rows:
                        todo.setdefault(key, board)
            if not todo:
                break
            # Each engine works on one batch at a time. Merge in seed order.
            def batch(engine, items):
                return {key: search(engine, board, nodes) for key, board in items}

            jobs = [pool.submit(batch, engine, list(todo.items())[i::len(engines)])
                    for i, engine in enumerate(engines)]
            results = {}
            for job in jobs:
                results.update(job.result())
            frontier = []
            for key, board in todo.items():
                row = results[key]
                rows[key] = (board, row)
                # Even a filtered recommendation may be played by the opponent.
                child = board.copy()
                child.push(row["move"])
                frontier.append(child)
            print("Round {}   {} positions searched".format(step + 1, len(rows)), flush=True)
    return rows


def encode(board, move):
    # Polyglot castles by capturing the friendly rook.
    dest = move.to_square
    if board.is_castling(move):
        dest = chess.square(7 if board.is_kingside_castling(move) else 0,
                            chess.square_rank(move.from_square))
    return dest | move.from_square << 6 | ((move.promotion or 1) - 1) << 12


def write(rows, out, engine_sha):
    records = []
    data = bytearray()
    for key, (board, row) in sorted(rows.items()):
        if row["keep"]:
            data.extend(polyglot.ENTRY_STRUCT.pack(key, encode(board, row["move"]), 1, 0))
        records.append(dict(key_hex=format(key, "016x"), fen=board.fen(),
                            moves=" ".join(m.uci() for m in board.move_stack),
                            **row, engine=NAME, engine_sha256=engine_sha, net_sha256=NET_SHA))
    out.parent.mkdir(parents=True, exist_ok=True)
    tsv = out.with_suffix(".tsv")
    with tempfile.TemporaryDirectory(dir=str(out.parent)) as tmp:
        binary, report = Path(tmp) / "prep.bin", Path(tmp) / "prep.tsv"
        with report.open("w", newline="", encoding="utf8") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0]), delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)
        binary.write_bytes(data)
        with polyglot.open_reader(str(binary)) as book:
            for board, row in rows.values():
                expected = [row["move"]] if row["keep"] else []
                if [entry.move for entry in book.find_all(board)] != expected:
                    raise ValueError("Polyglot validation failed at " + board.fen())
            count = len(book)
        report.replace(tsv)
        if not count:
            raise ValueError("No stable moves. See {} and increase --nodes.".format(tsv))
        binary.replace(out)
    print("{} of {} positions kept in {}. Search record in {}".format(count, len(rows), out, tsv))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("engine", type=Path)
    parser.add_argument("--net", type=Path, default=Path(__file__).resolve().parents[1] / "net/machete.nnue")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--nodes", type=int, default=2000000)
    parser.add_argument("--plies", type=int, default=4)
    parser.add_argument("--out", type=Path, default=Path("prep.bin"))
    args = parser.parse_args()
    if min(args.workers, args.nodes, args.plies) < 1 or args.out.suffix != ".bin":
        parser.error("Use positive counts and an output ending in .bin")
    # A private install makes the UCI default prove the exact file was loaded.
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        exe = Path(tmp).resolve() / ("machete.exe" if args.engine.suffix.lower() == ".exe" else "machete")
        net = exe.with_name("machete.nnue")
        shutil.copy2(args.net, net)
        if hashlib.sha256(net.read_bytes()).hexdigest() != NET_SHA:
            parser.error("Expected Machete's candidate H network")
        shutil.copy2(args.engine, exe)
        engines = []
        for _ in range(args.workers):
            engine = stack.enter_context(chess.engine.SimpleEngine.popen_uci(str(exe), timeout=120))
            stack.callback(engine.quit)
            if engine.id.get("name") != NAME or engine.options["EvalFile"].default != str(net):
                parser.error("Expected {} with candidate H loaded".format(NAME))
            engine.configure(OPTIONS)
            engines.append(engine)
        rows = generate(engines, args.nodes, args.plies)
        write(rows, args.out, hashlib.sha256(exe.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
