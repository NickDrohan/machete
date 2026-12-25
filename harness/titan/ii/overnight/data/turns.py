"""Accept only a legal history from the initial position with a witnessed book exit."""
from pathlib import Path
import hashlib, chess, chess.polyglot, struct, collections, json, sys
from contextlib import closing
from . import leela
BOOK_SHA='5c0227683c10c18758488d01567d1b480ef81e7e08797206d4e8dcc40fca15ff'
def book():
    p=Path(__file__).resolve().parent/'opening.bin'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==BOOK_SHA
    return chess.polyglot.open_reader(str(p))
def bank(ply,exit_ply):
    if exit_ply is None or exit_ply<1 or ply<exit_ply:
        raise ValueError('no witnessed post-book turn')
    return min(8,(ply-exit_ply)//32)
def decode_games(data,stats):
    # Unlike leela.games, preserve chain boundaries, initial absolute ply and clocks.
    off=0
    while off<len(data):
        assert off+34<=len(data)
        p=data[off:off+32]
        n=int.from_bytes(data[off+32:off+34],'big')
        off+=34
        absolute=int.from_bytes(p[28:30],'big')&16383
        b,move,score,result=leela.read_stem(p)
        bits=leela.Bits(data,off)
        initial=(absolute==0 and b.fen()==chess.STARTING_FEN)
        stats['chains']+=1
        if not initial:stats['no_start']+=1
        for k in range(n+1):
            if k:
                b.push(move)
                move=leela.next_move(b,bits)
                score=leela.int16(-score+leela.unsigned_to_signed(bits.vle16()))
                result=-result
            if initial:
                if b.ply()!=k or not b.is_legal(move):raise ValueError('broken history')
                yield k,b,move,score,result
        if n:off=bits.end()
    assert off==len(data)
def locate(b,opening,prior):
    if prior is not None:return prior
    if next(opening.find_all(b),None) is not None:return None
    if b.ply()<1:raise ValueError('opening does not include the initial position')
    return b.ply()
def exact(data,opening,stats):
    exit_ply=None
    for ply,b,move,score,result in decode_games(data,stats):
        if not ply:exit_ply=None
        exit_ply=locate(b,opening,exit_ply)
        if exit_ply is None:stats['book']+=1;continue
        if abs(score)>32000:stats['unlabelled']+=1;continue
        if b.is_check() or b.is_game_over():stats['excluded']+=1;continue
        lane=bank(ply,exit_ply)
        stats['lane'+str(lane)]+=1
        yield lane,exit_ply,b,score,result
def chunks(f):
    while tag:=f.read(8):
        assert len(tag)==8 and tag[:4]==b'BINP'
        n=int.from_bytes(tag[4:8],'little')
        assert 0<n<16*2**20
        raw=f.read(n)
        if len(raw)!=n:raise EOFError()
        yield raw
def test():
    for first in (1,2,5,16,31):
        for i in range(1,9):
            assert bank(first+32*i-1,first)==i-1 and bank(first+32*i,first)==i
        assert bank(first+1024,first)==8
        for bad in (None,0,first+1):
            try:bank(first,bad)
            except ValueError:pass
            else:raise AssertionError('invalid exit passed')
    stats=collections.Counter()
    with book() as opening:
        for path in sorted(Path('data').glob('*histfix.q.binpack.sample')):
            with path.open('rb') as f:
                raw=next(chunks(f))
            seen=set()
            for lane,exit_ply,b,score,result in exact(raw,opening,stats):
                if lane not in seen:
                    history=chess.Board()
                    edge=None
                    for move in b.move_stack:
                        if edge is None and not list(opening.find_all(history)):edge=history.ply()
                        assert history.is_legal(move)
                        history.push(move)
                    if edge is None and not list(opening.find_all(history)):edge=history.ply()
                    assert edge==exit_ply and history.fen()==b.fen()
                    full=(len(b.move_stack)-exit_ply)//2+1
                    assert lane==min(8,(full-1)//16)
                    seen.add(lane)
            print(path.name[:18],dict(stats),flush=True)
    Path('samples.json').write_text(json.dumps(stats,indent=1))
if __name__=='__main__':test()
