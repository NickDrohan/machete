"""Offline checks on one small GPU. No promotion output."""
import tempfile
from types import SimpleNamespace
from pathlib import Path
import numpy as np
import torch
from expand import expand
from train_pair import export, digest
from preflight import Wide, preference, verify, route

def step(m,opt,r):
    opt.zero_grad(set_to_none=True)
    loss=preference(m,r)
    loss.backward()
    opt.step()
    return loss.item()

def run(pairs,parent):
    torch.set_num_threads(1)
    torch.manual_seed(641223)
    with np.load(pairs) as z:
        r=torch.tensor(z['rows'][~z['holdout']],device='cuda')
    verify(r.flatten(0,1))
    m=Wide(128,'cuda')
    opt=torch.optim.AdamW(m.parameters(),lr=1e-5,fused=True,weight_decay=0)
    print('first',step(m,opt,r))
    with tempfile.TemporaryDirectory(dir='.') as temp:
        out=Path(temp)
        ck=out/'resume.pt'
        torch.save(dict(model=m.state_dict(),optimizer=opt.state_dict()),ck)
        expected=step(m,opt,r)
        expected_output=m(r.flatten(0,1)).detach()
        state=torch.load(ck,map_location='cpu',weights_only=True,mmap=True)
        m.load_state_dict(state['model'])
        opt.load_state_dict(state['optimizer'])
        del state
        actual=step(m,opt,r)
        torch.testing.assert_close(m(r.flatten(0,1)),expected_output,atol=1e-6,rtol=1e-5)
        assert abs(expected-actual)<1e-6
        print('resume',expected,actual)
        # Run the real 4096-wide writer on a disk-backed parent, bounded GPU memory.
        src=out/'init.nnue'
        with src.open('wb') as stream:
            expand(parent,stream)
        weights=np.memmap(src,dtype='<i2',mode='c',offset=32)
        n=256*768*4096
        class Chunked:
            def __getitem__(self,key):
                assert key==slice(None,-1)
                return self
            def split(self,count):
                for chunk in torch.from_numpy(weights[:n]).view(-1,4096).split(count):
                    yield chunk.cuda().float()/255
        wide=SimpleNamespace(width=4096,table=SimpleNamespace(weight=Chunked()),
              bias=torch.from_numpy(weights[n:n+4096]).float()/255,
              head=torch.from_numpy(weights[n+4096:-16]).reshape(8,2,4096).float()/256,
              offset=torch.from_numpy(weights[-16:].view('<i4')).double()/16646400)
        dst=out/'roundtrip.nnue'
        sha=export(wide,dst)
        assert sha==digest(src)
        print('exact export',dst.stat().st_size,sha)
        del wide,weights

if __name__=='__main__':
    import sys
    run(*sys.argv[1:])
