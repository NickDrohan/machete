from trace24 import Engine,Path,json,np,re
roots=[]
for site in ['laptop','mac']:
    s=Path(f'base/harness/titan/fresh-results/{site}.pgn').read_text()
    roots.extend(list(dict.fromkeys(re.findall(r'^\[FEN "([^"]+)"\]',s,re.M))))
assert len(set(roots))==len(roots)==24
names=['near2','base']
bots=[Engine(n) for n in names]
times=[]
try:
    for r in range(2):
        for i,fen in enumerate(roots):
            row={}
            expected=None
            for j in [(i+r)%2,1-(i+r)%2]:
                trace,ns=bots[j].search(fen,True,30000)
                if expected is None:expected=trace
                assert trace==expected and len(trace)>1
                row[names[j]]=ns
            times.append(row)
        print(r,flush=True)
finally:
    for e in bots:e.close()
a=np.array([[r[k] for k in names] for r in times],dtype=float).reshape(2,24,2).sum(axis=0)
idx=np.random.default_rng(2407).integers(0,24,(10000,24))
s=a[idx].sum(axis=1)
res=[a[:,1].sum()/a[:,0].sum(),*np.quantile(s[:,1]/s[:,0],[.025,.975])]
print(res)
Path('holdout.json').write_text(json.dumps(dict(nodes=30000,relative=res,ns=times),indent=1)+'\n')
