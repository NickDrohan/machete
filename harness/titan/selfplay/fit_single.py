"""Replay offline Titan records and fit a bounded update to the eight output heads."""
from pathlib import Path
from collections import Counter
import sys, json, os, hashlib, shutil
import chess, chess.pgn
import numpy as np
from titan_parity import encode, load_net, reference, sha
import arena_v as a

def replay(root):
    cfg=json.loads((root/'manifest.json').read_text())
    net=Path(cfg['spec']['net'])
    exe=Path(cfg['spec']['engine'])
    assert cfg['spec']['net_sha']==sha(net) and cfg['spec']['engine_sha']==sha(exe)
    assert len(cfg['openings'])==len(set(cfg['openings'].values()))
    rows=[]; ledger=[]; games=Counter()
    with (root/'games.tmp').open('w') as out:
        for k,fen in cfg['openings'].items():
            f=root/(k+'.json')
            r=json.loads(f.read_text())
            assert r['index']==int(k) and r['fen']==fen and r['flag'] is None
            b=chess.Board(fen)
            game=chess.pgn.Game()
            game.setup(b)
            game.headers.update(Event='Offline Titan self-play',Round=k,Result=r['result'],
                White='Titan',Black='Titan',Termination=r['reason'],NodeLimit=str(cfg['nodes']))
            node=game
            dec=r['result']!='1/2-1/2'
            cases=[]
            reps=Counter()
            assert len(r['moves'])==len(r['scores'])
            for ply,((m,ns,n,d),score) in enumerate(zip(r['moves'],r['scores'])):
                assert a.terminal(b,reps) is None and ns>0 and n>=0 and d>=0
                move=b.parse_uci(m)
                assert move and move in b.legal_moves
                if not b.is_check() and score and score[0]=='cp' and abs(int(score[1]))<=600:
                    won=(r['result']=='1-0')==b.turn
                    cases.append((ply,b.fen(),int(score[1]),(1 if won else -1) if dec else 0))
                b.push(move)
                node=node.add_variation(move)
            assert a.terminal(b,reps)==(r['result'],r['reason'])
            if dec:
                assert b.is_checkmate() and b.result()==r['result']
                if not cases:
                    cases=[(0,fen,0,1 if (r['result']=='1-0')==chess.Board(fen).turn else -1)]
            print(game,file=out,end='\n\n')
            games[r['reason']]+=1
            # Uniform coverage across eligible plies, capped per game.
            selected=[cases[i] for i in np.linspace(0,len(cases)-1,min(len(cases),24 if dec else 8),dtype=int)]
            for ply,pos,cp,y in selected:
                # Look four plies ahead from the same side, only when available.
                later=r['scores'][ply+4] if ply+4<len(r['scores']) else None
                td=int(later[1]) if later and later[0]=='cp' else cp
                remain=len(r['moves'])-ply
                rows.append((k,ply,pos,cp,td,y,remain,(1 if dec else .35)/len(selected)))
            ledger.append(dict(game=k,sha256=sha(f),result=r['result'],reason=r['reason'],
                               plies=len(r['moves']),samples=len(selected)))
    (root/'games.tmp').replace(root/'games.pgn')
    assert games['CHECKMATE']>0 and all(x['samples'] for x in ledger if x['reason']=='CHECKMATE')
    a.atomic(root/'ledger.json',ledger)
    return net,exe,rows,dict(games)

def train(root):
    parent,exe,rows,games=replay(root)
    print('replayed',games,len(rows),flush=True)
    net,_=load_net(parent,2048)
    fw,fb,ow,ob=net
    feats=[encode(chess.Board(x[2])) for x in rows]
    ids=np.array([z[0] for z in feats])
    heads=np.array([z[3] for z in feats])
    baseline=reference(net,ids,heads)
    cp,td,y,remain,weight=np.array([x[3:] for x in rows],float).T
    # Targets are offsets in centipawns. Anchor draw rows at the parent's evaluation.
    # Keep the outcome influence smaller early, and avoid credit for already won states.
    result=(y-np.tanh(cp/300))*(25+55*np.exp(-remain/20))
    target=np.where(y!=0,np.clip(result+.18*(td-cp).clip(-180,180)+.12*(cp-baseline).clip(-180,180),-90,90),0)
    np.savez_compressed(root/'examples.npz',ids=ids,heads=heads,cp=cp,td=td,y=y,weight=weight,
                        offset=target,game=np.array([int(x[0]) for x in rows]),ply=np.array([x[1] for x in rows]))
    z=np.empty((len(rows),4096),'f')
    for i in range(0,len(rows),48):
        idx=ids[i:i+48]
        v=fw[idx];v[idx<0]=0
        h=(v.sum(axis=2,dtype='i4')+fb).clip(0,255)
        z[i:i+48]=((h*h)>>8).reshape(-1,4096)*(150/(255*255))
    updated=ow.copy()
    stats=[]
    for j in range(8):
        mask=heads==j
        if not mask.any(): continue
        x=z[mask].astype(float)
        w=weight[mask]
        # Weighted ridge in the output layer. Power iteration estimates the step.
        X=x*np.sqrt(w[:,None])
        t=target[mask]*np.sqrt(w)
        v=np.ones(4096)/64
        for _ in range(12):
            v=X.T@(X@v);v/=max(np.linalg.norm(v),1e-12)
        lip=np.linalg.norm(X@v)**2
        reg=max(1.,.003*lip)
        delta=np.zeros(4096)
        for _ in range(160):
            delta=(delta+(X.T@(t-X@delta)-reg*delta)/(lip+reg)).clip(-3,3)
        assert np.isfinite(delta).all()
        # Greedy rounding with feedback from the actual integer prediction.
        q=np.rint(delta)
        residual=X@q-t
        for i in np.argsort(-np.abs(delta-q)):
            col=X[:,i]
            step=round(-(residual@col+reg*q[i])/(col@col+reg))
            step=np.clip(q[i]+step,-3,3)-q[i]
            if step:
                residual+=step*col
                q[i]+=step
        updated[j]=(ow[j]+q).clip(-506,506)
        stats.append([j,int(mask.sum()),int(np.count_nonzero(updated[j]-ow[j]))])
    assert np.max(np.abs(updated-ow))<=3 and np.any(updated!=ow)
    dest=root/'child.nnue'
    tmp=root/'child.partial'
    assert not dest.exists()
    assert shutil.disk_usage(root).free>parent.stat().st_size+600_000_000
    shutil.copyfile(parent,tmp)
    with tmp.open('r+b') as f:
        f.seek(-32-updated.size*2,2)
        updated.astype('<i2').tofile(f)
        f.flush();os.fsync(f.fileno())
    new,bounds=load_net(tmp,2048)
    assert np.array_equal(new[2],updated) and np.array_equal(new[3],ob)
    predicted=reference(new,ids,heads)
    diff=predicted-baseline
    assert np.isfinite(diff).all() and np.count_nonzero(diff)
    rng=np.random.default_rng(7101)
    probes=rng.choice(len(rows),min(128,len(rows)),replace=False)
    spec=a.player(tmp,exe,'Child',[])
    e=a.Engine(spec,dict(hash=32,allow_hidden=False))
    try:
        for i in probes:
            e.send('position fen '+rows[i][2]+'\ndirecteval\nisready')
            lines=e.until('readyok')
            assert f'info string directeval {feats[i][1]} {predicted[i]}' in lines, (i,lines,predicted[i])
    finally: e.close()
    tmp.replace(dest)
    report=dict(parent=sha(parent),child=sha(dest),engine=sha(exe),games=games,positions=len(rows),
                decisive_samples=int((y!=0).sum()),win_rows=int((y>0).sum()),loss_rows=int((y<0).sum()),
                heads_rows_changed=stats,mean_abs_change_cp=float(np.abs(diff).mean()),
                max_abs_change_cp=int(np.abs(diff).max()),parity=len(probes),bounds=bounds)
    a.atomic(root/'training.json',report)
    print(json.dumps(report),flush=True)
if __name__=='__main__': train(Path(sys.argv[1]))
