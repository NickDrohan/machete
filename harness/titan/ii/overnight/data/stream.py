"""Deterministic, bounded-prefetch, resumable CPU replay for the GPU trainer."""
import concurrent.futures as cf
import ctypes as ct
from pathlib import Path
import hashlib, json, os, random, threading, struct
import numpy as np
from .sources import HERE,SOURCE,AUDIT,BOOK,sha,atomic,catalog,check,wait

COLS=68
COUNTERS=["chains","fragments","entries","book","score_marks_outside_book","excluded","held","training",
          "opening","middlegame","endgame","all_score_marks","mark_32767","mark_minus_32768",
          "mover_L","mover_D","mover_W","synthetic_eligible","fragment_entries","blocks",
          "training_chains","held_chains","strong_Q_agrees","strong_Q_opposes"]
NCOUNTS=len(COUNTERS)
LIB=None
LOCK=threading.Lock()
if not __debug__:
    raise RuntimeError("Replay requires verification assertions")

def setup():
    global LIB
    with LOCK:
        if LIB is not None:return
        so=ct.CDLL(str(HERE/"replay.so"))
        V,I=ct.c_void_p,ct.c_int
        so.setup.argtypes=ct.c_char_p,I,ct.c_char_p
        so.replay.argtypes=ct.c_char_p,I,V,I,V,I,V,I,V,I
        check(so.row_bytes()==2*COLS,"rebuild replay.so")
        book=(HERE/"opening.bin").read_bytes()
        check(hashlib.sha256(book).hexdigest()==BOOK and so.setup(book,len(book),b"")==500,"opening inventory")
        LIB=so

def decode(raw,*,marked=True,scores=None,spans=None):
    """marked=True yields all accepted rows, marked=False yields training rows only."""
    if LIB is None: setup()
    if scores is not None:
        assert scores.dtype==np.int16 and scores.ndim==1 and scores.flags.c_contiguous
    if spans is not None:
        assert marked and spans.ndim==2 and spans.shape[1]==27 and spans.dtype==np.uint32 and spans.flags.c_contiguous
    assert 0<len(raw)<16<<20
    out=np.empty((len(raw)*8//5+1,COLS),dtype="i2")
    count=np.zeros(NCOUNTS,"i8")
    n=LIB.replay(raw,len(raw),out.ctypes.data,len(out),count.ctypes.data,
                 1 if marked else 2,None if scores is None else scores.ctypes.data,
                 0 if scores is None else len(scores),None if spans is None else spans.ctypes.data,
                 0 if spans is None else len(spans))
    if n<0:raise ValueError("replay failed: "+hashlib.sha256(raw).hexdigest())
    assert n==count[7]+(count[6] if marked else 0)
    assert count[2]==count[3:8].sum()+count[18]
    assert count[7]==count[8:11].sum()==count[14:17].sum()
    assert count[19]==1 and count[17]<=count[7]
    return out[:n],count

def index(path,expected):
    result=[]
    with path.open("rb") as f:
        while head:=f.read(8):
            tag,size=struct.unpack("<4sI",head)
            check(tag==b"BINP" and 0<size<16<<20,"invalid block")
            result.append((f.tell(),size))
            f.seek(size,1)
        check(f.tell()==expected["bytes"] and len(result)==expected["blocks"],"file framing mismatch")
    return result

def pread(fd,a,n):
    z=os.pread(fd,n,a)
    check(len(z)==n,"short source read")
    return z

def write_npy(file,a):
    file.parent.mkdir(exist_ok=True,parents=True)
    tmp=file.with_name(file.name+".part."+str(os.getpid()))
    with open(tmp,"wb") as f:
        np.save(f,a,allow_pickle=False)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(file)

def signature():
    return {k:sha(HERE/k) for k in ("direct.cpp","chess.hpp","opening.bin","stream.py","corpus.json")}

class Stream:
    def __init__(self,stage,seed=20261224,workers=16,prefetch=64,limit=None):
        setup()
        self.stage=stage
        self.seed=int(seed)
        self.prefetch=int(prefetch)
        assert self.prefetch>=1 and workers>=1
        self.jobs=catalog(stage,limit)
        checkfile=AUDIT/(stage+".json")
        verified=json.loads(checkfile.read_text())
        check(verified["pass"] and verified["jobs"][:len(self.jobs)]==self.jobs,"missing audited sources")
        check(verified["reader"]==signature(),"reader differs from audit")
        self.historic=json.loads((HERE/(stage+"-audit.json")).read_text())[:len(self.jobs)]
        self.total=sum(x["counts"][7] for x in self.historic)
        self.blocks=[]
        self.files=[]
        for i,j in enumerate(self.jobs):
            p=wait(j,timeout=0)
            self.blocks.extend((i,a,n) for a,n in index(p,j))
            self.files.append(p)
        random.Random(self.seed).shuffle(self.blocks)
        self.order=np.array(self.blocks,dtype="<i8")
        self.fingerprint=hashlib.sha256(self.order.tobytes()).hexdigest()
        base=f"{stage}-{seed}" if limit is None else f"{stage}-{seed}-n{limit}"
        self.path=AUDIT/(base+"-coverage.json")
        order=AUDIT/(base+"-blocks.npy")
        if order.exists():
            check(np.array_equal(np.load(order,allow_pickle=False),self.order),"block order changed")
        else:
            write_npy(order,self.order)
        metadata=dict(stage=stage,files=self.jobs,seed=self.seed,reader=verified["reader"],counts=COUNTERS,
                      expected=self.total,blocks=len(self.blocks),order_sha256=self.fingerprint,
                      order_file=order.name,file_sha256=sha(order))
        manifest=AUDIT/(base+"-manifest.json")
        if manifest.exists():
            check(json.loads(manifest.read_text())==metadata,"replay configuration changed")
        else:atomic(manifest,metadata)
        self.fd=[os.open(p,os.O_RDONLY) for p in self.files]
        self.pool=cf.ThreadPoolExecutor(max_workers=workers)

    def read(self,offset):
        i,a,n=self.blocks[offset]
        return decode(pread(self.fd[i],a,n),marked=False)

    def _counts(self,pos,counts):
        assert 0<=pos<=len(self.blocks)
        z=np.zeros((len(self.jobs),NCOUNTS),dtype=np.int64)
        if counts is not None:
            c=np.asarray(counts)
            check(c.dtype.kind in "ui" and c.shape==z.shape and (c>=0).all(),"invalid census")
            z[:]=c
        expected=np.bincount(self.order[:pos,0],minlength=len(z))
        check(np.array_equal(z[:,19],expected),"cursor/census mismatch")
        assert np.array_equal(z[:,2],z[:,3:8].sum(1)+z[:,18])
        assert np.array_equal(z[:,7],z[:,8:11].sum(1)) and np.array_equal(z[:,7],z[:,14:17].sum(1))
        return z

    def stream(self,start=0,counts=None):
        """Yield (next block index, nonheld rows, cumulative census). Resume after consumed blocks."""
        z=self._counts(start,counts)
        pending={}
        try:
            for i in range(start,min(len(self.blocks),start+self.prefetch)):
                pending[i]=self.pool.submit(self.read,i)
            for i in range(start,len(self.blocks)):
                rows,c=pending.pop(i).result()
                j=i+self.prefetch
                if j<len(self.blocks):pending[j]=self.pool.submit(self.read,j)
                z[self.blocks[i][0]]+=c
                yield i+1,rows,z.copy()
        finally:
            for f in pending.values():f.cancel()

    def finish(self,pos,counts):
        z=self._counts(pos,counts)
        complete=pos==len(self.blocks)
        files=[]
        for job,old,row in zip(self.jobs,self.historic,z):
            assert row[19]<=job["blocks"]
            if row[19]==job["blocks"]:
                check(row[:14].tolist()==old["counts"][:14],"historical replay discrepancy "+job["name"])
                check(row[22]>2*row[23],"outcome direction "+job["name"])
            files.append(dict(index=job["index"],name=job["name"],sha256=job["sha256"],
                              counts=dict(zip(COUNTERS,row.tolist()))))
        if complete:
            assert z[:,7].sum()==self.total
        result=dict(complete=complete,stage=self.stage,seed=self.seed,cursor=int(pos),
                    order_sha256=self.fingerprint,blocks=len(self.blocks),files=files,
                    totals=dict(zip(COUNTERS,z.sum(0).tolist())))
        atomic(self.path,result)
        return result

    def close(self):
        self.pool.shutdown(wait=True,cancel_futures=True)
        for fd in self.fd:os.close(fd)
        self.fd.clear()

    def __enter__(self):return self
    def __exit__(self,*args):self.close()
