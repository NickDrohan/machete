"""Build deterministic legal test positions. No network data or engine labels required."""
import random
from pathlib import Path
import chess
import numpy as np
from titan_parity import encode

def main():
    rng = random.Random(641224)
    boards = []
    seen = set()
    while len(boards) < 4096:
        board = chess.Board()
        for ply in range(240):
            if board.is_game_over() or len(boards) == 4096:
                break
            moves = sorted(board.legal_moves, key=lambda m: m.uci())
            captures = [m for m in moves if board.is_capture(m)]
            board.push(rng.choice(captures if captures and rng.random() < .38 else moves))
            if ply < 4 or ply % 3 or board.is_check() or board.is_game_over():
                continue
            ids, _, _, _ = encode(board)
            values = np.where(ids < 0, 768, ids % 768).reshape(-1).tolist()
            key = tuple(values[:32])
            if key in seen:
                continue
            seen.add(key)
            n = board.occupied.bit_count()
            phase = int(n < 28) if board.queens else 2
            boards.append(values + [0, phase, n + 64 * bool(board.queens), 1])
    with Path('fixtures.npy').open('xb') as out:
        np.save(out, np.asarray(boards, dtype='<i2'), allow_pickle=False)

if __name__ == '__main__':
    main()
