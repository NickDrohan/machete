"""Paired Machete UCI arena. Requires Python 3.10+, chess==1.11.2 and numpy.

Example: python arena_v.py --out runs/s1 --a arm.nnue --b p14.nnue
    --engine ./machete --name-a Arm --name-b P14 --book book_v2.epd
    --exclude balanced_200.epd --start 8000 --pairs 400 --workers 16
    --base 12000 --inc 120 --opt-a AspWindow=35
Use --nodes 20000 instead of --base/--inc for fixed work.
Resume with the same command. To stop after current pairs, touch <out>/STOP.
python arena_v.py report runs/s1
python arena_v.py compare runs/s1 runs/control
"""
import argparse
import collections
import contextlib
import hashlib
import json
import math
import multiprocessing as mp
import os
from pathlib import Path
import re
from watchdog_uci import watchdog
import subprocess
import sys
import time
import chess
import chess.pgn

P14 = '5d58d1a2b54609a5a2a01a7b1798377dfaaa8b5735bbce2e1ae5a684eda5063e'
SEED = 641223


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def atomic(path, obj):
    temp = path.with_name(path.name + '.tmp.' + str(os.getpid()))
    temp.write_text(obj if isinstance(obj, str) else json.dumps(obj, sort_keys=True, indent=1))
    temp.replace(path)


def openings(path):
    # Standard chess FEN or four-field EPD. Ignore metadata and operations.
    for line in path.read_text().splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        words = line.split()
        n = 6 if len(words) >= 6 and words[4].isdigit() and words[5].isdigit() else 4
        b = chess.Board(' '.join(words[:n]))
        if b.is_valid() and not b.is_game_over(claim_draw=True):
            yield ' '.join(b.fen().split()[:4]), b.fen(en_passant='fen')


def book(args):
    cache_key = hashlib.sha256(json.dumps([digest(__file__), chess.__version__, digest(args.book),
                                           args.seed, [digest(x) for x in args.exclude]]).encode()).hexdigest()
    cache = args.out.parent / ('.openings-' + cache_key + '.json')
    end = args.start + args.pairs
    if cache.exists():
        fens = json.loads(cache.read_text())
        check(end <= len(fens), 'insufficient openings')
        return {str(i): fens[i] for i in range(args.start, end)}
    excluded = {k for path in args.exclude for k, _ in openings(path)}
    unique = {}
    for k, fen in openings(args.book):
        if k not in excluded:
            unique.setdefault(k, fen)
    # Deterministic independent ordering, no reliance on input order, scores or workers.
    order = sorted(unique, key=lambda k: hashlib.sha256(f'{args.seed}|{k}'.encode()).digest())
    check(end <= len(unique), f'only {len(unique)} unique eligible starts')
    atomic(cache, [unique[k] for k in order])
    return {str(i): unique[order[i]] for i in range(args.start, end)}


class Engine:
    def __init__(self, spec, conf):
        self.proc = subprocess.Popen([spec['engine']], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, bufsize=1)
        try:
            self.send('uci')
            lines = self.until('uciok')
            options = {}
            for s in lines:
                if s.startswith('option name '):
                    name, typ = s[12:].split(' type ', 1)
                    options[name] = typ
            settings = dict(Threads=1, Hash=conf['hash'], Ponder='false',
                            Contempt=0, Variety=0, Repertoire=0)
            settings.update(spec['options'])
            settings['EvalFile'] = spec['net']
            hidden = []
            for key, value in settings.items():
                if key not in options:
                    check(key in spec['options'] and conf['allow_hidden'],
                          f'unknown UCI option {key}')
                    hidden.append(key)
                else:
                    typ = options[key]
                    limits = re.search(r' min (-?\d+) max (-?\d+)', typ)
                    if limits:
                        check(int(limits[1]) <= int(value) <= int(limits[2]),
                              f'{key}={value} violates {typ}')
                    if typ.startswith('check'):
                        check(value in ('true', 'false'), f'bad boolean for {key}')
                self.send(f'setoption name {key} value {value}')
            self.send('isready')
            lines = self.until('readyok')
            msg = 'info string network loaded from ' + spec['net'] + ','
            loaded = [s for s in lines if s.startswith(msg)]
            check(len(loaded) == 1, f'no network confirmation: {lines}')
            self.ident = dict(loaded=loaded[0], settings=settings, hidden=hidden,
                              advertised=options)
        except BaseException:
            self.proc.kill()
            self.proc.wait()
            raise

    def send(self, message):
        self.proc.stdin.write(message + '\n')
        self.proc.stdin.flush()

    def until(self, prefix, secs=60):
        lines = []
        with watchdog(self.proc, secs):
            while True:
                line = self.proc.stdout.readline()
                if not line:
                    raise EOFError(lines[-4:])
                lines.append(line.strip())
                if line.startswith(prefix):
                    return lines
                if not line.startswith('info depth '):
                    low = line.lower()
                    if any(s in low for s in ('fallback', 'classical evaluation', 'could not read',
                                               'hand-written', 'unavailable', 'invalid fen',
                                               'illegal move', 'unknown option', 'unknown command')):
                        raise RuntimeError(line)

    def reset(self):
        self.send('ucinewgame\nisready')
        self.until('readyok')

    def go(self, position, limit, secs):
        self.send(position + '\nisready')
        self.until('readyok')
        # CPython 3.11 on Windows uses GetTickCount64 for monotonic_ns.
        # Its 15.625 ms tick can record a short search as zero time.
        t = time.perf_counter_ns()
        self.send('go ' + limit)
        lines = self.until('bestmove ', secs)
        elapsed = time.perf_counter_ns() - t
        nodes = depth = 0
        for line in reversed(lines):
            if ' nodes ' in line and line.startswith('info depth '):
                nodes = int(line.split(' nodes ', 1)[1].split(' ', 1)[0])
                depth = int(line.split(' ', 3)[2])
                break
        return lines[-1].split()[1], elapsed, nodes, depth

    def close(self):
        try:
            if self.proc.poll() is None:
                self.send('quit')
                self.proc.wait(timeout=10)
            check(self.proc.returncode == 0, 'failed engine exit')
        finally:
            if self.proc.poll() is None:
                self.proc.kill()
                self.proc.wait()


def terminal(b, reps):
    # A draw is claimed after an actual third occurrence or 100 halfmoves.
    # Never claim on the basis of a possible unplayed move.
    if not any(b.generate_legal_moves()):
        if b.is_check():
            return ('0-1' if b.turn else '1-0', 'CHECKMATE')
        return '1/2-1/2', 'STALEMATE'
    if b.is_insufficient_material():
        return '1/2-1/2', 'INSUFFICIENT_MATERIAL'
    if b.halfmove_clock >= 100:
        return '1/2-1/2', 'FIFTY_MOVES'
    key = b._transposition_key()
    reps[key] += 1
    if reps[key] >= 3:
        return '1/2-1/2', 'THREEFOLD_REPETITION'
    return None


def flag_result(b):
    return ('1/2-1/2' if b.has_insufficient_material(not b.turn)
            else ('0-1' if b.turn else '1-0'), 'TIME_FORFEIT')


def play(conf, engines, idx, leg):
    for engine in engines:
        engine.reset()
    fen = conf['openings'][str(idx)]
    b = chess.Board(fen)
    white = (idx + leg) % 2
    clocks = [conf['base'] * 1_000_000] * 2
    moves = []
    reps = collections.Counter()
    start = time.time()
    prefix = 'position fen ' + fen
    tail = []
    flag = None
    while not (outcome := terminal(b, reps)):
        i = int(not b.turn)
        side = i ^ white
        pos = prefix + (' moves ' + ' '.join(tail) if tail else '')
        if conf['nodes']:
            limit = f"nodes {conf['nodes']}"
        else:
            w, k = [max(1, c // 1_000_000) for c in clocks]
            limit = f"wtime {w} btime {k} winc {conf['inc']} binc {conf['inc']}"
        m, ns, n, d = engines[side].go(pos, limit, 90 + conf['base'] // 1000)
        moves.append([m, ns, n, d])
        if not conf['nodes']:
            clocks[i] -= ns
            if clocks[i] <= 0:
                flag = side
                outcome = flag_result(b)
                break
            clocks[i] += conf['inc'] * 1_000_000
        mv = b.parse_uci(m)
        check(mv, 'null move returned')
        b.push(mv)
        # A pawn move or capture destroys any possible prior repetition.
        if b.halfmove_clock == 0:
            prefix = 'position fen ' + b.fen(en_passant='fen')
            tail = []
        else:
            tail.append(m)
    return dict(white=white, start=start, moves=moves, result=outcome[0], reason=outcome[1],
                flag=flag, elapsed=time.time() - start)


def worker(cpu, queue, out, conf, identity, deadline):
    if hasattr(os, 'sched_setaffinity'):
        os.sched_setaffinity(0, {cpu})
    with contextlib.ExitStack() as stack:
        engines = []
        for spec in conf['players']:
            engine = Engine(spec, conf)
            stack.callback(engine.close)
            engines.append(engine)
        hello = [engine.ident for engine in engines]
        atomic(out / f'uci-{cpu}.json', hello)
        while not (out / 'STOP').exists() and (not deadline or time.time() < deadline):
            idx = queue.get()
            if idx is None:
                return
            pair = [play(conf, engines, idx, leg) for leg in [0, 1]]
            atomic(out / 'pairs' / f'{idx:06}.json',
                   json.dumps(dict(identity=identity, idx=idx, cpu=cpu, pair=pair),
                              separators=(',', ':')))
            print(time.strftime('%H:%M:%S', time.gmtime()), cpu, idx,
                  [g['result'] for g in pair], [g['flag'] for g in pair], flush=True)


def available_cpus():
    if hasattr(os, 'sched_getaffinity'):
        return os.sched_getaffinity(0)
    return set(range(os.cpu_count() or 1))


def physical_cores():
    used = set()
    for cpu in sorted(available_cpus()):
        path = Path(f'/sys/devices/system/cpu/cpu{cpu}/topology/thread_siblings_list')
        group = path.read_text().strip() if path.exists() else str(cpu)
        if group not in used:
            used.add(group)
            yield cpu


def player(path, engine, name, opts):
    path = str(path.resolve(strict=True))
    engine = str(engine.resolve(strict=True))
    check(len(path.encode()) < 256 and not any(c in path for c in '\n\r'), 'invalid net path')
    check(re.fullmatch(r'[A-Za-z0-9_.+-]+', name), 'invalid player name')
    if name.lower() == 'p14':
        check(digest(path) == P14, 'wrong P14 digest')
    settings = {}
    for item in opts:
        key, value = item.split('=', 1)
        check(re.fullmatch(r'[a-zA-Z0-9_]+', key) and
              re.fullmatch(r'-?[0-9]+|true|false', value), item)
        check(key not in settings and key.lower() not in
              {'threads', 'hash', 'evalfile', 'ponder', 'repertoire', 'variety',
               'uci_chess960', 'syzygypath'}, f'duplicate or locked: {key}')
        settings[key] = value
    return dict(name=name, net=path, engine=engine, options=settings,
                engine_sha=digest(engine), net_sha=digest(path))


def run(args):
    check(0 < args.workers <= args.pairs and args.start >= 0, 'bad range or worker count')
    check((args.nodes > 0 and args.base == args.inc == 0) or
          (args.nodes == 0 and args.base > 0 and args.inc >= 0), 'choose nodes or milliseconds')
    check(args.name_a != args.name_b, 'players need different names')
    cores = (list(map(int, args.cores.split(','))) if args.cores
             else list(physical_cores()))[:args.workers]
    check(not args.cores or hasattr(os, 'sched_setaffinity'), '--cores requires CPU affinity support')
    check(len(set(cores)) == args.workers and set(cores) <= available_cpus(),
          f'insufficient cores, available {list(physical_cores())}')
    out = args.out
    (out / 'pairs').mkdir(parents=True, exist_ok=True)
    lock = (out / '.lock').open('a+b')
    if os.name == 'nt':
        import msvcrt
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    settings = out / 'settings.json'
    old = json.loads(settings.read_text()) if settings.exists() else None
    conf = dict(hash=args.hash, nodes=args.nodes, base=args.base, inc=args.inc,
                book=digest(args.book), exclude=[digest(p) for p in args.exclude],
                seed=args.seed, start=args.start, pairs=args.pairs, allow_hidden=args.allow_hidden,
                script=digest(__file__), chess=chess.__version__, cores=cores,
                players=[player(args.a, args.engine_a or args.engine, args.name_a, args.opt_a),
                         player(args.b, args.engine_b or args.engine, args.name_b, args.opt_b)])
    if old is None:
        conf['openings'] = book(args)
        atomic(settings, conf)
    else:
        conf['openings'] = old['openings']
        check(old == conf, 'resume settings mismatch')
    identity = digest(settings)
    ctx = mp.get_context('fork' if sys.platform.startswith('linux') else 'spawn')
    queue = ctx.Queue()
    queue.cancel_join_thread()
    pending = [i for i in range(args.start, args.start + args.pairs)
               if not (out / 'pairs' / f'{i:06}.json').exists()]
    cores = cores[:len(pending)]
    tasks = [ctx.Process(target=worker, args=(cpu, queue, out, conf, identity, args.deadline))
             for cpu in cores]
    label = 'pinned cores' if hasattr(os, 'sched_setaffinity') else 'unpinned workers'
    print('Starting', out, len(pending), 'pairs on', label, cores, flush=True)
    for p in tasks:
        p.start()
    for i in pending + [None] * len(cores):
        queue.put(i)
    for p in tasks:
        p.join()
    check(all(p.exitcode == 0 for p in tasks), 'failed worker, inspect stderr and rerun')
    for spec in conf['players']:
        check(digest(spec['net']) == spec['net_sha'] and digest(spec['engine']) == spec['engine_sha'],
              'net or engine changed during play')
    if any((out / 'pairs').glob('*.json')):
        report(out)


def elo(p):
    return 400 * math.log10(p / (1 - p)) if 0 < p < 1 else ('-inf' if p <= 0 else 'inf')


def bootstrap(values):
    import numpy as np
    # Resample entire opening pairs by empirical frequency, never independent games.
    vals, counts = np.unique(values, return_counts=True)
    if len(vals) < 2:
        return None
    draws = np.random.default_rng(SEED).multinomial(len(values), counts / len(values), 50000)
    means = np.sum(draws * vals, axis=1) / len(values)
    return np.quantile(means, [.025, .975]).tolist()


def replay(conf, idx, leg, rec, totals):
    white = rec['white']
    check(white == (idx + leg) % 2, 'incorrect colors')
    fen = conf['openings'][str(idx)]
    b = chess.Board(fen)
    g = chess.pgn.Game()
    g.setup(b)
    names = [p['name'] for p in conf['players']]
    node = g
    g.headers.update(Event='Machete paired match', Site='Offline',
                     Date=time.strftime('%Y.%m.%d', time.gmtime(rec['start'])),
                     Round=f'{idx + 1}.{leg + 1}', White=names[white], Black=names[1 - white],
                     NodeLimit=str(conf['nodes']), Result=rec['result'], Termination=rec['reason'],
                     TimeControl='-' if conf['nodes'] else f"{conf['base']/1000:g}+{conf['inc']/1000:g}")
    clocks = [conf['base'] * 1_000_000] * 2
    flag = None
    for ply, (move, ns, n, depth) in enumerate(rec['moves']):
        j = int(not b.turn)
        side = white ^ j
        check(ns > 0 and n >= 0 and depth >= 0, 'invalid timing or counters')
        agg = totals[names[side]]
        agg['nodes'] += n
        agg['ms'] += ns / 1e6
        agg['calls'] += 1
        agg['depth'] += depth
        agg['no_info'] += int(not n)
        if not conf['nodes']:
            clocks[j] -= ns
            if clocks[j] <= 0:
                check(ply + 1 == len(rec['moves']), 'played after flag')
                flag = side
                g.headers['Flagged'] = names[flag]
                outcome = flag_result(b)
                node.comment += f' timeout after {ns / 1e6:.3f} ms'
                break
            clocks[j] += conf['inc'] * 1_000_000
        mv = b.push_uci(move)
        check(mv, 'null move')
        node = node.add_variation(mv)
        if not conf['nodes']:
            node.set_clock(clocks[j] / 1e9)
    else:
        o = b.outcome()
        if b.is_stalemate():
            outcome = ('1/2-1/2', 'STALEMATE')
        elif o:
            outcome = (o.result(), o.termination.name)
        elif b.is_fifty_moves():
            outcome = ('1/2-1/2', 'FIFTY_MOVES')
        else:
            check(b.is_repetition(3), 'unfinished PGN')
            outcome = ('1/2-1/2', 'THREEFOLD_REPETITION')
    check(outcome == (rec['result'], rec['reason']) and rec['flag'] == flag, 'replay mismatch')
    points = {'1-0': 1, '0-1': 0, '1/2-1/2': .5}[rec['result']]
    return (1 - points if white else points), g


def report(out):
    conf = json.loads((out / 'settings.json').read_text())
    identity = digest(out / 'settings.json')
    names = [p['name'] for p in conf['players']]
    totals = {name: collections.Counter() for name in names}
    flags = collections.Counter()
    reasons = collections.Counter()
    scores = []
    paired = {}
    starts, ends, game_seconds = [], [], 0
    temp = out / f'games.tmp.{os.getpid()}'
    with temp.open('w') as stream:
        for f in sorted((out / 'pairs').glob('*.json')):
            record = json.loads(f.read_text())
            idx = record['idx']
            check(idx == int(f.stem) and identity == record['identity'] and len(record['pair']) == 2,
                  'pair config mismatch')
            check(idx not in paired and record['cpu'] in conf['cores'], 'duplicate or foreign pair')
            for leg, rec in enumerate(record['pair']):
                score, pgn = replay(conf, idx, leg, rec, totals)
                stream.write(str(pgn) + '\n\n')
                scores.append(score)
                reasons[rec['reason']] += 1
                if rec['flag'] is not None:
                    flags[names[rec['flag']]] += 1
                starts.append(rec['start'])
                ends.append(rec['start'] + rec['elapsed'])
                game_seconds += rec['elapsed']
            paired[idx] = sum(scores[-2:]) / 2
    check(scores, 'no completed pairs')
    mean = sum(scores) / len(scores)
    ci = bootstrap(list(paired.values()))
    for name, agg in totals.items():
        check(agg['nodes'] > 0 and agg['ms'] > 0, f'{name} missing telemetry')
        agg['reported_nps'] = round(agg['nodes'] * 1000 / agg['ms'])
        agg['mean_depth'] = agg['depth'] / agg['calls']
    elapsed = max(ends) - min(starts)
    counts = collections.Counter(paired.values())
    metrics = dict(games=len(scores), pairs=len(paired), complete=len(paired) == conf['pairs'],
                   wdl=[scores.count(z) for z in [1, .5, 0]], score=mean, ci=ci,
                   elo=elo(mean), elo95=list(map(elo, ci)) if ci else None,
                   pair_counts=[counts[i / 4] for i in range(5)], flags=flags,
                   termination=reasons, telemetry=totals, wall_seconds=elapsed,
                   game_seconds=game_seconds, games_per_hour=3600 * len(scores) / elapsed,
                   paired=paired, identity=identity, settings={k:v for k,v in conf.items() if k!='openings'})
    temp.replace(out / 'games.pgn')
    atomic(out / 'results.json', metrics)
    print(out, names, json.dumps({k:metrics[k] for k in
          ('wdl','complete','score','ci','elo','elo95','flags','games_per_hour')}), flush=True)
    return metrics, conf


def compare(left, right):
    a, ca = report(left)
    b, cb = report(right)
    check(a['complete'] and b['complete'] and set(a['paired']) == set(b['paired']),
          'compare only complete matching sets')
    for key in ['openings', 'hash', 'nodes', 'base', 'inc', 'script', 'chess']:
        check(ca[key] == cb[key], 'mismatched ' + key)
    for key in ['net_sha', 'engine_sha', 'options']:
        check(ca['players'][1][key] == cb['players'][1][key], 'different opponents')
    changes = [a['paired'][i] - b['paired'][i] for i in a['paired']]
    metrics = dict(left=a['identity'], right=b['identity'], pairs=len(changes),
                   score_delta=sum(changes) / len(changes), ci=bootstrap(changes),
                   flags=[a['flags'], b['flags']])
    atomic(left / ('compare-' + b['identity'][:12] + '.json'), metrics)
    print(json.dumps(metrics))


if __name__ == '__main__':
    if sys.argv[1:2] == ['report']:
        for folder in sys.argv[2:]:
            report(Path(folder))
    elif sys.argv[1:2] == ['compare']:
        compare(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        p = argparse.ArgumentParser(description=__doc__)
        p.add_argument('--out', type=Path, required=True)
        p.add_argument('--book', type=Path, required=True)
        p.add_argument('--exclude', type=Path, action='append', default=[])
        p.add_argument('--engine', type=Path, default=Path('./machete'))
        for side in ('a', 'b'):
            p.add_argument('--' + side, type=Path, required=True)
            p.add_argument('--engine-' + side, type=Path)
            p.add_argument('--name-' + side, default=side.upper())
            p.add_argument('--opt-' + side, action='append', default=[])
        p.add_argument('--allow-hidden', action='store_true')
        p.add_argument('--cores')
        p.add_argument('--pairs', type=int, required=True)
        for key, default in dict(workers=1, base=0, inc=0, nodes=0, start=0, seed=SEED,
                                 hash=64, deadline=0).items():
            p.add_argument('--' + key, type=int, default=default)
        run(p.parse_args())
