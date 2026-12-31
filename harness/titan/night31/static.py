"""Exact integer evaluation of the 4096-wide parent and its 2048 projection on positions from played games.
Row layout, phase, head and arithmetic follow harness/titan/ii/pack.py and overnight/verify2.py."""
import sys, json, random, chess, chess.pgn, numpy as np
import os
D=os.environ['TITAN_II'].rstrip('/')+'/'  # folder with the December networks and final/ games
def encode(b):
    out=[]
    for side in (b.turn, not b.turn):
        flip=(0 if side else 56)^(7 if b.king(side)%8>=4 else 0)
        x=np.array(sorted((p.piece_type-1+6*(p.color!=side))*64+(s^flip) for s,p in b.piece_map().items()))
        out.append(x)
    return out,len(out[0]),bool(b.queens)
class Net:
    def __init__(s,f,width,magic):
        assert open(D+f,'rb').read(8)==magic,f
        w=np.memmap(D+f,dtype='<i2',mode='r',offset=32); e=256*768*width
        s.w=w[:e].reshape(256,768,width); s.b=np.array(w[e:e+width],dtype=np.int32)
        s.h=np.array(w[e+width:-16],dtype=np.int64).reshape(8,2,width); s.o=np.array(w[-16:]).view('<i4').astype(np.int64)
    def cp(s,rows,n,q):
        phase=(int(n<28)+int(n<24)+int(n<19)) if q else 4+int(n<20)+int(n<14)+int(n<9)
        h=(n-2)//4; t=0; hid=[]
        for side,x in enumerate(rows):
            k=int(x[(320<=x)&(x<384)][0])-320; assert k%8<4
            a=s.w[32*phase+4*(k//8)+k%8][x].sum(0,dtype=np.int32)+s.b
            assert abs(a).max()<32768
            c=a.clip(0,255); hid.append(c); t+=int(((c.astype(np.int64)**2>>8)*s.h[h,side]).sum())
        z=(t*256+int(s.o[h]))*150; v=abs(z)//16646400
        return (v if z>=0 else -v), phase, hid
if __name__=='__main__':
    N=int(sys.argv[1]); rng=random.Random(31)
    pool=[]
    with open(D+'final/games-gateDirect-games.pgn') as f:
        for g in iter(lambda:chess.pgn.read_game(f),None):
            b=g.board(); L=[]
            for m in g.mainline_moves():
                if not b.is_check() and len(b.piece_map())>5: L.append(b.fen())
                b.push(m)
            rng.shuffle(L); pool+=L[:12]
    rng.shuffle(pool); pool=pool[:N]
    W=Net('Direct16B-full.nnue',4096,b'MCHTITN2'); P=Net('Direct16B.nnue',2048,b'MCHTWIN2'); F=Net('TitanII-direct-25726m.nnue',4096,b'MCHTITN2')
    R=[]; dead=np.zeros(2048); sat=0; zero=0; cnt=0
    for i,fen in enumerate(pool):
        r=encode(chess.Board(fen)); w,ph,_=W.cp(*r); p,_,hid=P.cp(*r); f,_,_=F.cp(*r)
        for c in hid: dead+=c>0; zero+=(c==0).sum(); sat+=(c==255).sum(); cnt+=2048
        R.append((w,p,f,ph,r[1])); 
    np.save('static.npy',np.array(R)); json.dump(pool,open('static-fens.json','w'))
    a=np.array(R,float); q=lambda x:1/(1+np.exp(-x/150))
    def show(name,x,y):
        d=x-y; s=(x@y)/(y@y); m=(abs(x)<400)
        print(f'{name:28s} n={len(x)} rms {d.std():.1f} mean {d.mean():+.1f} med|d| {np.median(abs(d)):.1f} p95 {np.percentile(abs(d),95):.0f} corr {np.corrcoef(x,y)[0,1]:.4f} slope {s:.3f} | |x|<400: rms {d[m].std():.1f} | rmsQ {np.sqrt(((q(x)-q(y))**2).mean()):.4f} sign differs {(np.sign(x)!=np.sign(y)).mean():.3f}')
    show('narrow vs its wide parent',a[:,1],a[:,0]); show('wide 16.6B vs wide 25.7B',a[:,0],a[:,2])
    for ph in range(8):
        s=a[a[:,3]==ph]
        if len(s)>20: show(f' phase {ph} narrow vs wide',s[:,1],s[:,0])
    print('std cp narrow/wide/final',a[:,1].std(),a[:,0].std(),a[:,2].std())
    print('narrow hidden: zero %.4f saturated %.4f; units never active in sample %d of 2048'%(zero/cnt,sat/cnt,(dead==0).sum()))
    print('narrow hidden bias negative %.4f'%(P.b<0).mean(),'head |w|>=508 (clamp) %.5f'%(abs(P.h)>=508).mean())
