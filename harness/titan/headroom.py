"""Measure wall time to a fixed node budget for engines with different networks."""
from argparse import ArgumentParser
from contextlib import ExitStack
from pathlib import Path
import random

import chess
from arena_v import Engine, atomic, digest, player
from bench import ROOTS, summarize


def measure(args):
    specs = [player(args.p14_net, args.p14, 'P14', []),
             player(args.titan_net, args.titan, 'Titan', [])]
    if specs[1]['net_sha'] != 'dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328':
        raise ValueError('expected Titan checkpoint 36')
    roots = list(ROOTS)
    if args.book:
        legal = []
        for line in args.book.read_text().splitlines():
            if line.strip() and not line.startswith('#'):
                legal.append(' '.join(line.split()[:4]) + ' 0 1')
        roots.extend(random.Random(24071).sample(legal, 16))
    data = dict(nodes=args.nodes, rounds=args.rounds, roots=roots, pairs=[],
                engines={s['name']:s['engine_sha'] for s in specs},
                networks={s['name']:s['net_sha'] for s in specs})
    with ExitStack() as stack:
        engines = []
        for spec in specs:
            engine = Engine(spec, {'hash':64, 'allow_hidden':False})
            stack.callback(engine.close)
            engines.append(engine)
        for r in range(-1, args.rounds):
            for i, fen in enumerate(roots):
                board = chess.Board(fen)
                if not board.is_valid() or board.is_game_over():
                    raise ValueError(fen)
                row = dict(root=str(i), round=r)
                limit = args.nodes if r >= 0 else 4000
                for j in ((0,1) if (i+r)%2 else (1,0)):
                    engine = engines[j]
                    engine.reset()
                    m, ns, n, d = engine.go('position fen '+fen, f'nodes {limit}', 60)
                    if not n or chess.Move.from_uci(m) not in board.legal_moves:
                        raise ValueError((fen, m, n))
                    row[('base','fast')[j]] = dict(wall_ns=ns, last_nodes=n, depth=d, best=m)
                if r >= 0:
                    data['pairs'].append(row)
    for spec in specs:
        if digest(spec['net']) != spec['net_sha'] or digest(spec['engine']) != spec['engine_sha']:
            raise ValueError('inputs changed during test')
    data['result'] = summarize(data['pairs'])
    for label in ('base','fast'):
        data['result'][label+'_budget_nps'] = round(args.nodes * len(data['pairs']) * 1e9 /
            sum(p[label]['wall_ns'] for p in data['pairs']))
    atomic(args.output, data)
    print({k:v for k,v in data['result'].items() if k!='by_root'})


if __name__ == '__main__':
    ap = ArgumentParser(description=__doc__)
    for key in ('p14', 'p14_net', 'titan', 'titan_net', 'output'):
        ap.add_argument(key, type=Path)
    ap.add_argument('--nodes', type=int, default=100000)
    ap.add_argument('--rounds', type=int, default=4)
    ap.add_argument('--book', type=Path)
    opts = ap.parse_args()
    if opts.nodes <= 0 or opts.rounds <= 0 or opts.output.exists():
        ap.error('positive limits and a new output path required')
    measure(opts)
