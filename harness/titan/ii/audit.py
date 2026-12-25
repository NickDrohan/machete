"""Summarize verified records on a farm host, asserting book splits and pack integrity."""
import collections,hashlib,json,sys
from pathlib import Path
import chess
import numpy as np
from pack import pack

def audit(roots):
    counts=collections.Counter()
    seen=set()
    ids=set()
    examples=[]
    seen_pairs={}
    for root in roots:
        path=root/'manifest.json'
        if not path.exists():
            path=root/'settings.json'
        manifest=json.loads(path.read_text())
        assert manifest['seed']==641223
        for idx,fen in manifest['openings'].items():
            key=' '.join(chess.Board(fen).fen().split()[:4])
            assert key not in seen and idx not in ids
            seen.add(key)
            ids.add(idx)
        if not (root/'losses').exists():
            continue
        pack(root,True)
        with np.load(root/'pairs.npz') as z:
            for pair,hold in zip(z['rows'],z['holdout']):
                k=hashlib.sha256(pair.tobytes()).hexdigest()
                assert seen_pairs.setdefault(k,hold)==hold
        for idx in manifest['openings']:
            result=json.loads((root/'losses'/(idx+'.json')).read_text())
            counts[result['result']]+=1
            for trial in result['trials']:
                counts['trials']+=1
                if trial['alternative']==trial['played']:
                    counts['same_move']+=1
                if trial['keep']:
                    counts['confirmed']+=1
                    if int(hashlib.sha256(idx.encode()).hexdigest(),16)%10:
                        bad,good=trial['checks'][-1]
                        examples.append(dict(game=idx,ply=trial['ply'],fen=trial['fen'],
                                            played=trial['played'],alternative=trial['alternative'],
                                            played_cp=bad['cp'],alternative_cp=good['cp']))
    print(json.dumps(dict(counts=counts,unique_openings=len(seen),examples=examples),indent=2))

if __name__=='__main__':
    audit([Path(s) for s in sys.argv[1:]])
