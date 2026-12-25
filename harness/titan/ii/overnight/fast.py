"""Independent control and preference arms. Diagnostic optimizer steps only."""
import argparse, json, os, time
from pathlib import Path
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
from expand import HEADER

def route(r):
    x = r[:,:64].reshape(-1,32).long()
    n = r[:,66].long() & 63
    queens = (r[:,66] & 64)!=0
    material = torch.where(queens,(n<28).long()+(n<24)+(n<19),
                           4+(n<20).long()+(n<14)+(n<9))
    king = torch.where((x>=320)&(x<384),x-320,0).sum(1)
    bank = material.repeat_interleave(2)*32 + (king//8)*4 + king%8
    return torch.where(x==768,256*768,bank[:,None]*768+x), (n-2)//4

def verify(r):
    x = r[:,:64].reshape(-1,32).long()
    k = (x>=320)&(x<384)
    n = r[:,66].long()&63
    assert ((x>=0)&(x<=768)).all() and (k.sum(1)==1).all() and (x[k]%8<4).all()
    assert ((n>=2)&(n<=32)).all() and ((x!=768).sum(1)==n.repeat_interleave(2)).all()
    assert (((x//64==4)|(x//64==10)).any(1)==((r[:,66]&64)!=0).repeat_interleave(2)).all()
    assert (r[:,64].long().abs()<=32000).all()

class Wide(nn.Module):
    def __init__(self,width,dev,net=None):
        super().__init__()
        self.width = width
        self.table = nn.EmbeddingBag(256*768+1,width,mode='sum',padding_idx=256*768,device=dev)
        self.bias = nn.Parameter(torch.full((width,),.1,device=dev))
        self.head = nn.Parameter(torch.empty(8,2,width,device=dev))
        self.offset = nn.Parameter(torch.zeros(8,device=dev))
        with torch.no_grad():
            self.table.weight.uniform_(-.02,.02)
            self.table.weight[-1].zero_()
            self.head.uniform_(-.015,.015)
            if net:
                assert width==4096
                with open(net,'rb') as f:
                    assert f.read(32)==HEADER
                    for dst,scale,dt in [(self.table.weight[:-1],255,'<i2'),(self.bias,255,'<i2'),
                                         (self.head,256,'<i2'),(self.offset,16646400,'<i4')]:
                        arr = np.fromfile(f,dtype=dt,count=dst.numel()).reshape(dst.shape)
                        dst.copy_(torch.from_numpy(arr)).div_(scale)
                    assert not f.read(1)

    def forward(self,r):
        ids,h = route(r)
        from grouped2 import transform
        banks=ids.min(1).values//768
        local=torch.where(ids==196608,768,ids%768).int()
        a = (transform(local,banks.int(),self.table.weight[:-1].view(256,768,-1))+self.bias).clamp(0,1).square().view(len(r),2,-1)
        return (a*self.head[h]).sum((1,2))+self.offset[h]

def preference(model,pairs):
    # Each child is evaluated from the opponent's perspective.
    bad,good = model(pairs.flatten(0,1)).view(-1,2).unbind(1)
    return F.softplus(good-bad).mean()

def main():
    p = argparse.ArgumentParser()
    p.add_argument('pairs',type=Path,nargs='+')
    p.add_argument('--net',type=Path)
    p.add_argument('--anchors',type=Path,help='verified training-only mover-relative T91 .npy')
    p.add_argument('--batch',type=int,default=256)
    p.add_argument('--steps',type=int,default=5)
    args = p.parse_args()
    rank = int(os.getenv('LOCAL_RANK','0'))
    assert int(os.getenv('WORLD_SIZE','1')) in (1,2) and rank in (0,1)
    torch.cuda.set_device(rank)
    dev = torch.device('cuda',rank)
    torch.manual_seed(641223)
    samples = []
    for path in args.pairs:
        with np.load(path) as f:
            samples.append(f['rows'][~f['holdout']])
    pairs = torch.tensor(np.concatenate(samples),device=dev)
    assert len(pairs) and pairs.shape[1:]==(2,68)
    verify(pairs.flatten(0,1))
    if args.anchors:
        anchors = np.load(args.anchors,mmap_mode='r')
        assert anchors.shape[1:]==(68,) and anchors.dtype==np.int16
        assert len(anchors)>=args.batch*args.steps
    else:
        assert not args.net, 'full preflight requires real anchors'
    width = 4096 if args.net else 128
    model = Wide(width,dev,args.net)
    opt = torch.optim.AdamW(model.parameters(),lr=1e-5,fused=True,weight_decay=0)
    use_pair = rank==1 or 'LOCAL_RANK' not in os.environ
    torch.cuda.synchronize()
    start = time.monotonic()
    for i in range(args.steps):
        if args.anchors:
            rows = torch.tensor(anchors[i*args.batch:(i+1)*args.batch],device=dev)
            verify(rows)
            target = .5+rows[:,64].float()/64000
        else:
            rows = pairs.flatten(0,1)[torch.arange(args.batch,device=dev)%(len(pairs)*2)]
            target = torch.full((len(rows),),.5,device=dev)
        opt.zero_grad(set_to_none=True)
        loss = F.mse_loss(model(rows).sigmoid(),target)
        if use_pair:
            loss = loss + .1*preference(model,pairs[:256])
        loss.backward()
        assert torch.isfinite(loss) and model.table.weight.grad.abs().max()>0
        opt.step()
        torch.cuda.synchronize()
        print(json.dumps(dict(rank=rank,preferences=use_pair,width=width,step=i+1,
              pairs=len(pairs),loss=loss.item(),elapsed=time.monotonic()-start,
              peak_bytes=torch.cuda.max_memory_allocated())),flush=True)

if __name__=='__main__':
    main()
