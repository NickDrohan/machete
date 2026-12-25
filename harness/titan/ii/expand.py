"""Lossless checkpoint 36 -> Titan II initialization. Stream one feature bank at a time."""
import argparse, hashlib, os, struct
from pathlib import Path
import numpy as np

SHA = 'dc45eb24b4402768ff4ee57f94ebd0cda57fcaab7925aff46156a22095dbc328'
HEADER = struct.pack('<8s6I', b'MCHTITN2', 256*768, 4096, 255, 64, 150, 8)

def expand(path, dst):
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SHA:
            raise ValueError('wrong parent')
    f = np.memmap(path, mode='r', dtype='<i2', offset=32)
    n = 128*768*2048
    w = f[:n].reshape(8,16,768,2048)
    bias = f[n:n+2048]
    out = f[n+2048:-16].reshape(8,2,2048)
    dst.write(HEADER)
    for phase in range(8):
        for band in (0,1,2,2,3,3,3,3):
            for file in range(4):
                bank = w[phase,band*4+file]
                dst.write(np.concatenate((bank,bank),axis=1).tobytes())
    dst.write(bias.tobytes()*2)
    # Preserve integer scores while breaking gradient symmetry.
    left = out//2 + np.random.default_rng(641223).integers(-3,4,out.shape,dtype=np.int16)
    dst.write(np.concatenate((left,out-left),axis=2).astype('<i2').tobytes())
    dst.write(f[-16:].tobytes())

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('parent',type=Path)
    p.add_argument('target',type=Path)
    args = p.parse_args()
    tmp = args.target.with_suffix('.partial')
    with tmp.open('xb') as dst:
        expand(args.parent,dst)
        assert dst.tell() == 64 + (256*768+17)*4096*2
        dst.flush()
        os.fsync(dst.fileno())
    os.link(tmp,args.target)
    tmp.unlink()
