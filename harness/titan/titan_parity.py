"""Independent Titan integer and UCI verifier. Run only on an isolated Linux worker.

python verify/titan_parity.py titan.nnue --validation val.npy --engine ./titan \
    --audit data_audit/t91.jsonl data_audit/bt4.jsonl --output parity.json

The synthetic positions exercise routing and make/unmake paths only. No test
positions are added to training. The held sample and replay files are separate.
"""
import argparse
import hashlib
import json
import os
import signal
import struct
import subprocess
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
import chess
import numpy as np

PHASES, KINGS = 8, 16
ROWS = PHASES * KINGS * 768
DIRECT, EDGE = "info string directeval ", "info string directedge "
BAD = ("fallback", "classical evaluation", "invalid fen", "illegal move", "unavailable",
       "could not read", "unknown option", "unknown command", "failed to load")
START = "startpos"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load_net(path, width):
    with path.open("rb") as f:
        header = struct.unpack("<8s6I", f.read(32))
    require(header == (b"MCHPHSE5", ROWS, width, 255, 64, 150, 8), f"{path} header {header}")
    size = 64 + (ROWS + 17) * width * 2
    require(path.stat().st_size == size, f"Incorrect size, expected {size} for {path}")
    w = np.memmap(path, "<i2", "r", offset=32, shape=(ROWS + 17, width))
    fw, fb, ow = w[:ROWS], w[ROWS].astype("i4"), w[ROWS + 1:].reshape(8, 2 * width).astype("i4")
    ob = np.memmap(path, "<i4", "r", offset=size-32, shape=(8,)).astype("i8")
    # Conservative bounds for i16 accumulators and i32 partial SIMD dot products.
    max_abs = max(abs(int(fw.min())), abs(int(fw.max())))
    bound16 = max_abs * 32 + int(np.abs(fb).max())
    bound32 = int(np.abs(ow).sum(1, dtype=np.int64).max()) * 254
    require(bound16 < 32768 and bound32 < 2**31, f"Unproven integer bounds {bound16} {bound32}")
    return (fw, fb, ow, ob), dict(bytes=size, width=width, magic="MCHPHSE5", rows=ROWS,
                                  hidden_bound=bound16, output_bound=bound32)


def encode(board):
    require(board.is_valid(), f"Invalid board {board.fen()} ({board.status()})")
    pieces = board.piece_map()
    n = len(pieces)
    phase = (sum(n < t for t in (28, 24, 19)) if board.queens
             else 4 + sum(n < t for t in (20, 14, 9)))
    # Bank IDs are reported in absolute white, black order. Output halves
    # are read in mover, opponent order, including on black-to-move positions.
    banks = []
    features = np.full((2, 32), -1, dtype=np.int32)
    for color in (chess.WHITE, chess.BLACK):
        king = board.king(color)
        flip = (0 if color else 56) ^ (7 if chess.square_file(king) >= 4 else 0)
        oriented = king ^ flip
        rank = chess.square_rank(oriented)
        group = (0, 1, 2, 2, 3, 3, 3, 3)[rank]
        bank = phase * 16 + 4 * group + chess.square_file(oriented)
        banks.append(bank)
        half = int(board.turn != color)
        features[half, :n] = sorted(
            768 * bank + 64 * (p.piece_type - 1 + 6 * int(p.color != color)) + (sq ^ flip)
            for sq, p in pieces.items()
        )
    return features, phase, banks, (n - 2) // 4


def reference(net, features, heads):
    fw, fb, ow, ob = net
    results = []
    for begin in range(0, len(heads), 64):
        h = heads[begin:begin + 64]
        ids = features[begin:begin + len(h)]
        gathered = fw[ids]
        gathered[ids < 0] = 0
        sums = gathered.sum(axis=2, dtype=np.int32) + fb
        np.clip(sums, 0, 255, out=sums)
        clipped = (sums.reshape(len(h), -1)**2) >> 8
        total = (clipped * ow[h]).sum(axis=1, dtype=np.int64)
        num = (total * 256 + ob[h]) * 150
        results.append(np.sign(num) * (np.abs(num) // (255 * 255 * 256)))
    return np.concatenate(results)


def check_row(row, board, encoded):
    ids, _, _, _ = encoded
    n = board.occupied.bit_count()
    phase3 = (0 if n >= 28 else 1) if board.queens else 2
    require(len(row) == 68 and int(row[65]) == phase3, "Unexpected stored phase3")
    require((int(row[66]) & 127) == n + 64 * bool(board.queens), "Piece or queen count mismatch")
    require(abs(int(row[64])) <= 32000 and int(row[67]) in (0, 1), "Invalid Q or split flag")
    local = np.where(ids < 0, 768, ids % 768)
    require(np.array_equal(local, np.sort(row[:64].reshape(2, 32), axis=1)),
            f"Wrong feature, orientation, color or padding for {board.fen()}")


def held_boards(path, count, seed):
    data = np.load(path, allow_pickle=False, mmap_mode="r")
    require(data.ndim == 2 and data.shape[1] == 68 and 0 < count <= len(data), "Invalid holdout shape")
    chosen = np.sort(np.random.default_rng(seed).choice(len(data), count, replace=False))
    subset = data[chosen]
    require(np.all(subset[:, 67] == 1), "Sample includes training data")
    require(np.all((subset[:, :64] >= 0) & (subset[:, :64] <= 768)), "Feature outside [0,768]")
    for row in subset:
        # Treat the already canonical mover as white and recover the opposing
        # perspective independently. No synthetic rule-state inputs are needed.
        board = chess.Board(None)
        for x in row[:32]:
            if x == 768:
                continue
            kind, sq = divmod(int(x), 64)
            require(board.piece_at(sq) is None, "Overlapping occupied squares")
            board.set_piece_at(sq, chess.Piece(kind % 6 + 1, kind < 6))
        yield board, row


def audited_boards(path, limit):
    with path.open() as stream:
        for i, line in enumerate(stream):
            if i >= limit:
                break
            item = json.loads(line)
            board = chess.Board()
            moves = item["uci"]
            for tok in moves.split() if isinstance(moves, str) else moves:
                require(board.push_uci(tok), "Null move in data audit")
            require(board.fen() == chess.Board(item["fen"]).fen(), f"Replay mismatch {path}:{i+1}")
            row = np.asarray(item["features"], dtype=np.int64)
            require(row.shape == (68,) and int(row[64]) == item["q"], "Stored mover Q mismatch")
            require(((int(row[66]) >> 7) & 3) == item["result"] + 1, "Result/mover mismatch")
            yield board, row


def fixture(count, queen, pieces, reserve=()):
    """Complete a legal board with a specified material count and empty target."""
    board = chess.Board(None)
    for name, symbol in pieces.items():
        board.set_piece_at(chess.parse_square(name), chess.Piece.from_symbol(symbol))
    full = chess.Board()
    # Keep the black queen and block its lines, then fill other back ranks.
    order = ["d8", "c7", "e7", "d7"] + [chess.square_name(i) for r in (6, 7, 1, 0)
                                         for i in chess.SQUARES if chess.square_rank(i) == r]
    for name in order:
        if board.occupied.bit_count() >= count:
            break
        sq = chess.parse_square(name)
        pc = full.piece_at(sq)
        if name in reserve or board.piece_at(sq) or pc.piece_type == chess.KING:
            continue
        if not queen and pc.piece_type == chess.QUEEN:
            continue
        board.set_piece_at(sq, pc)
    require(board.occupied.bit_count() == count and bool(board.queens) == queen, "Bad fixture size")
    return board


def bank_edges():
    # Enter all 128 banks with kings of both colors, both mirror orientations
    # across the sample, and independent per-side rank/file routing.
    for phase, n in enumerate((28, 24, 19, 8, 20, 14, 9, 8)):
        for k in range(16):
            file = k % 4
            rank, old = ((0, 1), (1, 2), (2, 1), (4, 3))[k // 4]
            to = chess.square_name(chess.square(file, rank))
            fr = chess.square_name(chess.square(file, old))
            orig = fixture(n, phase < 4, {fr: "K", "e8": "k"}, [to])
            for black in (False, True):
                board = orig.mirror() if black else orig.copy()
                flip = 56 if black else 0
                if bool(k % 2) ^ black:
                    board = board.transform(chess.flip_horizontal)
                    flip ^= 7
                move = chess.Move(chess.parse_square(fr) ^ flip, chess.parse_square(to) ^ flip)
                yield board, move.uci(), 16 * phase + k


def material_edges():
    for n in (28, 24, 19, 20, 14, 9):
        b = fixture(n, n in (28, 24, 19), {"e1": "K", "e8": "k", "d5": "p", "e4": "P"}, ("d7", "e2"))
        yield b, "e4d5"
        yield b.mirror(), "e5d4"


SPECIAL = [
    (START, "e2e4 c7c5 g1f3 d7d6 d2d4 c5d4 f3d4"),
    (START, "e2e4 e7e5 g1f3 b8c6 f1c4 g8f6 d2d4 e5d4 f3d4 c6d4 d1d4 f6e4"),
    ("fen r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1", "e1c1 e8g8"),
    ("fen r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1", "e1g1 e8c8"),
    ("fen 4k3/pp6/8/3pP3/8/8/PPP5/4K3 w - d6 0 15", "e5d6"),
    ("fen 4k3/8/8/7q/8/8/8/4K2R w - - 0 1", "h1h5"),
    ("fen 7k/P7/8/8/8/8/8/7K w - - 0 1", "a7a8q"),
    ("fen 7k/P7/8/8/8/8/8/7K w - - 0 1", "a7a8n"),
    ("fen 4k3/8/8/8/8/8/8/3K3R w - - 0 1", "d1e1"),
    ("fen 4k3/8/8/8/8/8/8/3K3R w - - 0 1", "d1c1 e8d8 c1d1 d8e8"),
]


def position(cmd):
    start, _, moves = cmd.partition(" moves ")
    board = chess.Board() if start == START else chess.Board(start[4:])
    for m in moves.split():
        require(board.push_uci(m), "Null move in fixture")
    return board


def suite(args):
    commands, expect, records, smoke = [], [], [], []
    sampled = np.zeros((8, 8), dtype=np.int64)
    sample_banks = np.zeros((2, 128), dtype=np.int64)
    held_sha = hashlib.sha256()
    entries = np.zeros((2, 128), dtype=np.int64)
    transitions = np.zeros((8, 8), dtype=np.int64)

    def remember(b):
        records.append(encode(b))
        return len(records) - 1

    def request(idx, moves=""):
        commands.append("directedge " + moves if moves else "directeval")
        expect.append((bool(moves), idx))

    def sample(b, row, held=False):
        k = remember(b)
        check_row(row, b, records[k])
        commands.append("position fen " + b.fen())
        request(k)
        if held:
            _, phase, pair, head = records[k]
            sampled[phase, head] += 1
            sample_banks[0, pair[0]] += 1
            sample_banks[1, pair[1]] += 1
            held_sha.update(row.tobytes())

    for board, row in held_boards(args.validation, args.samples, args.seed):
        sample(board, row, True)
    audit = {}
    for path in args.audit:
        n = 0
        for board, row in audited_boards(path, args.audit_limit):
            sample(board, row)
            n += 1
        require(n > 0, f"Empty audit {path}")
        audit[str(path)] = dict(replayed=n, sha256=sha(path))

    def edge(root, moves, bank=None, phase_change=False):
        b = position(root)
        a = remember(b)
        commands.append("position " + root)
        request(a)
        side = int(not b.turn)
        for token in moves.split():
            require(b.push_uci(token), f"Invalid edge {root} {moves}")
        end = remember(b)
        ph1, ph2 = records[a][1], records[end][1]
        transitions[ph1, ph2] += 1
        if phase_change:
            require(ph1 != ph2, f"Missing phase transition {root} {moves}")
        if bank is not None:
            require(records[end][2][side] == bank and records[a][2][side] != bank, "Bad king edge")
            entries[side, bank] += 1
        request(end, moves)   # Lazy search accumulator path from an attached root.
        request(a)            # Root must survive directedge's complete unmake.
        commands.append("position " + root + " moves " + moves)
        request(end)          # Freshly rebuilt side-to-move score.
        return a, end

    for b, move, bank in bank_edges():
        edge("fen " + b.fen(), move, bank=bank)
    require(np.all(entries == 1), "Every king bank must be entered by each color")
    for b, move in material_edges():
        edge("fen " + b.fen(), move, phase_change=True)
    for i, (root, moves) in enumerate(SPECIAL):
        a, end = edge(root, moves, phase_change=i in (1, 4, 5, 6))
        if i in (0, 2, 4, 5, 6, 8):
            smoke.append((root, a))
        if i in (0, 1):
            smoke.append((root + " moves " + moves, end))
    ids, phases, banks, heads = map(np.asarray, zip(*records))
    meta = dict(samples=args.samples, seed=args.seed, path=str(args.validation),
                file_sha256=sha(args.validation), sample_sha256=held_sha.hexdigest(),
                held_phase_by_head=sampled.tolist(), held_banks=sample_banks.tolist(),
                held_head_counts=sampled.sum(0).tolist(), audit=audit,
                edge_phase_transitions=transitions.tolist(), entered_banks_by_color=entries.tolist(),
                total_records=len(records), direct_checks=sum(not edge for edge, _ in expect),
                incremental_checks=sum(edge for edge, _ in expect))
    return ids, phases, banks, heads, commands, expect, smoke, meta


def guard(line):
    if any(token in line.lower() for token in BAD):
        raise RuntimeError(f"Engine warning {line[:280]}")


def handshake(path, mode):
    require(len(str(path).encode()) < 256 and not any(c in str(path) for c in "\r\n"), "Bad EvalFile path")
    opts = dict(Threads=1, Hash=64, Ponder="false", Contempt=0, Variety=0, Repertoire=0,
                Avx2="true" if mode == "AVX2" else "false", EvalFile=path)
    return "uci\n" + "".join(f"setoption name {k} value {v}\n" for k, v in opts.items()) + "isready\n"


def loaded(lines, path, mode):
    marker = f"info string network loaded from {path}, {mode} accumulator"
    require(lines.count("uciok") == 1 and lines.count("readyok") == 1 and lines.count(marker) == 1,
            f"Missing UCI or {mode} acknowledgement for {path}")
    return marker


def parity(exe, path, mode, fixture, cp):
    _, phases, banks, _, commands, expect, _, _ = fixture
    script = handshake(path, mode) + "\n".join(commands) + "\nquit\n"
    p = subprocess.run([str(exe)], input=script, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, check=True, timeout=240)
    lines = p.stdout.splitlines()
    for line in lines:
        guard(line)
    ack = loaded(lines, path, mode)
    actual = [line for line in lines if line.startswith((DIRECT, EDGE))]
    require(len(actual) == len(expect), f"Expected {len(expect)} results, got {len(actual)}")
    for i, ((incremental, idx), line) in enumerate(zip(expect, actual)):
        prefix = EDGE if incremental else DIRECT
        want = [*banks[idx], cp[idx]] if incremental else [phases[idx], cp[idx]]
        if not line.startswith(prefix) or list(map(int, line[len(prefix):].split())) != want:
            context = [k for k in range(len(commands)) if commands[k].startswith("direct")][i]
            detail = commands[max(0, context-3):context+1]
            raise ValueError(f"{mode} mismatch at {idx}, {detail}, got {line}, expected {list(map(int,want))}")
    return dict(ack=ack, checks=len(actual), mismatches=0, max_abs_cp_error=0, phase_errors=0,
                bank_errors=0, warnings=0)


def smoke_test(exe, path, mode, fixture, cp, nodes):
    _, phases, banks, heads, _, _, positions, _ = fixture
    proc = subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, bufsize=1)

    def query(cmd, marker):
        signal.alarm(90)
        try:
            proc.stdin.write(cmd.rstrip() + "\n")
            proc.stdin.flush()
            lines = []
            for line in proc.stdout:
                line = line.strip()
                guard(line)
                lines.append(line)
                if line.startswith(marker):
                    return lines
            raise EOFError("Engine exited during UCI check")
        finally:
            signal.alarm(0)

    def score(idx):
        out = query("directeval", DIRECT)[-1]
        require(list(map(int, out[len(DIRECT):].split())) == [phases[idx], cp[idx]],
                f"Changed score at {idx}, got {out}, expected {phases[idx]} {cp[idx]}")

    results = []
    try:
        ack = loaded(query(handshake(path, mode), "readyok"), path, mode)
        for pos, idx in positions:
            board = position(pos)
            query("ucinewgame\nposition " + pos + "\nisready", "readyok")
            score(idx)
            lines = query(f"go nodes {nodes}", "bestmove ")
            move = chess.Move.from_uci(lines[-1].split()[1])
            require(move in board.legal_moves, f"Illegal move {move} on {pos}")
            info = next((s for s in reversed(lines) if s.startswith("info depth ")), "")
            require(" nodes " in info and int(info.split(" nodes ")[1].split()[0]) > 0,
                    f"Missing search counters on {pos}")
            score(idx)
            results.append(dict(position=pos, phase=int(phases[idx]), banks=banks[idx].tolist(),
                                head=int(heads[idx]), cp=int(cp[idx]), bestmove=move.uci(), info=info))
        # Reload after actual search, without resetting the current board.
        lines = query(f"setoption name EvalFile value {path}\nisready", "readyok")
        require(lines.count(ack) == 1, "Network reload missing")
        score(positions[-1][1])
        query("position startpos\nisready", "readyok")
        score(positions[0][1])
        rest, _ = proc.communicate("quit\n", timeout=20)
        for line in rest.splitlines():
            guard(line)
        require(proc.returncode == 0, "UCI exit failure")
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    return results


def timeout(*_):
    raise TimeoutError("UCI watchdog")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("models", nargs="+", type=Path)
    ap.add_argument("--engine", type=Path, default=Path("./titan"))
    ap.add_argument("--validation", type=Path, default=Path("val.npy"))
    ap.add_argument("--audit", nargs="+", type=Path, default=[])
    ap.add_argument("--audit-limit", type=int, default=128)
    ap.add_argument("--output", type=Path, default=Path("parity.json"))
    ap.add_argument("--samples", type=int, default=4096)
    ap.add_argument("--nodes", type=int, default=12000)
    ap.add_argument("--seed", type=int, default=641223)
    ap.add_argument("--width", type=int, default=2048)
    args = ap.parse_args()
    require(args.nodes > 0 and args.width > 0 and args.width % 16 == 0, "Invalid node count or width")
    signal.signal(signal.SIGALRM, timeout)
    exe = args.engine.resolve(strict=True)
    doc = dict(engine=str(exe), engine_sha256=sha(exe), nodes=args.nodes, models={}, passed=False)

    def save():
        tmp = args.output.with_suffix(".json.writing")
        tmp.write_text(json.dumps(doc, indent=2, allow_nan=False) + "\n")
        tmp.replace(args.output)

    try:
        fixture = suite(args)
        ids, phases, banks, heads, commands, expect, smoke, doc["validation"] = fixture
        print("Coverage", doc["validation"]["held_head_counts"], "incremental",
              doc["validation"]["incremental_checks"], flush=True)
        for f in args.models:
            path = f.resolve(strict=True)
            digest = sha(path)
            net, meta = load_net(path, args.width)
            result = doc["models"][str(f)] = dict(sha256=digest, passed=False, accumulators={}, **meta)
            cp = reference(net, ids, heads)
            del net
            result["score_sha256"] = hashlib.sha256(cp[:args.samples].astype("<i8").tobytes()).hexdigest()
            result["cp_min_max"] = [int(cp[:args.samples].min()), int(cp[:args.samples].max())]
            for mode in ("AVX2", "SSE2"):
                tests = result["accumulators"][mode] = parity(exe, path, mode, fixture, cp)
                tests["uci"] = smoke_test(exe, path, mode, fixture, cp, args.nodes)
                tests["reloaded"] = True
                save()
            require(sha(path) == digest, f"Network changed during verification: {f}")
            require(sha(exe) == doc["engine_sha256"], "Engine changed during verification")
            result["passed"] = True
            save()
            print("PASS", f, digest, args.samples, "held-out per accumulator", flush=True)
        doc["passed"] = True
        save()
    except Exception as e:
        doc["error"] = str(e)
        save()
        raise


if __name__ == "__main__":
    main()
