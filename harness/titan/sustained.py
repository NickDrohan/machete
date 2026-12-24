"""Single-thread timed replay. Requires diagnostic builds made by count-build.sh."""
import sys, itertools
from pathlib import Path
from contextlib import ExitStack
import chess.pgn
from arena_v import Engine, player, atomic
import numpy as np

class Counter(Engine):
    def until(self, prefix, secs=60):
        lines = super().until(prefix, secs)
        if prefix == 'bestmove ':
            totals = [int(l.split()[2]) for l in lines if l.startswith('info nodes ')]
            if len(totals) != 1:
                raise ValueError('expected one final node count')
            self.total = totals[0]
        return lines

def roots(path):
    streams = []
    with path.open() as f:
        while len(streams) < 6:
            g = chess.pgn.read_game(f)
            if not g:
                raise ValueError('need six game pairs')
            if g.errors:
                raise ValueError(g.errors)
            if not g.headers['Round'].endswith('.1'):
                continue
            b = g.board()
            line = []
            for i, m in enumerate(g.mainline_moves()):
                if i % 2 == 0 and i >= 8 and b.legal_moves.count() > 1:
                    line.append(b.fen())
                b.push(m)
            if len(line) >= 12:
                streams.append(line[:12])
    return streams

def measure(p14, titan, pgn, out):
    names = ['stock', 'rc3', 'r24']
    ext = '.exe' if sys.platform == 'win32' else ''
    specs = [player(Path(p14 if i == 0 else titan), Path('count-'+n+ext), n, [])
             for i,n in enumerate(names)]
    expected = ['5d58d1a2b54609a5a2a01a7b1798377dfaaa8b5735bbce2e1ae5a684eda5063e',
                'dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328']
    if [s['net_sha'] for s in specs] != expected + expected[1:]:
        raise ValueError('network mismatch')
    games = roots(Path(pgn))
    runs = []
    orders = list(itertools.permutations(range(3)))
    with ExitStack() as stack:
        bots = []
        for s in specs:
            e = Counter(s, dict(hash=64, allow_hidden=False))
            stack.callback(e.close)
            bots.append(e)
            e.reset()
            e.go('position startpos', 'nodes 25000', 10)
            if not 25000 <= e.total <= 30000:
                raise ValueError(e.total)
        for r in range(3):
            for j, game in enumerate(games):
                for e in bots:
                    e.reset()
                block = []
                for k, fen in enumerate(game):
                    row = {}
                    for i in orders[(k+j+r*2)%6]:
                        e = bots[i]
                        move, ns, last, depth = e.go('position fen '+fen, 'movetime 200', 10)
                        if e.total < last or not last or chess.Move.from_uci(move) not in chess.Board(fen).legal_moves:
                            raise ValueError((fen, move, last, e.total))
                        row[names[i]] = [ns, e.total, last, depth, move]
                    block.append(row)
                runs.append(block)
            print('round',r+1,flush=True)
    rng = np.random.default_rng(2416)
    idx = rng.integers(0,6,(30000,6))
    rates = {}
    result = {}
    for n in names:
        a = np.array([[row[n][:3] for row in block] for block in runs],dtype=float).reshape(3,6,12,3).sum(axis=(0,2))
        ns, nodes, last = a.sum(axis=0)
        s = a[idx].sum(axis=1)
        rates[n] = s[:,1]/s[:,0]
        result[n] = dict(nps=round(nodes*1e9/ns), last_nps=round(last*1e9/ns), omitted=1-last/nodes)
    for a,b in [('rc3','stock'),('r24','stock'),('r24','rc3')]:
        result[a+'/'+b] = [result[a]['nps']/result[b]['nps'], *np.quantile(rates[a]/rates[b],[.025,.975])]
    print(result)
    atomic(Path(out), dict(result=result, games=games, runs=runs, engines={s['name']:s['engine_sha'] for s in specs},
                           hashes=expected, columns=['ns','nodes','last','depth','move'],movetime=200))

if __name__ == '__main__':
    measure(*sys.argv[1:])
