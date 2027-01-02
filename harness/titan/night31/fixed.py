"""Fixed-node paired match between two UCI engines that differ only in network width. No clock is involved,
so machine speed and other work on the host cannot change a move. One lane per process: fixed.py LANE LANES NODES"""
import json, os, subprocess, sys, time
from pathlib import Path
import chess

D = os.environ['TITAN_II'].rstrip('/') + '/'
LANE, LANES, NODES = map(int, sys.argv[1:4])
OUT = Path('games'); OUT.mkdir(exist_ok=True)


class Engine:
    def __init__(self, exe, net):
        self.p = subprocess.Popen([str(Path(exe).resolve())], creationflags=0x08000040, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self.send('uci'); self.until('uciok')
        for k, v in dict(Threads=1, Hash=32, Contempt=0, Repertoire=0, Variety=0).items():
            self.send(f'setoption name {k} value {v}')
        self.send(f'setoption name EvalFile value {Path(net).resolve()}')
        self.send('isready')
        assert any('network loaded from' in l for l in self.until('readyok')), 'network not loaded'

    def send(self, s):
        self.p.stdin.write(s + '\n'); self.p.stdin.flush()

    def until(self, mark):
        out = []
        while True:
            l = self.p.stdout.readline()
            assert l, 'engine died'
            out.append(l.strip())
            if l.startswith(mark):
                return out

    def new(self):
        self.send('ucinewgame'); self.send('isready'); self.until('readyok')

    def move(self, fen, moves):
        self.send(f'position fen {fen}' + (' moves ' + ' '.join(moves) if moves else ''))
        self.send(f'go nodes {NODES}')
        out = self.until('bestmove ')
        info = [l.split() for l in out if l.startswith('info depth ') and ' nodes ' in l]
        nodes = int(info[-1][info[-1].index('nodes') + 1]) if info else 0
        return out[-1].split()[1], nodes


def bot():
    # give way to the live lichess engine
    o = subprocess.run(['tasklist', '/FO', 'CSV', '/NH'], capture_output=True, text=True).stdout.lower()
    return any(l.startswith(('"titanfast', '"machete')) for l in o.splitlines())


def play(white, black, fen):
    b = chess.Board(fen); moves = []; used = [0, 0]
    white.new(); black.new()
    while True:
        o = b.outcome(claim_draw=True)
        if o:
            return o.result(), o.termination.name, moves, used
        m, n = (white if b.turn else black).move(fen, moves)
        used[0 if b.turn else 1] += n
        mv = chess.Move.from_uci(m)
        assert mv in b.legal_moves, (m, b.fen())
        b.push(mv); moves.append(m)


starts = json.load(open('starts.json'))
wide, narrow = Engine('w31wide.exe', D+'Direct16B-full.nnue'), Engine('w31narrow.exe', D+'Direct16B.nnue')
for i in range(LANE, len(starts), LANES):
    f = OUT / f'{i:04d}.json'
    if f.exists():
        continue
    if Path('STOP').exists():
        break
    while bot(): time.sleep(20)
    t = time.time(); games = []
    for leg in (0, 1):
        r, why, moves, used = play(*((wide, narrow) if leg == 0 else (narrow, wide)), starts[i])
        w = {'1-0': 1, '0-1': 0, '1/2-1/2': .5}[r]
        games.append(dict(wide_white=leg == 0, result=r, why=why, moves=moves, nodes=used, wide=w if leg == 0 else 1 - w))
    f.with_suffix('.part').write_text(json.dumps(dict(fen=starts[i], nodes=NODES, games=games)))
    f.with_suffix('.part').rename(f)
    print(i, [g['wide'] for g in games], round(time.time() - t, 1), flush=True)
print('DONE', flush=True)
