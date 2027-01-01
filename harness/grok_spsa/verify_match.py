#!/usr/bin/env python3
"""Paired match from FEN/EPD openings: candidate options vs control options, same RC3 binary.
usage: verify_match.py outdir book.epd count base_ms inc_ms 'optA json' 'optB json' workers [start]
A is the candidate; scores are from A's perspective."""
import json, sys, os, threading, queue
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spsa_driver import Eng, play

def main():
    out, bookf, count, base, inc = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
    optA, optB, workers = json.loads(sys.argv[6]), json.loads(sys.argv[7]), int(sys.argv[8])
    start = int(sys.argv[9]) if len(sys.argv) > 9 else 0
    os.makedirs(out, exist_ok=True)
    book = [l.strip() for l in open(bookf) if l.strip() and not l.startswith('#')]
    jobs = queue.Queue()
    for k in range(start, start + count):
        if not os.path.exists(f'{out}/{k:03d}.json'): jobs.put(k)
    lock = threading.Lock()
    def worker():
        ea, eb = Eng(), Eng()
        while True:
            try: k = jobs.get_nowait()
            except queue.Empty: break
            fen = book[k % len(book)]
            games = []
            for a_white in (True, False):
                ea.set(optA); eb.set(optB)
                res, why = play(ea, eb, fen, base, inc) if a_white else play(eb, ea, fen, base, inc)
                if res == '1/2-1/2': sa = 0.5
                else: sa = 1.0 if ((res == '1-0') == a_white) else 0.0
                games.append(dict(result=res, why=why, a_white=a_white, score_a=sa))
            rec = dict(index=k, fen=fen, optA=optA, optB=optB, tc=[base, inc], games=games, pair=sum(g['score_a'] for g in games))
            tmp = f'{out}/{k:03d}.tmp'
            json.dump(rec, open(tmp, 'w')); os.replace(tmp, f'{out}/{k:03d}.json')
            with lock: print('pair', k, rec['pair'], [g['why'] for g in games], flush=True)
        ea.close(); eb.close()
    ts = [threading.Thread(target=worker) for _ in range(workers)]
    [t.start() for t in ts]; [t.join() for t in ts]
    print('DONE', flush=True)

if __name__ == '__main__':
    main()
