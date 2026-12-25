"""Replay every mate. Re-search alternatives using fresh hash and identical child budgets."""
import argparse, json, time, os
from pathlib import Path
from collections import Counter
import chess
import arena_v as a
from self1 import Record

def cp(score):
    if not score:
        return None
    kind, value = score
    v = int(value)
    if kind == 'mate':
        return 30000 if v > 0 else -30000
    if kind != 'cp':
        raise ValueError(score)
    return v

def search(bot, board, nodes):
    end = board.outcome()
    if end:
        return None, (-30000 if end.winner is not None else 0), 0
    if board.is_repetition(3) or board.is_fifty_moves():
        return None, 0, 0
    hist = board.move_stack[-board.halfmove_clock:] if board.halfmove_clock else []
    root = board.copy()
    for _ in hist:
        root.pop()
    cmd = 'position fen ' + root.fen(en_passant='fen')
    if hist:
        cmd += ' moves ' + ' '.join(m.uci() for m in hist)
    bot.reset()
    move, _, used, _ = bot.go(cmd, 'nodes ' + str(nodes), 90)
    a.check(board.parse_uci(move) in board.legal_moves, 'illegal search move')
    return move, cp(bot.score), used

def analyze(rec, bot, nodes):
    board = chess.Board(rec['fen'])
    scores = list(map(cp, rec['scores']))
    moves = [m[0] for m in rec['moves']]
    a.check(len(moves) == len(scores) and rec['flag'] is None, 'invalid game')
    loser = rec['result'] == '0-1'
    candidates = []
    reps = Counter()
    for i, move in enumerate(moves):
        a.check(not a.terminal(board, reps), 'game continued after terminal')
        if board.turn == loser and board.legal_moves.count() > 1:
            before = scores[i]
            after = scores[i+1] if i+1 < len(scores) else None
            swing = before + after if None not in (before, after) else 0
            if before is not None and -250 <= before <= 500 and after is not None:
                candidates.append((min(swing,500), i))
        a.check(board.push_uci(move), 'null move')
    a.check(a.terminal(board, reps) == (rec['result'], rec['reason']), 'bad result')
    out = dict(index=rec['index'], result=rec['result'], trials=[], nodes=nodes)
    if rec['reason'] != 'CHECKMATE':
        return out
    for swing, i in sorted(candidates, key=lambda x: -x[0])[:5]:
        b = chess.Board(rec['fen'])
        for move in moves[:i]:
            b.push_uci(move)
        alt, _, _ = search(bot, b, nodes)
        played = moves[i]
        row = dict(ply=i, fen=b.fen(en_passant='fen'), played=played,
                   alternative=alt, swing=swing, checks=[], keep=False)
        out['trials'].append(row)
        if alt == played or not alt:
            continue
        for budget in (nodes, nodes*2):
            pair = []
            for move in (played, alt):
                b.push_uci(move)
                reply, score, used = search(bot, b, budget)
                b.pop()
                pair.append(dict(cp=None if score is None else -score, reply=reply, used=used))
            row['checks'].append(pair)
            bad, good = [p['cp'] for p in pair]
            if None in (bad, good) or good < -75 or good-bad < 100 or bad > -100:
                break
        else:
            row['keep'] = True
    return out

def main():
    p = argparse.ArgumentParser()
    p.add_argument('root', type=Path)
    p.add_argument('--nodes', type=int, default=64000)
    args = p.parse_args()
    root = args.root
    conf = json.loads((root/'manifest.json').read_text())
    spec = conf['spec']
    a.check(args.nodes > conf['nodes'] and conf['nodes'] > 0, 'need deeper work')
    for key in ('engine','net'):
        a.check(a.digest(spec[key]) == spec[key+'_sha'], key)
    out = root/'losses'
    out.mkdir(exist_ok=True)
    import self1
    meta = dict(nodes=args.nodes, sources=[a.digest(x) for x in
                (root/'manifest.json', __file__, self1.__file__, a.__file__)])
    path = out/'manifest.json'
    if path.exists():
        a.check(json.loads(path.read_text()) == meta, 'analysis changed')
    else:
        a.atomic(path, meta)
    bot = Record(spec, conf)
    try:
        pending = set(conf['openings'])
        last = time.monotonic()
        while pending and not (out/'STOP').exists():
            for idx in sorted(pending):
                if (out/'STOP').exists():
                    return
                src = root/(idx+'.json')
                if not src.exists():
                    continue
                dst = out/src.name
                if not dst.exists():
                    rec = json.loads(src.read_text())
                    a.check(str(rec['index']) == idx and rec['fen'] == conf['openings'][idx], idx)
                    result = analyze(rec, bot, args.nodes)
                    result['sha'] = a.digest(src)
                    a.atomic(dst, result)
                    print(idx, rec['result'], sum(t['keep'] for t in result['trials']), flush=True)
                else:
                    a.check(json.loads(dst.read_text())['sha'] == a.digest(src), idx)
                pending.remove(idx)
                last = time.monotonic()
            if pending:
                if (root/'STOP').exists() or time.monotonic()-last > 600:
                    raise RuntimeError('incomplete generation')
                time.sleep(2)
        print('remaining',len(pending))
    finally:
        bot.close()

if __name__ == '__main__':
    main()
