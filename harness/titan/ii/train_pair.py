"""Single-node, two independent ablation arms. Run with torchrun --standalone --nproc-per-node=2."""
import argparse, hashlib, json, os, time
from pathlib import Path
import numpy as np
import torch
from preflight import Wide, verify, preference, HEADER

def digest(p):
    with open(p,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

@torch.no_grad()
def export(m,path):
    assert m.width==4096
    tmp = path.with_suffix('.writing')
    with tmp.open('wb') as f:
        f.write(HEADER)
        for data,scale,fmt in ((m.table.weight[:-1],255,'<i2'),(m.bias,255,'<i2'),
                                (m.head,256,'<i2'),(m.offset,16646400,'<i4')):
            for chunk in data.split(4096):
                # Check quantized integers. Titan's 1.98 cap rounds to 505/255.
                q=(chunk*scale).round()
                limit=507 if fmt=='<i2' else 2**31-128
                if not torch.isfinite(q).all() or q.abs().max()>limit:
                    raise ValueError('unsafe quantization')
                q.cpu().numpy().astype(fmt).tofile(f)
        assert f.tell()==64+(256*768+17)*4096*2
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)
    return digest(path)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--net',type=Path,required=True)
    p.add_argument('--anchors',type=Path,required=True)
    p.add_argument('--pairs',type=Path,nargs='+',required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--batch',type=int,default=16384)
    p.add_argument('--window',type=int,default=256)
    p.add_argument('--steps',type=int,required=True)
    a=p.parse_args()
    rank=int(os.environ['LOCAL_RANK'])
    assert rank in (0,1) and int(os.environ['WORLD_SIZE'])==2
    assert a.batch>0 and a.steps>0 and a.window>0
    torch.cuda.set_device(rank)
    torch.manual_seed(641223)
    device=torch.device('cuda',rank)
    root=a.out/('preference' if rank else 'control')
    root.mkdir(parents=True,exist_ok=True)
    x=np.load(a.anchors,mmap_mode='r')
    assert x.shape[1:]==(68,) and x.dtype==np.int16 and len(x)>=a.steps*a.batch
    # Supply pre-shuffled train-only positions. Keep every opening group in one split.
    samples=[]
    games=set()
    for file in a.pairs:
        with np.load(file) as z:
            ids=set(z['games'].tolist())
            assert not games.intersection(ids)
            games.update(ids)
            samples.append(z['rows'][~z['holdout']])
    pairs=torch.tensor(np.concatenate(samples),device=device)
    assert len(pairs)>0
    verify(pairs.flatten(0,1))
    config=dict(rank=rank,batch=a.batch,net=digest(a.net),data=digest(a.anchors),
                pairs=[digest(f) for f in a.pairs],code=[digest(Path(__file__).with_name(n))
                for n in ('train_pair.py','preflight.py','expand.py')])
    m=Wide(4096,device,a.net)
    opt=torch.optim.AdamW(m.parameters(),lr=1e-5,fused=True,weight_decay=0)
    ck=root/'resume.pt'
    first=0
    if ck.exists():
        state=torch.load(ck,map_location='cpu',weights_only=True,mmap=True)
        assert state['config']==config
        m.load_state_dict(state['model'])
        opt.load_state_dict(state['optimizer'])
        first=state['step']
        del state
    start=time.monotonic()
    for i in range(first,a.steps):
        r=torch.tensor(x[i*a.batch:(i+1)*a.batch],device=device)
        verify(r)
        opt.zero_grad(set_to_none=True)
        base=(m(r).sigmoid()-(.5+r[:,64].float()/64000)).square().mean()
        loss=base
        if rank:
            size=min(len(pairs),256)
            selected=pairs[(torch.arange(size,device=device)+i*size)%len(pairs)]
            loss=base+.1*preference(m,selected)
        if not torch.isfinite(loss):
            raise ValueError('bad loss')
        loss.backward()
        opt.step()
        step=i+1
        if step%a.window==0 or step==a.steps:
            net=root/f'window-{step}.nnue'
            sha=export(m,net)
            tmp=root/'resume.writing'
            torch.save(dict(config=config,step=step,model=m.state_dict(),optimizer=opt.state_dict()),tmp)
            tmp.replace(ck)
            report=dict(config=config,step=step,elapsed=time.monotonic()-start,start_step=first,
                        base=float(base),loss=float(loss),sha=sha,peak=torch.cuda.max_memory_allocated())
            net.with_suffix('.json').write_text(json.dumps(report,indent=2))
            print(json.dumps(report),flush=True)

if __name__=='__main__':
    main()
