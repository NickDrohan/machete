import json,time,os,math,sys,shutil,hashlib
from pathlib import Path
import torch,numpy as np
from fast import Wide,verify,preference
from train_pair import export,digest
from data.sources import atomic
rank=int(os.environ['LOCAL_RANK'])
assert int(os.environ['WORLD_SIZE'])==2
torch.cuda.set_device(rank)
torch.manual_seed(641223)
dev=torch.device('cuda',rank)
root=Path(['direct','correction'][rank]);root.mkdir(exist_ok=True)
pairs=[];test=[]
for f in ['mac.npz','laptop.npz']:
    z=np.load(f)
    pairs.extend(z['rows'][~z['holdout']]);test.extend(z['rows'][z['holdout']])
pairs=torch.tensor(np.stack(pairs),device=dev)
test=torch.tensor(np.stack(test),device=dev)
assert len(pairs)==18 and len(test)==2
verify(pairs.flatten(0,1))
val=[torch.tensor(np.load('data_audit/'+s+'.npy'),device=dev) for s in ('t91','bt4')]
for v in val:verify(v);assert (v[:,67]==1).all()
m=Wide(4096,dev,'init.nnue')
opt=torch.optim.AdamW(m.parameters(),lr=1e-5,fused=True,weight_decay=0)
B=131072
step=total=cursor=0
ck=root/'resume.pt'
if ck.exists():
    state=torch.load(ck,map_location='cpu',weights_only=True,mmap=True)
    assert state['rank']==rank
    m.load_state_dict(state['model']);opt.load_state_dict(state['opt'])
    step,total,cursor=state['step'],state['total'],state['cursor']
    del state
start=time.monotonic();prior=total
@torch.no_grad()
def metrics():
    a=[]
    for r in val:
        q=.5+r[:,64].float()/64000
        a.append(float((m(r).sigmoid()-q).square().mean()))
    return dict(t91=a[0],bt4=a[1],train_pref=float(preference(m,pairs)),held_pref=float(preference(m,test)))
print('START',rank,step,total,metrics(),flush=True)
def checkpoint(name):
    global cursor
    at=time.monotonic()
    with torch.no_grad():
        m.table.weight.clamp_(-1.98,1.98)
        m.bias.clamp_(-1.98,1.98)
        m.head.clamp_(-1.98,1.98)
    meta=dict(rank=rank,step=step,rows=total,cursor=cursor,**metrics())
    net=root/(name+'.nnue')
    meta['sha']=export(m,net)
    atomic(root/(name+'.json'),meta)
    print('EXPORT',name,meta,flush=True)
    tmp=root/'next.pt'
    torch.save(dict(rank=rank,step=step,total=total,cursor=cursor,model=m.state_dict(),opt=opt.state_dict()),tmp)
    tmp.replace(ck)
    atomic(root/'cursor.json',meta)
    print('DURABLE',name,round(time.monotonic()-at,2),flush=True)
def gc():
    paths=[Path(k)/'cursor.json' for k in ['direct','correction']]
    if all(p.exists() for p in paths):
        n=min(json.loads(p.read_text())['cursor'] for p in paths)
        for j in range(max(0,n-24),n):
            (Path('shards')/(keys[j]+'.npy')).unlink(missing_ok=True)
keys=[]
for st,n in [('t91',8103615530),('bt4',17622856272)]:
    keys.extend(f'{st}-{i:04d}' for i in range(math.ceil(n/2**25)))
print('shards',len(keys),flush=True)
gc()
for j in range(cursor,len(keys)):
    name=keys[j]
    p=Path('shards')/(name+'.npy')
    while not p.exists():
        gc()
        if Path('STOP').exists():sys.exit()
        time.sleep(1)
    x=np.load(p,mmap_mode='r')
    assert x.shape[1:]==(68,) and x.dtype==np.int16 and len(x)==json.loads(p.with_suffix('.json').read_text())['rows']
    xx=torch.tensor(x,device=dev)
    del x
    loss_sum=0
    for i in range(0,len(xx),B):
        r=xx[i:i+B]
        verify(r)
        assert not r[:,67].any()
        # Stabilize the parent before the main fit, then decay across the two sources.
        lr=(.000030 if name.startswith('t91') else .000014)*min(1,(step+100)/800)*(.35+.65*math.cos(min(1,total/25726471802)*math.pi/2)**2)
        opt.param_groups[0]['lr']=lr
        opt.zero_grad(set_to_none=True)
        q=.5+r[:,64].float()/64000
        base=(m(r).sigmoid()-q).square().mean()
        loss=base
        if rank and step%32==0:
            loss=base+.0005*preference(m,pairs)
        assert torch.isfinite(loss)
        loss.backward()
        opt.step()
        step+=1;total+=len(r)
        loss_sum+=float(base)*len(r)
    cursor=j+1
    elapsed=time.monotonic()-start
    print('ROWS',name,total,round((total-prior)/elapsed),round(loss_sum/len(xx),8),lr,round(elapsed,1),flush=True)
    del xx,r
    ended=cursor==len(keys) or keys[cursor].split('-')[0]!=name.split('-')[0]
    stop=Path('STOP').exists() or time.time()>=float(os.environ['TRAIN_END'])
    if cursor==1 or cursor%8==0 or ended or stop:
        if shutil.disk_usage('.').free<42*10**9:stop=True
        checkpoint(name)
        gc()
    if stop:break
print('DONE',rank,total,step,flush=True)
