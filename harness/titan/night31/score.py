"""Paired summary of a match folder: score.py FOLDER KEY (wide|a)"""
import sys,json,glob,random,math
k=sys.argv[2]; P=[];g=[]
for f in sorted(glob.glob(sys.argv[1]+'/*.json')):
    d=json.load(open(f)); s=[x[k] for x in d['games']]; P.append(sum(s)/2); g+=s
n=len(P); m=sum(P)/n; r=random.Random(1); bs=sorted(sum(r.choices(P,k=n))/n for _ in range(10000)); lo,hi=bs[250],bs[9750]
e=lambda p:-400*math.log10(1/min(max(p,1e-6),1-1e-6)-1)
print('pairs',n,'W/D/L',g.count(1),g.count(.5),g.count(0),'score %.2f%% [%.2f, %.2f]  Elo %+.1f [%+.1f, %+.1f]'%(100*m,100*lo,100*hi,e(m),e(lo),e(hi)),'pairs up/even/down',sum(p>.5 for p in P),sum(p==.5 for p in P),sum(p<.5 for p in P))
