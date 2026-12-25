from pathlib import Path
import numpy as np,chess,json,sys
from pack import encode
from expand import HEADER
import arena_v as a
def cp(r,w,bias,head,ob):
    n=int(r[66])&63
    phase=int(n<28)+int(n<24)+int(n<19) if r[66]&64 else 4+int(n<20)+int(n<14)+int(n<9)
    h=(n-2)//4
    score=0
    for side,x in enumerate(r[:64].reshape(2,32)):
        k=int(x[(320<=x)&(x<384)][0])-320
        assert k%8<4
        bank=32*phase+4*(k//8)+k%8
        a=(w[bank,x[x!=768]].sum(axis=0,dtype=np.int32)+bias)
        assert (abs(a)<32768).all()
        score+=int(((a.clip(0,255)**2>>8)*head[h,side]).sum())
    return phase,int((score*256+int(ob[h]))*150/16646400)
for name in sys.argv[1:]:
    p=Path(name)
    assert p.stat().st_size==1610752064 and p.open('rb').read(32)==HEADER
    spec=a.player(p,Path('titan2'),'TitanII',[])
    if p.with_suffix('.json').exists():
        assert spec['net_sha']==json.loads(p.with_suffix('.json').read_text())['sha']
    weights=np.memmap(p,dtype='<i2',mode='r',offset=32)
    end=256*768*4096
    parts=(weights[:end].reshape(256,768,4096),weights[end:end+4096],weights[end+4096:-16].reshape(8,2,4096),weights[-16:].view('<i4'))
    bot=a.Engine(spec,dict(hash=32,allow_hidden=False))
    fens=['startpos','fen 4k3/ppp5/8/3pP3/8/8/PP6/4K3 w - d6 0 1','fen 8/8/3k4/8/3K4/4P3/8/8 b - - 0 1']
    for stage in ('t91','bt4'):
        fens+=['fen '+json.loads(x)['fen'] for x in Path('data_audit/'+stage+'.jsonl').read_text().splitlines()[::3]]
    phases=set()
    try:
        for fen in fens:
            b=chess.Board() if fen=='startpos' else chess.Board(fen[4:])
            exp=cp(encode(b),*parts)
            bot.send('position '+fen+'\ndirecteval\nisready')
            lines=bot.until('readyok')
            got=[tuple(map(int,line.split()[-2:])) for line in lines if line.startswith('info string directeval ')]
            assert got==[exp],(fen,exp,got)
            phases.add(exp[0])
        for fen in fens[:3]:
            print(fen,bot.go('position '+fen,'nodes 20000',30))
        print('PASS',name,spec['net_sha'],len(fens),sorted(phases),flush=True)
    finally:
        bot.close()
