"""Fixed-work TT screen on six multi-position sequences with warm hash."""
from replay32 import Diagnostic, player, Path, json, ExitStack, random, sys
def check(net, source, out, *variants):
    data=json.loads(Path(source).read_text())
    games=data['games']
    names=['six',*variants]
    ext='.exe' if sys.platform=='win32' else ''
    rec=[]
    with ExitStack() as stack:
        engines={}
        for name in names:
            s=player(Path(net),Path('diag-'+name+ext),name,[])
            assert s['net_sha']=='dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328'
            e=Diagnostic(s,dict(hash=64,allow_hidden=False))
            stack.callback(e.close)
            engines[name]=e
            e.reset()
            e.go('position startpos','nodes 50000',20)
        for r in range(len(names)):
            for j,(game,line) in enumerate(games):
                for e in engines.values(): e.reset()
                for k,fen in enumerate(line):
                    i=(j+k+r)%len(names)
                    times={}
                    for n in names[i:]+names[:i]:
                        e=engines[n]
                        m,t,last,d=e.go('position fen '+fen,'nodes 60000',20)
                        assert e.total>=60000 and last>0
                        times[n]=t
                    for n,e in engines.items():
                        assert (e.trace,e.total)==(engines['six'].trace,engines['six'].total),(n,r,game,k)
                    rec.append([r,game,k,times])
            print('pass',r,len(rec),flush=True)
    rng=random.Random(641223)
    samples=[rng.choices(range(len(games)),k=len(games)) for _ in range(10000)]
    sums={n:[sum(row[n] for _,g,_,row in rec if g==game) for game,_ in games] for n in names}
    result={}
    for n in names[1:]:
        a,b=sums['six'],sums[n]
        ratios=sorted(sum(a[i] for i in ix)/sum(b[i] for i in ix) for ix in samples)
        result[n]=[sum(a)/sum(b),ratios[249],ratios[9749]]
        print(n,result[n])
    Path(out).write_text(json.dumps(dict(result=result,comparisons=len(rec),record=rec)))
if __name__=='__main__': check(*sys.argv[1:])
