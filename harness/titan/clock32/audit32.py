"""Check match identity, freshness and paired scores before combining hosts."""
import json, hashlib, io, sys
from pathlib import Path
import chess, chess.pgn
from combine_hosts import combine

def key(fen):
    return ' '.join(chess.Board(fen).fen().split()[:4])

def verify(folder, names, host, n):
    s=json.loads((folder/'settings.json').read_text())
    assert [p['name'] for p in s['players']]==names
    assert (s['base'],s['inc'],s['hash'],s['nodes'],s['pairs'])==(32000,320,64,0,n)
    assert s['players'][0]['net_sha']=='dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328'
    assert s['players'][1]['net_sha']==('5d58d1a2b54609a5a2a01a7b1798377dfaaa8b5735bbce2e1ae5a684eda5063e' if names[1]=='P14' else s['players'][0]['net_sha'])
    engines={'l':['39e7dbe54bdb24a5fb46e62d887c9383c559f3c5380174b2cb7b67741fa24e27','24d42a81c2db710faaa5870077cdff8035d7fc73bc4e495553335085b9650c00','eb994ec52fd4e13bd4918cef0ecea8c8b8fae57c978b184000491ac38680256b'],
             'm':['eec97399d393123bc5ecee905a6356f8d9ead8d88ead27e6458c64b289ed0fd4','375239bbe12e30fc794d6d9d29a681fe0badd12ec753ca84f30b811d97be91c1','7b0ddca9fa41b094bd7609a68805951abf8799af92fc89274476c669c29a8add']}[host]
    assert [p['engine_sha'] for p in s['players']]==[engines[0],engines[2 if names[1]=='P14' else 1]]
    r=json.loads((folder/'results.json').read_text())
    assert r['identity']==hashlib.sha256((folder/'settings.json').read_bytes()).hexdigest()
    pairs={}
    with (folder/'games.pgn').open() as f:
        while (g:=chess.pgn.read_game(f)) is not None:
            assert not g.errors and set([g.headers['White'],g.headers['Black']])==set(names)
            idx=str(int(g.headers['Round'].split('.')[0])-1)
            assert key(g.headers['FEN'])==key(s['openings'][idx])
            white=g.headers['White']==names[0]
            points={'1/2-1/2':.5,'1-0':float(white),'0-1':float(not white)}[g.headers['Result']]
            assert white not in pairs.setdefault(idx,{})
            pairs[idx][white]=points
    assert all(len(v)==2 for v in pairs.values())
    assert {k:sum(v.values())/2 for k,v in pairs.items()}==r['paired']
    return s['openings']

def main(work, prior, output):
    old=set()
    files=list(prior.rglob('*.pgn'))
    assert files
    for p in files:
        for line in p.read_text().splitlines():
            if line.startswith('[FEN "'): old.add(key(line.split('"')[1]))
    starts=set()
    for host,n in [('m',6),('l',8)]:
        a,b=[verify(work/(host+'32'+suffix),['Round6',name],host,n)
             for suffix,name in [('071','Release071'),('P14','P14')]]
        assert a==b
        fresh=set(map(key,a.values()))
        assert len(fresh)==n and not fresh&starts and not fresh&old, (fresh&starts,fresh&old)
        starts.update(fresh)
    print('Fresh boards:',len(starts),'prior boards:',len(old),'prior files:',len(files))
    for suffix in ('P14','071'):
        combine(work/('m32'+suffix),work/('l32'+suffix),output/suffix)
if __name__=='__main__': main(*map(Path,sys.argv[1:]))
