"""Offline Titan self-play, one fresh opening per game, no adjudication."""
import argparse, json, re, sys, os, time, hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import chess, chess.pgn
import arena_v as a

class Record(a.Engine):
    def until(self,prefix,secs=60):
        lines=super().until(prefix,secs)
        if prefix=='bestmove ':
            scores=[re.search(r'score (cp|mate) (-?\d+)',l) for l in lines if l.startswith('info depth ')]
            self.score=list(scores[-1].groups()) if scores and scores[-1] else None
        return lines

def worker(job):
    root, conf, indices=job
    with __import__('contextlib').ExitStack() as stack:
        bots=[]
        for _ in range(2):
            bot=Record(conf['spec'],conf)
            stack.callback(bot.close)
            bots.append(bot)
        for i in indices:
            if (root/'STOP').exists(): break
            file=root/f'{i}.json'
            if file.exists(): continue
            scores=[]
            for b in bots:
                old=b.go
                def capture(*args,old=old,b=b):
                    result=old(*args)
                    scores.append(b.score)
                    return result
                b.go=capture
            rec=a.play(conf,bots,i,0)
            for b in bots: del b.go
            assert len(scores)==len(rec['moves'])
            a.atomic(file,dict(index=i,fen=conf['openings'][str(i)],scores=scores,**rec))
            print(i,rec['result'],rec['reason'],len(scores),flush=True)

def main():
    p=argparse.ArgumentParser()
    for name in ('engine','net','book','exclude','out'):
        p.add_argument('--'+name,type=Path,required=True)
    for k,v in dict(start=36000,count=384,nodes=8000,workers=4).items():
        p.add_argument('--'+k,type=int,default=v)
    args=p.parse_args()
    assert args.nodes>=1000 and args.workers>0 and args.count>0
    root=args.out
    root.mkdir(exist_ok=True)
    lock=open(root/'.lock','a')
    if os.name == 'nt':
        import msvcrt
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    spec=a.player(args.net,args.engine,'Titan',[])
    args.seed=a.SEED
    args.pairs=args.count
    args.exclude=[args.exclude]
    conf=dict(spec=spec,hash=32,allow_hidden=False,nodes=args.nodes,base=0,inc=0,
              book=a.digest(args.book),seed=args.seed,openings=a.book(args),
              runner=a.digest(Path(__file__)),arena=a.digest(Path(a.__file__)))
    path=root/'manifest.json'
    if path.exists(): assert conf==json.loads(path.read_text())
    else: a.atomic(path,conf)
    ids=list(range(args.start,args.start+args.count))
    with ProcessPoolExecutor(args.workers) as pool:
        list(pool.map(worker,[(root,conf,ids[j::args.workers]) for j in range(args.workers)]))
    assert spec['net_sha']==a.digest(args.net) and spec['engine_sha']==a.digest(args.engine)
    print('finished',len(list(root.glob('[0-9]*.json'))))
if __name__=='__main__': main()
