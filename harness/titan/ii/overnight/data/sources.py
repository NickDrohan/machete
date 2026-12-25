"""Content-addressed, restartable reads of the 17 pinned BT4 histfix files."""
import concurrent.futures as cf
from pathlib import Path
import fcntl, hashlib, json, os, shutil, time
import http.client as client
import urllib.request as http

HERE=Path(__file__).resolve().parent
SOURCE=Path(os.getenv("TITAN_SOURCES","/workspace/sources"))
AUDIT=Path(os.getenv("TITAN_AUDIT","data_audit"))
BOOK="5c0227683c10c18758488d01567d1b480ef81e7e08797206d4e8dcc40fca15ff"

def check(condition,message):
    if not condition:
        raise ValueError(message)

def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def atomic(p,obj):
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_name(p.name+".part."+str(os.getpid()))
    with open(tmp,"w") as f:
        json.dump(obj,f,indent=2,sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(p)

def catalog(stage,limit=None):
    assert __debug__
    check(stage in ("t91","bt4"),"unknown dataset")
    all_jobs=json.loads((HERE/"corpus.json").read_text())
    subset,tag,repo,rev=(all_jobs[:11],"T91-BT4","t91-lgs","5c34f693aefa0596437c4d56c7a4d18d97e5a93a") if stage=="t91" else (all_jobs[11:17],"T80-BT4","test80-bt4-relabel","9945c84208fed94cc3ff7b6c19fdcc60d56f3ce1")
    history=json.loads((HERE/(stage+"-audit.json")).read_text())
    check(len(subset)==len(history)==(11 if stage=="t91" else 6),"source count")
    check(len(set(x["sha256"] for x in subset))==len(subset),"duplicate source")
    check(sum(x["counts"][7] for x in history)==(8103615530 if stage=="t91" else 17622856272),"historic denominator")
    for i,(item,expect) in enumerate(zip(subset,history)):
        name=item["name"]
        check(item["source"]==tag and name==expect["name"] and name==Path(name).name,"wrong source")
        check(name.endswith(".v6.relabel-BT4-tf13tune-histfix.q.binpack"),"unexpected labels")
        check(item["url"].startswith(f"https://huggingface.co/datasets/xushawn/{repo}/resolve/{rev}/") and item["url"].endswith("/"+name),"untrusted URL")
        check(len(item["sha256"])==64 and item["bytes"]>0,"malformed source")
        item.update(index=expect["index"],blocks=expect["blocks"])
    if limit is not None:
        check((stage=="bt4" and 1<=limit<=6) or (stage=="t91" and limit==11),"only a T80 prefix is configurable")
    return subset[:limit]

def stamp(j):
    return AUDIT/"verified"/(j["sha256"]+".json")

def identity(j):
    p=SOURCE/j["name"]
    s=p.stat()
    check(s.st_size==j["bytes"] and p.is_file() and not p.is_symlink(),"source changed")
    return dict(name=p.name,bytes=s.st_size,sha256=j["sha256"],inode=s.st_ino,mtime_ns=s.st_mtime_ns)

def wait(j,timeout=None):
    if timeout is None:
        timeout=int(os.getenv("TITAN_WAIT_SECONDS","7200"))
    t0=time.monotonic()
    done=stamp(j)
    while not done.exists():
        if time.monotonic()-t0>timeout:
            raise TimeoutError("Source not verified: "+j["name"])
        time.sleep(2)
    check(json.loads(done.read_text())==identity(j),"source receipt mismatch")
    return SOURCE/j["name"]

def get(j):
    name=j["name"]
    path=SOURCE/name
    part=SOURCE/(name+".part")
    size=j["bytes"]
    with open(SOURCE/(name+".lock"),"a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        check(not path.is_symlink() and not part.is_symlink(),"symlink at destination")
        if path.exists():
            check(path.stat().st_size==size and sha(path)==j["sha256"],"existing source mismatch")
        else:
            for i in range(12):
                try:
                    start=part.stat().st_size if part.exists() else 0
                    check(0<=start<=size,"out-of-bounds partial")
                    if start<size:
                        reserve=int(os.getenv("DISK_RESERVE","5000000000"))
                        if shutil.disk_usage(SOURCE).free<size-start+reserve:
                            raise RuntimeError("insufficient scratch")
                        headers={"Range":f"bytes={start}-","Accept-Encoding":"identity"}
                        url=j["url"]+("?download=true" if i%2 else "")
                        with http.urlopen(http.Request(url,headers=headers),timeout=90) as src:
                            if src.status==206:
                                check(src.headers["Content-Range"]==f"bytes {start}-{size-1}/{size}","range mismatch")
                            elif src.status==200:
                                start=0
                            else:
                                raise OSError("network response")
                            with open(part,"ab" if start else "wb") as f:
                                for block in iter(lambda:src.read(4<<20),b""):
                                    f.write(block)
                                    check(f.tell()<=size,"oversized source")
                                f.flush()
                                os.fsync(f.fileno())
                    if part.stat().st_size!=size:
                        raise OSError("short transfer")
                    if sha(part)!=j["sha256"]:
                        # Keep no untrusted content in a resumable prefix. Only our partial is reset.
                        with open(part,"wb"):
                            pass
                        raise OSError("checksum mismatch")
                    part.replace(path)
                    break
                except (OSError,client.HTTPException) as e:
                    print("RETRY",name,i,type(e).__name__,flush=True)
                    if i==11:
                        raise RuntimeError("could not fetch "+name) from None
                    time.sleep(min(75,2**i))
        path.chmod(0o444)
        atomic(stamp(j),identity(j))
        print("VERIFIED",j["index"],size,j["sha256"],name,flush=True)

def fetch(stage,workers,limit=None):
    SOURCE.mkdir(exist_ok=True,parents=True)
    jobs=catalog(stage,limit)
    AUDIT.mkdir(exist_ok=True,parents=True)
    print("FETCH",stage,len(jobs),sum(j["bytes"] for j in jobs),"bytes",flush=True)
    with cf.ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(get,jobs))
    atomic(AUDIT/(stage+"-sources.json"),jobs)
    print("FETCHED",stage,len(jobs),flush=True)
