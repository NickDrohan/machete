"""Trace first own thinks at 3+2 iteration by iteration, then value each candidate at an equal forced budget. effort.py LANE LANES"""
import json,sys,subprocess,os,re,chess
from pathlib import Path
L,K=map(int,sys.argv[1:3]); N=6000000; B=os.environ['BLITZ_LOGS'].rstrip('/')+'/'
def roots():
    G={}
    for f in ('previous.ndjson','session.ndjson','cloud28.ndjson'):
        for l in open(B+f,encoding='utf-8'): g=json.loads(l); G[g['id']]=g
    for g in sorted(G.values(),key=lambda g:g['id']):
        c=g.get('clock') or {}
        if c.get('initial')!=180 or c.get('increment')!=2 or g['variant']!='standard': continue
        k=0 if g['players']['white'].get('user',{}).get('id')=='nickdrohan' else 1; cl=g['clocks']; b=chess.Board(); ms=[]
        for s in g['moves'].split(): m=b.push_san(s); ms.append(m.uci())
        sp=[(i,(cl[i-2]-cl[i])/100+2) for i in range(k+2,len(cl),2)]
        f=next((j for j,(i,s) in enumerate(sp) if s>=3),None)
        if f is None: continue
        for n,(i,s) in enumerate(sp[f:f+5]):
            if i<len(ms): yield dict(game=g['id'],black=k==1,n=n,ply=i,spent=s,moves=ms[:i],played=ms[i])
class E:
    def __init__(s):
        s.p=subprocess.Popen([os.path.abspath('trace.exe')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,universal_newlines=True,bufsize=1,creationflags=0x40)
        for o in ('Hash value 64','Repertoire value 0','Variety value 0','Contempt value 0','EvalFile value '+os.environ['NET']): s.w('setoption name '+o)
    def w(s,x): s.p.stdin.write(x+'\n'); s.p.stdin.flush()
    def go(s,ms,only=None):
        s.w('ucinewgame'); s.w('position startpos moves '+' '.join(ms)); s.w('go nodes %d'%N+(' searchmoves '+only if only else ''))
        its=[]; last=None
        while True:
            l=s.p.stdout.readline(); assert l; t=l.split()
            if l.startswith('info depth') and ' pv ' in l:
                v=int(t[t.index('score')+2]); v=v if t[t.index('score')+1]=='cp' else (30000-abs(v))*(1 if v>0 else -1)
                last=(int(t[2]),v,t[t.index('pv')+1])
            elif l.startswith('info string effort'): its.append((last[0],int(t[4]),last[2],last[1],int(t[5])))
            elif l.startswith('bestmove'): return its,last
if __name__=='__main__':
    R=list(roots()); e=E(); out=open('effort%d.jsonl'%L,'w')
    for r in R[L::K]:
        its,_=e.go(r['moves']); c=sorted({i[2] for i in its if i[1]>=100000})
        r['its']=its; r['val']={m:e.go(r['moves'],m)[1][:2] for m in c} if len(c)>1 else {c[0]:its[-1][3:4]}
        out.write(json.dumps(r)+'\n'); out.flush()
    print('DONE',L,len(R))
