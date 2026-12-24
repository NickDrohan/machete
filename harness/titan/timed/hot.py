"""Where the engine's time goes, by function or by instruction. macOS; build sample_pc.dylib first (sample_pc.c).

    python hot.py record engine titan.nnue ../fresh-results/mac-sustain.json out.pcs [seconds] [copies]
    python hot.py show engine out.pcs [function [least percent]]

record plays the warm sequences of sustained.py at 200 ms a move in several copies at once and adds up their samples.
show lists functions, or one function's instructions around its hot spots. The sample falls on the instruction after
the one the processor was waiting for. A wait is not a saving: see README.md.
"""
import bisect, collections, json, os, re, signal, subprocess, sys, time
from pathlib import Path


def record(engine, net, games, out, secs=42, copies=4):
    games = json.loads(Path(games).read_text())['games']
    here = Path(__file__).resolve().parent
    procs = []
    for k in range(int(copies)):
        env = dict(os.environ, DYLD_INSERT_LIBRARIES=str(here / 'sample_pc.dylib'), PCS_OUT=f'{out}.{k}')
        p = subprocess.Popen([str(Path(engine).resolve())], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1, env=env)
        procs.append(p)

    def send(line):
        for p in procs:
            p.stdin.write(line + '\n')
            p.stdin.flush()

    def until(mark):
        for p in procs:
            for line in p.stdout:
                if line.startswith(mark):
                    break
    for k, v in [('Hash', 64), ('Threads', 1), ('EvalFile', Path(net).resolve()), ('Repertoire', 0)]:
        send(f'setoption name {k} value {v}')
    send('isready')
    until('readyok')
    end = time.time() + float(secs)
    while time.time() < end:
        for game in games:
            send('ucinewgame')
            send('isready')
            until('readyok')
            for fen in game:
                send('position fen ' + fen)
                send('go movetime 200')
                until('bestmove')
    total = collections.Counter()
    for p in procs:
        p.send_signal(signal.SIGUSR1)
    time.sleep(1)
    send('quit')
    for k, p in enumerate(procs):
        p.wait()
        for line in open(f'{out}.{k}'):
            a, n = line.split()
            total[a] += int(n)
        os.unlink(f'{out}.{k}')
    Path(out).write_text(''.join('%s %d\n' % x for x in total.items()))


def show(engine, samples, function=None, least=0.08):
    base = 0x100000000
    names = subprocess.run(['nm', engine], capture_output=True, text=True).stdout.splitlines()
    names = [l.split(None, 2) for l in names if len(l.split(None, 2)) == 3]
    names = sorted((int(a, 16) - base, n) for a, t, n in names if t in 'tT' and not n.startswith('.L'))
    starts = [a for a, _ in names]
    hits = {int(a, 16): int(n) for a, n in (l.split() for l in open(samples)) if a != 'other'}
    total = sum(hits.values())
    by = collections.Counter()
    for a, n in hits.items():
        by[names[bisect.bisect_right(starts, a) - 1][1]] += n
    if function is None:
        print(total, 'samples')
        for k, n in by.most_common(40):
            print('%5.2f%% %s' % (100 * n / total, k))
        return
    i = [k for k, (_, n) in enumerate(names) if n == function][0]
    text = subprocess.run(['objdump', '-d', '--no-show-raw-insn', '--x86-asm-syntax=intel', '--start-address=%#x' % (names[i][0] + base),
                           '--stop-address=%#x' % (names[i + 1][0] + base), engine], capture_output=True, text=True).stdout
    code = [(int(m[1], 16) - base, m[2]) for m in (re.match(r'\s*([0-9a-f]+):\s+(.*)', l) for l in text.splitlines()) if m]
    print(function, '%.2f%% of all, %d instructions' % (100 * by[function] / total, len(code)))
    near = set()
    for k, (a, _) in enumerate(code):
        if 100 * hits.get(a, 0) / total >= float(least):
            near |= set(range(k - 5, k + 2))
    last = -1
    for k in sorted(x for x in near if 0 <= x < len(code)):
        if k != last + 1:
            print('  ...')
        share = 100 * hits.get(code[k][0], 0) / total
        print('%s %6x  %s' % ('%5.2f' % share if share >= .02 else '     ', *code[k]))
        last = k


if __name__ == '__main__':
    dict(record=record, show=show)[sys.argv[1]](*sys.argv[2:])
