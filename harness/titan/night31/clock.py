"""Paired clock match, one binary, engines differing only in UCI options. Same openings, both colours, one thread each,
no pondering, no evaluation adjudication. Time is charged from the position command to bestmove.
clock.py LANE LANES OUT BASE_MS INC_MS FIRST LAST 'Opt=val,...' 'Opt=val,...'"""
import json, os, subprocess, sys, time
from pathlib import Path
import chess

LANE, LANES = int(sys.argv[1]), int(sys.argv[2])
OUT = Path(sys.argv[3]); OUT.mkdir(exist_ok=True)
TC, INC, FIRST, LAST = map(int, sys.argv[4:8])
NET = os.environ['NET']; EXE = os.path.abspath(os.environ['EXE'])


class Engine:
    def __init__(self, opts):
        flags = 0x00004000 if os.name == 'nt' else 0  # below normal, so the desktop stays usable
        self.p = subprocess.Popen([EXE], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1, creationflags=flags)
        self.send('uci'); self.until('uciok')
        base = dict(Threads=1, Hash=32, Contempt=0, Repertoire=0, Variety=0, MoveOverhead=20)
        base.update(dict(o.split('=') for o in opts.split(',') if o))
        for k, v in base.items():
            self.send(f'setoption name {k} value {v}')
        self.send(f'setoption name EvalFile value {NET}'); self.send('isready')
        assert any('network loaded from' in l for l in self.until('readyok'))

    def send(self, s):
        self.p.stdin.write(s + '\n'); self.p.stdin.flush()

    def until(self, mark):
        out = []
        while True:
            l = self.p.stdout.readline(); assert l, 'engine died'
            out.append(l.strip())
            if l.startswith(mark):
                return out

    def new(self):
        self.send('ucinewgame'); self.send('isready'); self.until('readyok')


def play(white, black, fen):
    b = chess.Board(fen); ms = []; log = []; clk = [TC, TC]
    white.new(); black.new()
    while True:
        o = b.outcome(claim_draw=True)
        if o:
            return o.result(), o.termination.name, log
        i = 0 if b.turn else 1; e = (white, black)[i]
        t = time.perf_counter()
        e.send(f'position fen {fen}' + (' moves ' + ' '.join(ms) if ms else ''))
        e.send(f'go wtime {max(1, int(clk[0]))} btime {max(1, int(clk[1]))} winc {INC} binc {INC}')
        out = e.until('bestmove '); spent = (time.perf_counter() - t) * 1000
        info = [l.split() for l in out if l.startswith('info depth ') and ' pv ' in l]
        clk[i] -= spent; m = out[-1].split()[1]
        log.append((m, round(spent), round(clk[i]), int(info[-1][2]) if info else 0))
        if clk[i] <= 0:
            return ('0-1' if i == 0 else '1-0'), 'FLAG', log
        clk[i] += INC
        mv = chess.Move.from_uci(m); assert mv in b.legal_moves
        b.push(mv); ms.append(m)


if __name__ == '__main__':
    starts = json.load(open(os.environ.get('BOOK', 'fresh.json')))
    a, c = Engine(sys.argv[8]), Engine(sys.argv[9])
    for i in range(FIRST + LANE, LAST, LANES):
        f = OUT / f'{i:05d}.json'
        if f.exists():
            continue
        if (OUT / 'STOP').exists():
            break
        games = []
        for leg in ((0, 1) if (i // LANES) % 2 else (1, 0)):  # alternate which colour goes first
            r, why, log = play(*((a, c) if leg == 0 else (c, a)), starts[i])
            w = {'1-0': 1, '0-1': 0, '1/2-1/2': .5}[r]
            games.append(dict(a_white=leg == 0, result=r, why=why, a=w if leg == 0 else 1 - w, log=log))
        f.with_suffix('.part').write_text(json.dumps(dict(fen=starts[i], a=sys.argv[8], b=sys.argv[9], tc=[TC, INC], games=games)))
        f.with_suffix('.part').rename(f)
    print('DONE', LANE, flush=True)
