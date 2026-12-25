"""Create paired mover-first child features with source-game holdouts."""
import argparse, collections, hashlib, json
from pathlib import Path
import chess
import numpy as np
import arena_v as a
from expand import SHA

def encode(b):
    # Match Titan's 68-word row layout. Word 64 is unused for preferences.
    r = np.zeros(68,dtype='<i2')
    r[:64] = 768
    for j,side in enumerate((b.turn,not b.turn)):
        flip = (0 if side else 56) ^ (7 if b.king(side)%8 >= 4 else 0)
        rows = sorted((p.piece_type-1+6*(p.color!=side))*64+(sq^flip)
                      for sq,p in b.piece_map().items())
        r[j*32:j*32+len(rows)] = rows
    n = len(rows)
    r[65] = (int(n<28) if b.queens else 2)
    r[66] = n+64*bool(b.queens)
    return r

def pack(root, complete):
    manifest = json.loads((root/'manifest.json').read_text())
    a.check(manifest['spec']['net_sha']==SHA and manifest['nodes']==16000,'parent')
    stats = collections.Counter()
    examples, groups, plys, margins = [], [], [], []
    for key,fen in manifest['openings'].items():
        path = root/'losses'/(key+'.json')
        if not path.exists() and not complete:
            continue
        info = json.loads(path.read_text())
        game = root/path.name
        a.check(a.digest(game)==info['sha'] and int(key)==info['index'] and info['nodes']==64000,'source')
        rec = json.loads(game.read_text())
        a.check(fen==rec['fen'] and info['result']==rec['result'],'opening or result')
        stats[rec['reason']] += 1
        for t in info['trials']:
            stats['trials'] += 1
            if not t['keep']:
                continue
            b = chess.Board(fen)
            for m in rec['moves'][:t['ply']]:
                b.push_uci(m[0])
            a.check(b.fen(en_passant='fen')==t['fen'] and b.turn==(info['result']=='0-1')
                    and rec['reason']=='CHECKMATE' and t['played']==rec['moves'][t['ply']][0]
                    and t['alternative']!=t['played'],'bad pair')
            gap = []
            for bad,good in t['checks']:
                a.check(bad['cp']<=-100 and good['cp']>=-75,'threshold')
                gap.append(good['cp']-bad['cp'])
            a.check(len(gap)==2 and min(gap)>=100,'unconfirmed')
            pair = []
            for move in (t['played'],t['alternative']):
                b.push_uci(move)
                pair.append(encode(b))
                b.pop()
            examples.append(pair)
            groups.append(int(key))
            plys.append(t['ply'])
            margins.append(min(gap))
    holdout = [int(hashlib.sha256(str(i).encode()).hexdigest(),16)%10==0 for i in groups]
    print(dict(stats), 'pairs',len(groups),'games',len(set(groups)),'holdout',sum(holdout))
    if not groups:
        raise ValueError('no corrections')
    name = 'pairs.npz' if complete else 'preview.npz'
    with (root/(name+'.tmp')).open('wb') as f:
        np.savez(f,rows=np.array(examples),games=groups,plies=plys,gaps=margins,holdout=holdout)
    (root/(name+'.tmp')).replace(root/name)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('--preview',action='store_true')
    args=p.parse_args()
    pack(args.root,not args.preview)
