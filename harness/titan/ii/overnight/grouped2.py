"""Ragged block GEMM for 128 king/material transforms. Hot matrix covers only 768 inputs."""
import torch, triton
import triton.language as tl
# Each row uses one transform. Specializing by king zone makes a dense
# 98,304-column allocation per position unnecessary.
@triton.jit
def _forward(x,weight,out,order,ends,blocks,H:tl.constexpr,M:tl.constexpr,N:tl.constexpr,K:tl.constexpr):
    rowtile=tl.program_id(0)
    coltile=tl.program_id(1)
    k=tl.arange(0,256)
    bank=tl.sum((tl.load(blocks+k)<=rowtile).to(tl.int32),axis=0)
    if bank>=256:
        return
    begin=tl.load(ends+bank-1,mask=bank>0,other=0)
    end=tl.load(ends+bank)
    tiled=tl.load(blocks+bank-1,mask=bank>0,other=0)
    row=begin+(rowtile-tiled)*M+tl.arange(0,M)
    h=coltile*N+tl.arange(0,N)
    accum=tl.zeros((M,N),tl.float32)
    for j in range(0,768,K):
        col=j+tl.arange(0,K)
        u=tl.load(x+row[:,None]*768+col[None,:],mask=row[:,None]<end,other=0.)
        v=tl.load(weight+(bank*768+col[:,None])*H+h[None,:])
        accum=tl.dot(u,v,accum)
    where=tl.load(order+row,mask=row<end,other=0)
    tl.store(out+where[:,None]*H+h[None,:],accum,mask=row[:,None]<end)
@triton.jit
def _backward(x,grad,update,ends,H:tl.constexpr,M:tl.constexpr,N:tl.constexpr,K:tl.constexpr):
    bank=tl.program_id(1)
    begin=tl.load(ends+bank-1,mask=bank>0,other=0)
    end=tl.load(ends+bank)
    tile=tl.program_id(0)
    i=tile//(H//N)*M+tl.arange(0,M)
    j=tile%(H//N)*N+tl.arange(0,N)
    acc=tl.zeros((M,N),tl.float32)
    for start in range(begin,end,K):
        s=start+tl.arange(0,K)
        a=tl.load(x+s[None,:]*768+i[:,None],mask=s[None,:]<end,other=0.)
        b=tl.load(grad+s[:,None]*H+j[None,:],mask=s[:,None]<end,other=0.)
        acc=tl.dot(a,b,acc)
    tl.store(update+(bank*768+i[:,None])*H+j[None,:],acc)
@triton.jit
def _hot(idx,order,out,NN:tl.constexpr):
    r=tl.program_id(0)*NN+tl.arange(0,NN)
    j=tl.arange(0,32)
    pos=tl.load(order+r)
    a=tl.load(idx+pos[:,None]*32+j[None,:]).to(tl.int32)
    tl.store(out+r[:,None]*768+a,tl.full((NN,32),1.,tl.float32),mask=a!=768)
class Grouped(torch.autograd.Function):
    @staticmethod
    def forward(ctx,ids,keys,w):
        n=len(ids);h=w.shape[-1]
        assert h%128==0 and w.is_contiguous() and keys.dtype==torch.int32 and ids.shape==(n,32)
        order=torch.argsort(keys).int()
        sizes=torch.zeros(256,dtype=torch.int32,device=ids.device).scatter_add_(0,keys.long(),torch.ones_like(keys))
        ends=sizes.cumsum(0,dtype=torch.int32)
        M=128
        blocks=((sizes+M-1)//M).cumsum(0,dtype=torch.int32)
        hot=torch.zeros(n,768,dtype=torch.bfloat16,device=w.device)
        if n%32==0:
            _hot[(n//32,)](ids.contiguous(),order,hot,32,num_warps=4)
        else:
            p=torch.zeros(n,769,device=w.device,dtype=torch.bfloat16)
            p.scatter_(1,ids.index_select(0,order).long(),1.)
            hot=p[:,:768].contiguous()
        out=torch.empty(n,h,dtype=torch.float32,device=w.device)
        _forward[(triton.cdiv(n,M)+255,h//128)](hot,w.to(torch.bfloat16),out,order,ends,blocks,h,M,128,32,num_warps=4,num_stages=3)
        ctx.save_for_backward(hot,order,ends)
        return out
    @staticmethod
    def backward(ctx,grad):
        hot,order,ends=ctx.saved_tensors
        h=grad.shape[-1]
        g=grad.to(torch.bfloat16).index_select(0,order)
        res=torch.empty((256,768,h),dtype=torch.float32,device=g.device)
        _backward[((768//128)*(h//128),256)](hot,g,res,ends,h,128,128,32,num_warps=4,num_stages=3)
        return None,None,res
transform=Grouped.apply
