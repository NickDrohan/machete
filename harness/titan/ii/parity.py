"""Compare complete fixed-work UCI trees after doubling width and splitting zones."""
import json, shutil, tempfile
from pathlib import Path
from expand import expand
from self1 import Record
import arena_v as a

def run(exe, net, fens):
    engine = Record(a.player(Path(net),Path(exe),'test',[]),dict(hash=32,allow_hidden=False))
    rows = []
    try:
        for fen in fens:
            engine.reset()
            move, _, nodes, depth = engine.go('position '+fen,'nodes 20000',60)
            rows.append((move,nodes,depth,engine.score))
    finally:
        engine.close()
    return rows

if __name__ == '__main__':
    fens = ['startpos','fen 4k3/ppp5/8/3pP3/8/8/PP6/4K3 w - d6 0 1',
            'fen 4k3/P7/8/8/8/8/7p/4K3 w - - 0 1','fen 8/8/3k4/8/3K4/4P3/8/8 b - - 0 1']
    for path in sorted(Path('tii-mac').glob('[0-9]*.json'))[:16]:
        rec = json.loads(path.read_text())
        for i in (0,len(rec['moves'])//2):
            fens.append('fen '+rec['fen']+(' moves '+' '.join(m[0] for m in rec['moves'][:i]) if i else ''))
    net = 'old/net-036.nnue'
    ref = run('./official071',net,fens)
    if shutil.disk_usage('.').free < 2700000000:
        raise RuntimeError('insufficient temporary space')
    with tempfile.TemporaryDirectory(dir='.') as d:
        path = Path(d)/'expanded.nnue'
        with path.open('xb') as f:
            expand(net,f)
        child = run('tii-build/out/darwin-x86_64/release/bin/machete',path,fens)
    for fen, x, y in zip(fens,ref,child):
        if x != y:
            print(fen,x,y)
    print('identical',sum(x==y for x,y in zip(ref,child)),len(ref))
    assert child == ref
