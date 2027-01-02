"""Hidden activations of the narrow net and the wide parent's score, for positions from December's games. collect.py PART PARTS PER_PART"""
import sys,random,hashlib,chess,chess.pgn,numpy as np
from static import Net,encode,D
k,K,N=map(int,sys.argv[1:])
files=['gateDirect','replicateDirect','gateMinus','finalQuarter','gateQ-Titan071','gateQ-P14']
rng=random.Random(100+k); pool=[]; seen=set(); idx=0
for n in files:
    with open(D+'final/games-%s-games.pgn'%n) as f:
        while True:
            # skip whole games quickly: only every K-th game is parsed by this part
            if idx%K!=k:
                if not chess.pgn.skip_game(f): break
                idx+=1; continue
            g=chess.pgn.read_game(f)
            if g is None: break
            idx+=1
            grp=int(hashlib.sha256(g.headers['FEN'].encode()).hexdigest()[:8],16)
            b=g.board(); L=[]
            for m in g.mainline_moves():
                if not b.is_check() and len(b.piece_map())>5: L.append(b.fen())
                b.push(m)
            for x in rng.sample(L,min(10,len(L))): pool.append((x,grp))
rng.shuffle(pool); pool=pool[:N]
W=Net('Direct16B-full.nnue',4096,b'MCHTITN2'); P=Net('Direct16B.nnue',2048,b'MCHTWIN2')
H=np.empty((len(pool),4096),np.uint8); M=np.empty((len(pool),6),np.int64)
for i,(fen,grp) in enumerate(pool):
    r=encode(chess.Board(fen)); w,ph,_=W.cp(*r); p,_,hid=P.cp(*r)
    H[i]=np.concatenate(hid); M[i]=(w,p,ph,(r[1]-2)//4,grp%10,r[1])
np.savez('part%d.npz'%k,H=H,M=M); open('part%d.fens'%k,'w').write('\n'.join(x for x,_ in pool)); print(k,len(pool))
