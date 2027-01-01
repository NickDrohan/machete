#!/usr/bin/env python3
import ctypes, fcntl, json, os, queue, signal, sys, threading, time, traceback
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
from prepare import load, check, sha
from spsa_driver import Eng, play

def atomic(path, data):
    tmp = path.with_suffix('.tmp')
    with open(tmp, 'w') as f:
        json.dump(data, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)

def main():
    parent = os.getppid()
    ctypes.CDLL(None).prctl(1, signal.SIGTERM)
    if os.getppid() != parent:
        os._exit(1)
    lock = open(H / 'worker.lock', 'a')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    cfg = json.loads((H / 'config.json').read_text())
    pkg = H.parent / 'rc3/Machete-0.7.4-rc.3'
    assert sha(pkg / 'machete-linux-x86_64') == cfg['engine_sha256']
    assert sha(pkg / 'machete.nnue') == cfg['net_sha256']
    assert sha(H / 'confirm_8moves.epd') == cfg['book_sha256']
    book = load(H / 'confirm_8moves.epd')
    old = {p.name: p for p in (H / 'excluded').glob('*.epd')}
    assert len(old) == 3 and len(book) == cfg['pairs']
    for name, v in check(book, old).items():
        assert v['overlap_including_color_mirrors'] == 0, name
    out = H / 'games'
    games = H / 'partial'
    games.mkdir(exist_ok=True)
    jobs = queue.Queue()
    for k in range(cfg['pairs']):
        if not (out / f'{k:03d}.json').exists():
            jobs.put(k)
    guard = threading.Lock()

    def worker():
        try:
            ea, eb = Eng(), Eng()
            while True:
                try:
                    k = jobs.get_nowait()
                except queue.Empty:
                    break
                fen = book[k]
                pair = []
                for i, a_white in enumerate((True, False)):
                    p = games / f'{k:03d}-{i}.json'
                    if p.exists():
                        g = json.loads(p.read_text())
                    else:
                        ea.set(cfg['tuned']); eb.set(cfg['defaults'])
                        args = (fen, cfg['base_ms'], cfg['inc_ms'])
                        res, why = play(ea, eb, *args) if a_white else play(eb, ea, *args)
                        sa = .5 if res == '1/2-1/2' else (1.0 if ((res == '1-0') == a_white) else 0.0)
                        g = dict(result=res, why=why, a_white=a_white, score_a=sa)
                        atomic(p, g)
                    pair.append(g)
                rec = dict(index=k, fen=fen, optA=cfg['tuned'], optB=cfg['defaults'],
                           tc=[cfg['base_ms'], cfg['inc_ms']], games=pair,
                           pair=sum(g['score_a'] for g in pair), finished_at=time.time())
                with guard:
                    atomic(out / f'{k:03d}.json', rec)
                    print(time.strftime('%H:%M:%S'), 'pair', k, rec['pair'],
                          [g['why'] for g in pair], 'completed', len(list(out.glob('*.json'))), flush=True)
            ea.close(); eb.close()
        except BaseException:
            traceback.print_exc()
            os.killpg(os.getpgrp(), signal.SIGKILL)

    ts = [threading.Thread(target=worker) for _ in range(cfg['workers'])]
    for t in ts: t.start()
    for t in ts: t.join()
    print('DONE', flush=True)

if __name__ == '__main__':
    main()
