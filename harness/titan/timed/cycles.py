"""CPU cycles and instructions a node, over the warm game sequences of sustained.py, at a fixed node count.

    python cycles.py titan.nnue ../fresh-results/mac-sustain.json ROUNDS engine [engine...] [--nodes N] [--at-once N]
                     [--option K=V]... [--output raw.json]

macOS only: /usr/bin/time -l reports what the processor counted, which a wall clock at 200 ms a move cannot resolve.
Every engine searches the same trees, so a node of one is a node of another: the trace of every search (without its
clock) must be the same as the first engine's. Loading the network and clearing the table are measured apart and taken
off, under the same load.

Three things were each worth more than most of the changes it was built to measure:
  - Whatever else the machine does. So the engines run side by side (--at-once, 3) and share it, and the figure is the
    mean of the ratios within rounds, the outer sixths left out, with its 95% error.
  - The length of an engine's path, which moves the stack: 0.3%. So all run from paths of one length.
  - Where a file lies in physical memory, for as long as it exists: 0.5%, and no number of rounds shows it. So every
    round runs a fresh copy, in a shuffled slot.
The table is 64 MiB. ucinewgame comes only between games. One thread.
"""
import argparse, hashlib, json, math, os, random, re, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median


def run(engine, games, a):
    p = subprocess.Popen(['/usr/bin/time', '-l', engine], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, bufsize=1)

    def send(line):
        p.stdin.write(line + '\n')
        p.stdin.flush()

    def until(mark, keep=None):
        for line in p.stdout:
            if 'fallback' in line or 'could not' in line:
                raise SystemExit(f'{engine}: {line}')
            if keep is not None and line.startswith(('info depth', 'bestmove')):
                keep.append(re.sub(r' (nps|time) \d+', '', line))
            if line.startswith(mark):
                return
        raise SystemExit(f'{engine} died')

    for k, v in [('Hash', 64), ('Threads', 1), ('EvalFile', a.net), ('Repertoire', 0)] + [o.split('=', 1) for o in a.option]:
        send(f'setoption name {k} value {v}')
    send('isready')
    until('readyok')
    trace = []
    for game in games:
        send('ucinewgame')
        send('isready')
        until('readyok')
        for fen in game:
            send('position fen ' + fen)
            send(f'go nodes {a.nodes}')
            until('bestmove', trace)
    send('quit')
    err = p.stderr.read()
    p.wait()
    count = lambda what: int(re.search(r'(\d+)\s+' + what, err).group(1))
    return count('cycles elapsed'), count('instructions retired'), hashlib.sha256(''.join(trace).encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('net')
    ap.add_argument('games', type=Path)
    ap.add_argument('rounds', type=int)
    ap.add_argument('engines', nargs='+')
    ap.add_argument('--nodes', type=int, default=40000)
    ap.add_argument('--at-once', type=int, default=3)
    ap.add_argument('--option', action='append', default=[])
    ap.add_argument('--output', type=Path)
    a = ap.parse_args()
    a.net = str(Path(a.net).resolve(strict=True))
    games = json.loads(a.games.read_text())['games']
    n = len(a.engines)
    nodes = a.nodes * sum(map(len, games))
    with tempfile.TemporaryDirectory(prefix='cyc') as d, ThreadPoolExecutor(a.at_once) as pool:
        def round_(k, what):
            order = list(range(n))
            random.Random(k).shuffle(order)
            slots = {}
            for place, e in enumerate(order):
                slots[e] = f'{d}/{k:04}-{place:02}'
                shutil.copy(a.engines[e], slots[e])
            out = dict(zip(order, pool.map(lambda e: run(slots[e], what, a), order)))
            for s in slots.values():
                os.unlink(s)
            return [out[e] for e in range(n)]
        idle = [round_(9000 + k, [g[:0] for g in games]) for k in range(3)]
        rows = [round_(k, games) for k in range(a.rounds)]
    base = [[median(r[e][i] for r in idle) for i in (0, 1)] for e in range(n)]
    result = []
    for e in range(n):
        cyc = [r[e][0] - base[e][0] for r in rows]
        ins = [r[e][1] - base[e][1] for r in rows]
        q = sorted(math.log((r[0][0] - base[0][0]) / (r[e][0] - base[e][0])) for r in rows)
        cut = a.rounds // 6
        q = q[cut:a.rounds - cut]
        m = sum(q) / len(q)
        se = (sum((v - m) ** 2 for v in q) / max(1, len(q) - 1) / len(q)) ** .5
        same = {r[e][2] for r in rows} == {rows[0][0][2]}
        first = median(r[0][1] - base[0][1] for r in rows)
        result.append(dict(engine=os.path.basename(a.engines[e]), sha256=hashlib.sha256(Path(a.engines[e]).read_bytes()).hexdigest(),
                           cycles_a_node=round(median(cyc) / nodes, 1), instructions_a_node=round(median(ins) / nodes, 1),
                           speed=round(math.exp(m), 5), error95=round(1.96 * se, 5), same_tree=same))
        print('%-14s %5.0f cycles %5.0f instructions a node | speed %+.2f%% +/- %.2f | instructions %+.2f%% | tree %s' % (
            result[-1]['engine'][-14:], median(cyc) / nodes, median(ins) / nodes, 100 * (math.exp(m) - 1), 196 * se,
            100 * (median(ins) / first - 1), 'same' if same else 'DIFFERENT'), flush=True)
    if a.output:
        a.output.write_text(json.dumps(dict(nodes=a.nodes, at_once=a.at_once, options=a.option, idle=base, result=result,
            columns=['cycles', 'instructions', 'trace'], rounds=rows), indent=1) + '\n')
    raise SystemExit(0 if all(r['same_tree'] for r in result) else 3)


if __name__ == '__main__':
    main()
