"""Run on an offline worker after training and the two independent matches."""
from pathlib import Path
import json, sys
import chess
import numpy as np
from titan_parity import sha
from arena_v import report, atomic

def audit(root, tests):
    load=lambda path: json.loads(path.read_text())
    manifest=load(root/'manifest.json')
    training=load(root/'training.json')
    ledger=load(root/'ledger.json')
    assert sha(root/'child.nnue')==training['child']
    assert manifest['spec']['net_sha']==training['parent']
    assert len(ledger)==len(manifest['openings'])==len(set(x['game'] for x in ledger))
    with np.load(root/'examples.npz') as x:
        assert len(x['game'])==training['positions']
        for entry in ledger:
            g=entry['game']
            assert sha(root/(g+'.json'))==entry['sha256']
            mask=x['game']==int(g)
            assert mask.sum()==entry['samples']
            if entry['reason']=='CHECKMATE':
                assert mask.any() and (abs(x['y'][mask])==1).all()
                assert abs(x['weight'][mask].sum()-1)<1e-6
            else: assert (x['y'][mask]==0).all()
    def starts(m):
        keys={' '.join(chess.Board(f).fen().split()[:4]) for f in m['openings'].values()}
        assert len(keys)==len(m['openings'])
        return keys
    used=starts(manifest)
    result={}
    for path in tests:
        metrics, cfg=report(path)
        assert metrics['complete']
        assert [s['net_sha'] for s in cfg['players']]==[training['child'],training['parent']]
        assert all(s['engine_sha']==training['engine'] for s in cfg['players'])
        new=starts(cfg)
        assert not new&used
        used.update(new)
        result[path.name]={k:metrics[k] for k in ('wdl','ci','paired','score','termination','flags','identity')}
        result[path.name].update({k:cfg[k] for k in ('nodes','base','inc','hash','start','pairs','seed','book')})
    atomic(root/'audit.json',dict(training=training,tests=result,unique_starts=len(used),ledger=sha(root/'ledger.json')))
    print('Verified',len(ledger),'games and',len(used),'distinct starts')
if __name__=='__main__': audit(Path(sys.argv[1]),list(map(Path,sys.argv[2:])))
