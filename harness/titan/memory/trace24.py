"""Profile identical fixed work with warm history and cold controls. Run in scratch."""
from pathlib import Path
import subprocess, hashlib, json, sys, re
import numpy as np
from time import perf_counter_ns
from collections import Counter
NET=Path('titan.nnue').resolve()
assert hashlib.sha256(NET.read_bytes()).hexdigest()=='dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328'
games=json.loads(Path('base/harness/titan/fresh-results/mac-sustain.json').read_text())['games']
target=sys.argv[1] if len(sys.argv)>1 else 'linux-aarch64'
class Engine:
    def __init__(self,name):
        self.p=subprocess.Popen([f'{name}/out/{target}/release/bin/machete'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
        self.io('uci','uciok')
        r=self.io(f'setoption name Threads value 1\nsetoption name Hash value 64\nsetoption name Repertoire value 0\nsetoption name EvalFile value {NET}\nisready','readyok')
        assert 'network loaded from '+str(NET) in str(r),r
    def io(self,cmd,until):
        print(cmd,file=self.p.stdin,flush=True)
        lines=[]
        while True:
            s=self.p.stdout.readline().strip()
            assert s and 'fallback' not in s and 'trace error' not in s,(cmd,s)
            lines.append(s)
            if s.startswith(until):return lines
    def search(self,fen,reset,budget):
        if reset:self.io('ucinewgame\nisready','readyok')
        self.io('position fen '+fen+'\nisready','readyok')
        t=perf_counter_ns()
        r=self.io(f'go nodes {budget}','bestmove ')
        ns=perf_counter_ns()-t
        return [re.sub(r' nps \d+| time \d+','',s) for s in r if s.startswith(('info depth','bestmove'))],ns
    def close(self):
        self.p.stdin.write('quit\n')
        self.p.stdin.flush()
        self.p.wait(timeout=10)
if __name__=='__main__':
    ref=Engine('base')
    probe=Engine('probe')
    result=[]
    budget=40000
    for g,game in enumerate(games):
        for mode in ('warm','cold'):
            if mode=='cold' and g>1:continue
            for i,fen in enumerate(game):
                reset=i==0 or mode=='cold'
                expected,ns=ref.search(fen,reset,budget)
                Path('probe.bin').unlink(missing_ok=True)
                trace,_=probe.search(fen,reset,budget)
                assert trace==expected and len(trace)>1,(trace,expected)
                raw=Path('probe.bin').read_bytes()
                n,r,m,f,c=map(int,np.frombuffer(raw,'<i8',5))
                assert len(raw)==40+8*n+4*r and 0<m<=n and r
                rows=np.frombuffer(raw,'<u4',r,40+8*n)
                assert rows.max()<98304
                key=f'{mode}-{g}-{i}'
                Path(key+'.bin').write_bytes(raw)
                result.append(dict(key=key,nodes=budget,ns=ns,depth=int(trace[-2].split()[2]),men=sum(x.isalpha() for x in fen.split()[0]),evals=n,misses=m,refresh=f,carries=c,rows=r,unique=len(np.unique(rows))))
            Path('profile.json').write_text(json.dumps(result,indent=1))
            print(g,mode,len(result),flush=True)
    ref.close()
    probe.close()
