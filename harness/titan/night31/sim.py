import json,glob,random,statistics as S
R=[json.loads(l) for f in glob.glob('effort?.jsonl') for l in open(f)]
print('roots',len(R),'games',len({r['game'] for r in R}),'black',sum(r['black'] for r in R),'with >1 candidate',sum(len(r['val'])>1 for r in R))
def scale(st,drop):
    s={0:2000,1:1400,2:1100,3:900}.get(st,750)
    if drop>0: s=s*(1000+min(drop,100)*5)//1000
    return s
def stop(r,aim,g):
    st=0;prev=0;best=None
    for d,n,m,v,e in r['its']:
        drop=prev-v if d>1 else 0; prev=v
        st=st+1 if m==best else 0; best=m
        a=aim*(scale(st,drop)/1000 if d>=4 else 1)*g(e/1000,st)
        if n*2>=a: return m,n,e
    return m,n,e
def regret(r,m):
    v={k:x[1] for k,x in r['val'].items() if x} if len(r['val'])>1 else None
    if not v or m not in v: return 0. if not v else None
    c=lambda x:max(-600,min(600,x)); return c(max(v.values()))-c(v[m])
def run(rs,aim,g):
    a=[stop(r,aim,g) for r in rs]; q=[regret(r,x[0]) for r,x in zip(rs,a)]; ok=[x for x in q if x is not None]
    return S.mean(x[1] for x in a),S.mean(ok),sum(x>=15 for x in ok)/len(ok),q
base=lambda e,s:1
def matched(rs,aim,g):
    t=run(rs,aim,base)[0]; lo,hi=aim/8,aim*8
    for _ in range(30):
        mid=(lo+hi)/2; lo,hi=(mid,hi) if run(rs,mid,g)[0]<t else (lo,mid)
    return run(rs,lo,g)
pol={'effort (1.6-e)':lambda e,s:max(.4,1.6-e),'steep (1.9-1.5e)':lambda e,s:max(.35,1.9-1.5*e),'reversed (.4+e)':lambda e,s:.4+e}
for name,rs in (('all',R),('black',[r for r in R if r['black']]),('first think',[r for r in R if r['n']==0])):
    print('==',name,len(rs))
    for aim in (500000,1000000,2000000,4000000):
        n,q,b,qs=run(rs,aim,base); row='aim %4dk: nodes %4dk regret %.2f cp, >=15cp %.1f%%'%(aim/1e3,n/1e3,q,100*b)
        n2,q2,_,_=run(rs,aim*2,base); n0,q0,_,_=run(rs,aim/2,base); row+=' | half aim %.2f, double %.2f'%(q0,q2)
        for k,g in pol.items():
            m=matched(rs,aim,g); 
            gm={}
            for r,x,y in zip(rs,m[3],qs):
                if x is not None and y is not None: gm.setdefault(r['game'],[]).append(x-y)
            G=list(gm.values()); rr=random.Random(0); bs=[]
            for _ in range(1000):
                z=[v for h in rr.choices(G,k=len(G)) for v in h]; bs.append(S.mean(z))
            bs.sort(); row+=' | %s %.2f d[%+.2f,%+.2f] n%dk'%(k,m[1],bs[25],bs[975],m[0]/1e3)
        print(row)
# does effort predict change?
B={}
for r in R:
    for i,(d,n,m,v,e) in enumerate(r['its']):
        if 300000<=n<=1500000: B.setdefault(min(e//200,4),[]).append((m!=r['its'][-1][2],regret(r,m)))
for k in sorted(B): x=B[k]; y=[q for _,q in x if q is not None]; print('effort %d-%d%%: n %d later changed %.0f%% regret %.1f'%(k*20,k*20+20,len(x),100*S.mean(c for c,_ in x),S.mean(y)))
print('\n--- one-sided cuts: nodes saved and regret, by aim')
for name,rs in (('all',R),('black',[r for r in R if r['black']])):
    for aim in (1000000,2000000,4000000):
        n,q,_,_=run(rs,aim,base); print(name,aim//1000,'k base %.2f'%q,end='')
        for lab,g in {'e>.8 x.5':lambda e,s:.5 if e>.8 else 1,'e>.7 x.5':lambda e,s:.5 if e>.7 else 1,'e>.8 x.35':lambda e,s:.35 if e>.8 else 1,'all x.75':lambda e,s:.75,'all x.5':lambda e,s:.5}.items():
            m=run(rs,aim,g); print(' | %s saves %.0f%% regret %+.2f'%(lab,100-100*m[0]/n,m[1]-q),end='')
        print()
