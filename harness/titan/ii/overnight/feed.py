from data.stream import Stream
import os,time,numpy as np,json
from pathlib import Path
from data.sources import atomic
t=time.monotonic()
size=2**25
out=Path('shards')
out.mkdir(exist_ok=True)
for stage in ['t91','bt4']:
    while not Path('data_audit/'+stage+'.json').exists():time.sleep(5)
    with Stream(stage,seed=641225,workers=20,prefetch=64) as stream:
        k=n=total=0
        rng=np.random.default_rng(641225)
        buf=np.empty((size,68),dtype=np.int16)
        for pos,r,c in stream.stream():
            assert not r[:,67].any()
            while len(r):
                take=min(len(r),size-n)
                buf[n:n+take]=r[:take]
                n+=take
                total+=take
                r=r[take:]
                if n==size or (pos==len(stream.blocks) and not len(r)):
                    key=f'{stage}-{k:04d}'
                    while len(list(out.glob('*.npy')))>=12:time.sleep(3)
                    idx=rng.permutation(n)
                    with (out/'next.tmp').open('wb') as f:
                        np.save(f,buf[idx])
                    atomic(out/(key+'.json'),dict(stage=stage,block=pos,rows=n,total=total,source_counts=c[:,7].tolist(),spill=len(r)))
                    (out/'next.tmp').replace(out/(key+'.npy'))
                    print(key,pos,n,total,round(time.monotonic()-t,1),flush=True)
                    n=0;k+=1
        assert total==c[:,7].sum() and not n
        stream.finish(pos,c)
        atomic(out/(stage+'.done'),dict(shards=k,rows=int(total)))
