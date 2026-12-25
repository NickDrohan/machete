"""Compare completed and interrupted work on identical clock-game positions."""
import sys, json, re, hashlib, random
from contextlib import ExitStack
from pathlib import Path
import chess, chess.pgn
from arena_v import Engine, player

class Diagnostic(Engine):
    def until(self,prefix,secs=60):
        lines=super().until(prefix,secs)
        if prefix=='bestmove ':
            totals=[int(l.split()[2]) for l in lines if l.startswith('info nodes ')]
            assert len(totals)==1, totals
            self.total=totals[0]
            self.trace=[re.sub(r' (time|nps) [0-9]+','',l) for l in lines
                        if l.startswith(('info depth ','bestmove '))]
        return lines

def replay(titan, p14, pgn, out, *variants):
    games=[]
    with open(pgn) as f:
        while (g:=chess.pgn.read_game(f)) is not None:
            assert not g.errors
            if not g.headers['Round'].endswith('.1'): continue
            b=g.board()
            line=[]
            for i,m in enumerate(g.mainline_moves()):
                if i>=8 and i%2==0 and b.legal_moves.count()>1: line.append(b.fen())
                b.push(m)
            if len(line)>=12: games.append((g.headers['Round'],line[:12]))
    games=sorted(games)[:6]
    assert len(games)>=4
    names=['stock','release','six',*variants]
    ext='.exe' if sys.platform=='win32' else ''
    manifest={}
    rows=[]
    with ExitStack() as stack:
        bots={}
        for n in names:
            exe=Path(('count-' if n=='stock' else 'diag-')+n+ext)
            spec=player(Path(p14 if n=='stock' else titan),exe,n,[])
            assert spec['net_sha']==('5d58d1a2b54609a5a2a01a7b1798377dfaaa8b5735bbce2e1ae5a684eda5063e' if n=='stock' else 'dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328')
            manifest[n]=spec['engine_sha']
            e=Diagnostic(spec,dict(hash=64,allow_hidden=False))
            stack.callback(e.close)
            bots[n]=e
        failed=set()
        for game,line in games:
            for e in bots.values(): e.reset()
            for fen in line:
                for n,e in bots.items():
                    m,ns,last,d=e.go('position fen '+fen,'nodes 40000',10)
                    assert chess.Move.from_uci(m) in chess.Board(fen).legal_moves and e.total>=last>0
                    if n not in ('stock','release') and (e.trace,e.total)!=(bots['release'].trace,bots['release'].total):
                        print('mismatch',n,game,fen,flush=True)
                        failed.add(n)
        assert 'six' not in failed
        names=[n for n in names if n not in failed]
        print('trace',12*len(games),names,flush=True)
        for r in range(2):
            for j,(game,line) in enumerate(games):
                for n in names: bots[n].reset()
                for k,fen in enumerate(line):
                    i=(k+j)%len(names)
                    order=names[i:]+names[:i]
                    row={}
                    for n in (order[::-1] if r else order):
                        e=bots[n]
                        m,ns,last,d=e.go('position fen '+fen,'movetime 200',10)
                        assert e.total>=last>0 and chess.Move.from_uci(m) in chess.Board(fen).legal_moves
                        row[n]=[ns,e.total,last,d,m]
                    rows.append([r,game,k,row])
                print(r,game,flush=True)
            Path(out).write_text(json.dumps(dict(manifest=manifest,games=games,rows=rows,failed=sorted(failed))))
    rng=random.Random(641223)
    def totals(n,j):
        a=[v[n] for _,game,_,v in rows if game==j]
        return sum(x[1] for x in a),sum(x[0] for x in a)
    table={n:[totals(n,j) for j,_ in games] for n in names}
    def rate(n,ix):
        t=table[n]
        return 1e9*sum(t[i][0] for i in ix)/sum(t[i][1] for i in ix)
    full=range(len(games))
    samples=[rng.choices(full,k=len(games)) for _ in range(10000)]
    for n in names:
        arr=sorted(rate(n,s)/rate('six',s) for s in samples)
        print(n,round(rate(n,full)),round(rate(n,full)/rate('six',full),5),round(arr[249],5),round(arr[9749],5))
if __name__=='__main__': replay(*sys.argv[1:])
