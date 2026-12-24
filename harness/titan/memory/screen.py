"""Compare isolated variants at the same node limit with per-game history."""
from trace24 import Engine,games,Path,json,sys,np
names=['base',*sys.argv[2:]]
bots=[Engine(n) for n in names]
rows=[]
budget=20000
try:
    for j,game in enumerate(games):
        for i,fen in enumerate(game):
            row={}
            expected=None
            for b in range(len(names)):
                ix=(b+i+j)%len(names)
                r,ns=bots[ix].search(fen,i==0,budget)
                if expected is None:expected=r
                assert r==expected and len(r)>1,(names[ix],j,i,r,expected)
                row[names[ix]]=ns
            rows.append(row)
        print(j,{k:round(sum(r['base'] for r in rows)/sum(r[k] for r in rows),4) for k in names},flush=True)
finally:
    for e in bots:e.close()
a=np.array([[r[k] for k in names] for r in rows],dtype=float).reshape(6,12,-1).sum(axis=1)
idx=np.random.default_rng(2407).integers(0,6,(10000,6))
s=a[idx].sum(axis=1)
res={k:[a[:,0].sum()/a[:,i].sum(),*np.quantile(s[:,0]/s[:,i],[.025,.975])] for i,k in enumerate(names)}
print(res)
Path('near.json' if 'near2' in names else 'screen.json').write_text(json.dumps(dict(nodes=budget,relative=res,ns=rows),indent=1)+'\n')
