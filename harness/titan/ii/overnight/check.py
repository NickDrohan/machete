import torch
from grouped2 import transform
torch.manual_seed(64)
for sparse in [False,True]:
    n=2048
    k=torch.arange(n,device='cuda',dtype=torch.int32)%256
    if sparse:k[:1700]=0;k[1700:]=255
    x=torch.rand(n,768,device='cuda').argsort(1)[:,:32].int().contiguous()
    x[::2,15:]=768
    w=torch.randint(-8,9,(256,768,4096),dtype=torch.int8,device='cuda').float().requires_grad_()
    y=transform(x,k,w)
    idx=k.long()[:,None]*768+x.clamp_max(767)
    ref=(w.detach().view(-1,4096)[idx.long()]*(x!=768)[:,:,None]).sum(1)
    assert torch.equal(y,ref),float((y-ref).abs().max())
    g=torch.randint(-4,5,y.shape,device='cuda').float()
    y.backward(g)
    z=torch.zeros_like(w).view(-1,4096)
    z.index_add_(0,idx.flatten(),(g[:,None,:]*(x!=768)[:,:,None]).reshape(-1,4096))
    assert torch.equal(z,w.grad.view(-1,4096))
    print('exact forward and backward',sparse)
    del w,y,z,ref
