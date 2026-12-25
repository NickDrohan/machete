"""Offline matched-neuron compression for split-initialized Titan II only."""
import numpy as np, sys,hashlib,struct,os,json
from pathlib import Path
from expand import HEADER
from data.sources import atomic
def project(src,dst):
    src=Path(src); dst=Path(dst)
    assert src.stat().st_size==1610752064 and src.open('rb').read(32)==HEADER
    f=np.memmap(src,dtype='<i2',mode='r',offset=32)
    size=256*768*4096
    w=f[:size].reshape(256,768,2,2048)
    bias=f[size:size+4096].reshape(2,2048)
    head=f[size+4096:-16].reshape(8,2,2,2048)
    h=head.sum(2,dtype=np.int32)
    assert abs(h).max()<=1014
    same=0;diff=0
    tmp=dst.with_suffix('.part')
    with tmp.open('wb') as out:
        out.write(struct.pack('<8s6I',b'MCHTWIN2',256*768,2048,255,64,150,8))
        for bank in w:
            a,b=bank[:,0],bank[:,1]
            same+=int((a==b).sum())
            diff+=int(np.abs(a-b).sum())
            np.rint((a.astype(np.float32)+b)*.5).astype('<i2').tofile(out)
        np.rint(bias.mean(0)).astype('<i2').tofile(out)
        h.astype('<i2').tofile(out)
        f[-16:].tofile(out)
        out.flush();os.fsync(out.fileno())
    meta=dict(parent=str(src),equal_fraction=same/(size//2),mean_abs_diff=diff/(size//2),
              sha=hashlib.file_digest(tmp.open('rb'),'sha256').hexdigest())
    tmp.replace(dst)
    atomic(dst.with_suffix('.json'),meta)
    print(meta,flush=True)
if __name__=='__main__':
    project(*sys.argv[1:])
