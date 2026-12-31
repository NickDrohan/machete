#!/usr/bin/env python3
"""SPSA tune of RC3 search options, RC3 against itself, paired games.

Each iteration draws a random +/-1 sign per parameter, plays one opening twice
(theta + c*delta as White, then as Black) and moves theta by a_k * result * delta / c_k.
Schedule as in harness/spsa.py (fishtest defaults): gamma 0.101, alpha 0.602,
A = 10% of planned iterations, final perturbation c_end = range/20, r_end = 0.002.
State is saved after every finished pair, so the run can resume.
"""
import argparse, json, math, os, random, subprocess, threading, time, queue
import chess

ROOT = os.environ.get('SPSA_ROOT', '/workspace/grok-ideas-2026-12-31')
RC3 = os.environ.get('SPSA_ENGINE', ROOT + '/rc3/Machete-0.7.4-rc.3/machete-linux-x86_64')
ALPHA, GAMMA, R_END = 0.602, 0.101, float(__import__("os").environ.get("SPSA_R_END", "0.002"))

# name: (default, low, high)
PARAMS = {
    "RfpMargin":  (57,   30, 110),
    "FutBase":    (115,  40, 240),
    "FutMul":     (99,   40, 200),
    "LmpBase":    (7,     2, 16),
    "NmpBase":    (2,     1, 5),
    "NmpDiv":     (3,     2, 7),
    "NmpEvalDiv": (181,  80, 400),
    "LmrBase":    (86,   30, 160),
    "LmrDiv":     (213, 120, 350),
    "LmrHistDiv": (3849, 1500, 9000),
    "SeDepth":    (6,     5, 10),
    "SeMargin":   (2,     1, 6),
    "AspWindow":  (19,    8, 50),
    "QsDelta":    (203,  80, 400),
    "IirDepth":   (5,     3, 10),
}

class Eng:
    def __init__(self):
        self.p = subprocess.Popen([RC3], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1, cwd=os.path.dirname(RC3))
        self.send('uci'); self.wait('uciok')
        for k, v in dict(Threads=1, Hash=16, Ponder='false', Variety=0, Contempt=0, Repertoire=0, MoveOverhead=20).items():
            self.send(f'setoption name {k} value {v}')
        self.send('isready'); self.wait('readyok')
    def send(self, s):
        self.p.stdin.write(s + '\n'); self.p.stdin.flush()
    def wait(self, tok):
        while True:
            l = self.p.stdout.readline()
            if not l: raise EOFError
            if l.startswith(tok): return l.strip()
    def set(self, opts):
        for k, v in opts.items(): self.send(f'setoption name {k} value {int(v)}')
        self.send('ucinewgame'); self.send('isready'); self.wait('readyok')
    def go(self, fen, moves, clocks, inc):
        self.send('position fen ' + fen + (' moves ' + ' '.join(moves) if moves else ''))
        self.send(f'go wtime {max(int(clocks[0]),1)} btime {max(int(clocks[1]),1)} winc {inc} binc {inc}')
        return self.wait('bestmove').split()[1]
    def close(self):
        try: self.send('quit'); self.p.wait(timeout=3)
        except Exception: self.p.kill()

def play(ew, eb, fen, base, inc):
    b = chess.Board(fen)
    moves = []
    clocks = [float(base), float(base)]
    ew.send('ucinewgame'); eb.send('ucinewgame')
    while True:
        o = b.outcome(claim_draw=True)
        if o: return o.result(), o.termination.name
        white = b.turn == chess.WHITE
        e = ew if white else eb
        idx = 0 if white else 1
        t = time.monotonic()
        mv = e.go(fen, moves, clocks, inc)
        clocks[idx] -= (time.monotonic() - t) * 1000
        if clocks[idx] < 0:
            return ('0-1' if white else '1-0'), 'flag'
        b.push_uci(mv); moves.append(mv)
        clocks[idx] += inc

class Tuner:
    def __init__(self, state_path, planned, seed):
        self.path = state_path
        self.lock = threading.Lock()
        if os.path.exists(state_path):
            self.s = json.load(open(state_path))
        else:
            self.s = dict(theta={n: float(v[0]) for n, v in PARAMS.items()}, k=0, finished=0, planned=planned,
                          seed=seed, plus_wdl=[0, 0, 0], flags=0, started=time.time())
        self.N = self.s['planned']; self.A = 0.1 * self.N
        self.c, self.a = {}, {}
        for n, (d, lo, hi) in PARAMS.items():
            c_end = max(1.0, (hi - lo) / 20.0)
            self.c[n] = c_end * self.N ** GAMMA
            self.a[n] = R_END * c_end ** 2 * (self.A + self.N) ** ALPHA
    def draw(self):
        with self.lock:
            k = self.s['k']; self.s['k'] += 1
            theta = dict(self.s['theta'])
        rng = random.Random(self.s['seed'] * 1000003 + k)
        plus, minus, delta, ck = {}, {}, {}, {}
        for n, (d, lo, hi) in PARAMS.items():
            ck[n] = self.c[n] / (k + 1) ** GAMMA
            delta[n] = rng.choice((-1, 1))
            plus[n] = int(round(min(hi, max(lo, theta[n] + ck[n] * delta[n]))))
            minus[n] = int(round(min(hi, max(lo, theta[n] - ck[n] * delta[n]))))
        op = rng.randrange(10**9)
        return k, plus, minus, delta, ck, op
    def update(self, k, delta, ck, result, wdl, flags, plus, minus, secs):
        with self.lock:
            for n, (d, lo, hi) in PARAMS.items():
                ak = self.a[n] / (self.A + k + 1) ** ALPHA
                self.s['theta'][n] = min(hi, max(lo, self.s['theta'][n] + ak * result * delta[n] / ck[n]))
            for i in range(3): self.s['plus_wdl'][i] += wdl[i]
            self.s['flags'] += flags
            self.s['finished'] += 1
            rec = dict(k=k, result=result, wdl=wdl, secs=round(secs, 1), t=round(time.time(), 1),
                       theta={n: round(v, 3) for n, v in self.s['theta'].items()}, plus=plus, minus=minus)
            with open(self.path.replace('.json', '') + '.traj.jsonl', 'a') as f:
                f.write(json.dumps(rec) + '\n')
            tmp = self.path + '.tmp'
            json.dump(self.s, open(tmp, 'w'), indent=1); os.replace(tmp, self.path)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--state', required=True)
    ap.add_argument('--book', required=True)
    ap.add_argument('--minutes', type=float, default=170)
    ap.add_argument('--tc', default='8+0.08')
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--planned', type=int, default=1500)
    ap.add_argument('--seed', type=int, default=31)
    a = ap.parse_args()
    base_s, inc_s = a.tc.split('+')
    base, inc = int(float(base_s) * 1000), int(float(inc_s) * 1000)
    book = [l.strip() for l in open(a.book) if l.strip() and not l.startswith('#')]
    T = Tuner(a.state, a.planned, a.seed)
    deadline = time.time() + a.minutes * 60
    stop = threading.Event()

    def worker(slot):
        ep, em = Eng(), Eng()
        try:
            while time.time() < deadline and not stop.is_set():
                k, plus, minus, delta, ck, op = T.draw()
                fen = book[op % len(book)]
                ep.set(plus); em.set(minus)
                t0 = time.monotonic()
                pts, wdl, flags = 0.0, [0, 0, 0], 0
                for plus_white in (True, False):
                    res, why = play(ep, em, fen, base, inc) if plus_white else play(em, ep, fen, base, inc)
                    flags += why == 'flag'
                    if res == '1/2-1/2': wdl[1] += 1
                    elif (res == '1-0') == plus_white: wdl[0] += 1; pts += 1
                    else: wdl[2] += 1; pts -= 1
                T.update(k, delta, ck, pts, wdl, flags, plus, minus, time.monotonic() - t0)
                s = T.s
                print(time.strftime('%H:%M:%S'), 'k', k, 'pts', pts, 'finished', s['finished'],
                      ' '.join(f"{n}={s['theta'][n]:.1f}" for n in PARAMS), flush=True)
        except Exception as e:
            print('worker', slot, 'failed', repr(e), flush=True)
            stop.set()
        finally:
            ep.close(); em.close()
    ts = [threading.Thread(target=worker, args=(i,)) for i in range(a.workers)]
    [t.start() for t in ts]; [t.join() for t in ts]
    print('DONE finished', T.s['finished'], flush=True)

if __name__ == '__main__':
    main()
