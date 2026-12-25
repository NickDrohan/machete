"""Check real-row provenance, prefix splits, outcomes, BT4 marks and perspective from source bytes."""
import collections, concurrent.futures as cf
import hashlib, json, os, random
from pathlib import Path

import chess
import numpy as np
from . import turns
from .sources import HERE,AUDIT,check,catalog,sha,wait,atomic
from .stream import setup,index,pread,decode,signature,write_npy,COUNTERS

def move_code(b,m):
    f,t=m.from_square,m.to_square
    tag=0
    if b.is_castling(m):
        tag=3<<14
        t=(f&56)+(7 if t>f else 0)
    elif b.is_en_passant(m):
        tag=2<<14
    elif m.promotion:
        tag=(1<<14)|((m.promotion-chess.KNIGHT)<<12)
    return tag|(f<<6)|t

def verify_groups(spans,rows):
    # Rehash the emitted first up-to-24 moves independently, using uint64 wrap.
    groups=0
    before=0
    for s in spans:
        a,b,n=map(int,s[:3])
        assert a==before and a<=b<=len(rows) and 0<n<=24
        key=0xcbf29ce484222325
        for move in s[3:3+n].tolist():
            assert move
            key=((key^move)*1099511628211)&0xffffffffffffffff
        held=int(((key^(key>>32))&1023)==0)
        assert (rows[a:b,67]==held).all()
        groups+=int(held and b>a)
        before=b
    assert before==len(rows)
    return groups

def features(b):
    ids=[]
    for color in (b.turn,not b.turn):
        flip=(0 if color else 56)^(7 if b.king(color)&4 else 0)
        perspective=[64*(b.piece_type_at(s)-1+6*(b.color_at(s)!=color))+(s^flip) for s in chess.scan_forward(b.occupied)]
        ids+=perspective+[768]*(32-len(perspective))
    return ids

def eligible_reverse(b):
    if b.halfmove_clock>=98 or b.has_legal_en_passant():return False
    other=b.copy(stack=False)
    other.push(chess.Move.null())
    return not other.is_check() and bool(other.legal_moves)

def compare(raw,probes,source_index,block,n=5000):
    scores=np.empty(n,dtype="i2")
    spans=np.zeros((len(raw)//34+1,27),dtype="u4")
    rows,c=decode(raw,scores=scores,spans=spans)
    assert c[2]-c[18]>=n
    spans=spans[:c[0]-c[1]]
    assert verify_groups(spans,rows)==c[21]
    compact,other=decode(raw,marked=False)
    assert np.array_equal(other,c)
    assert np.array_equal(rows[rows[:,67]==0],compact)
    assert len(compact)==c[7] and not compact[:,67].any()
    del compact
    chain=-1
    good=bad=marks=idx=prefix=0
    stats=collections.Counter()
    with turns.book() as opening:
        for i,(k,b,m,q,result) in enumerate(turns.decode_games(raw,stats)):
            if i==n:break
            if not k:
                exit_ply=None
                chain+=1
                assert spans[chain,0]==idx
            assert q==int(scores[i]) and result in (-1,0,1)
            if k<24:
                assert k<int(spans[chain,2]) and move_code(b,m)==int(spans[chain,3+k])
                prefix+=1
            if abs(q)>32000:marks+=1
            elif abs(q)>12000 and result:
                good+=q*result>0
                bad+=q*result<0
            exit_ply=turns.locate(b,opening,exit_ply)
            if exit_ply is None or abs(q)>32000 or b.is_check() or b.is_game_over():continue
            r=rows[idx]
            pieces=chess.popcount(b.occupied)
            phase=(0 if pieces>=28 else 1) if b.queens else 2
            packed=pieces+64*bool(b.queens)+128*(result+1)+512*eligible_reverse(b)
            assert int(r[64])==q and int(r[65])==phase and int(r[66])==packed,(idx,k,q,phase,packed,r[64:])
            assert r[:64].tolist()==features(b)
            assert 0<=.5+q/64000<=1
            king=b.king(b.turn)^(0 if b.turn else 56)
            key=(phase,(pieces-2)//4,king//8)
            if key not in probes and len(probes)<64:
                probes[key]=dict(index=source_index,block=block,ordinal=idx,fen=b.fen(en_passant="fen"),
                                 uci=" ".join(z.uci() for z in b.move_stack),
                                 q=q,result=result,first_exit=exit_ply,ply=k,features=r.tolist())
            idx+=1
    assert i>=n-1 and idx>0 and prefix>0
    return dict(block=block,sha256=hashlib.sha256(raw).hexdigest(),raw_scores=n,
                matched_rows=idx,score_marks=marks,prefix_moves=prefix,positive=good,negative=bad,
                groups=int(len(spans)),held_groups=int(c[21]),held_rows=int(c[6]))

def sample_job(job):
    setup()
    ix=job["index"]
    p=wait(job)
    addresses=index(p,job)
    order=list(range(len(addresses)))
    random.Random(124881+ix).shuffle(order)
    compared=[]
    probes={}
    totals=np.zeros(len(COUNTERS),dtype="i8")
    held=[]
    sample=[]
    with p.open("rb") as f:
        for j in order:
            raw=pread(f.fileno(),*addresses[j])
            x,c=decode(raw)
            totals+=c
            sample.append(j)
            held.append(x[x[:,67]==1])
            if len(compared)<2 and c[6] and c[7]>5000 and c[2]-c[18]>5000:
                compared.append(compare(raw,probes,ix,j))
            if len(sample)>=32 and len(compared)==2:
                break
    check(len(compared)==2 and totals[6]>0,"no usable split "+p.name)
    check(sum(z["score_marks"] for z in compared)>0,"no score marks observed "+p.name)
    check(sum(z["positive"] for z in compared)>2*sum(z["negative"] for z in compared),"raw mover sign "+p.name)
    check(totals[22]>2*totals[23] and min(totals[14:17])>0,"outcome polarity "+p.name)
    val=np.concatenate(held)
    assert len(val)==totals[6] and (val[:,67]==1).all() and np.abs(val[:,64].astype("i4")).max()<=32000
    print("AUDITED",ix,len(val),len(probes),totals[14:17].tolist(),totals[22:].tolist(),flush=True)
    return dict(index=ix,blocks=sample,comparisons=compared,counts=dict(zip(COUNTERS,totals.tolist()))),val,list(probes.values())

def smoke():
    setup()
    with (HERE/"sample.binpack").open("rb") as f:
        raw=next(turns.chunks(f))
    probes={}
    rec=compare(raw,probes,-1,0,n=10000)
    assert rec["score_marks"]>0 and rec["positive"]>2*rec["negative"] and rec["held_groups"]>0
    rows,c=decode(raw)
    assert set(rows[:,65])=={0,1,2}
    print("SMOKE PASSED",json.dumps(rec),flush=True)

def audit(stage,workers=4,limit=None):
    jobs=catalog(stage,limit)
    AUDIT.mkdir(exist_ok=True,parents=True)
    records=[]
    vals=[]
    probes=[]
    with cf.ProcessPoolExecutor(max_workers=workers) as pool:
        for rec,val,examples in pool.map(sample_job,jobs):
            records.append(rec)
            vals.append(val)
            probes.extend(examples)
    val=np.concatenate(vals)
    np.random.default_rng(817224).shuffle(val,axis=0)
    assert (val[:,67]==1).all() and set(val[:,65])=={0,1,2}
    path=AUDIT/(stage+".npy")
    write_npy(path,val)
    witness=AUDIT/(stage+".jsonl")
    tmp=witness.with_suffix(".jsonl.part")
    with tmp.open("w") as f:
        for item in probes:
            f.write(json.dumps(item,separators=(",",":"))+"\n")
    tmp.replace(witness)
    report=dict(jobs=jobs,sampled=records,reader=signature(),
                val_rows=len(val),validation_sha256=sha(path),probes=len(probes),
                probes_sha256=sha(witness),source_seed="124881 + file index",val_seed=817224,
                q="mover 0.5 + raw_Q / 64000",hold="first up-to-24 moves FNV1a folded and masked to 10 bits, bucket 0",
                independent_reader={k:sha(HERE/k) for k in ("leela.py","turns.py","audit.py")})
    report["pass"]=True
    atomic(AUDIT/(stage+".json"),report)
    print("PASS",stage,len(records),len(val),len(probes),report["validation_sha256"],flush=True)
