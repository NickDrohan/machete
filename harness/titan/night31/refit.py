import numpy as np
z=[np.load('part%d.npz'%k) for k in range(6)]
H=np.concatenate([a['H'] for a in z]); M=np.concatenate([a['M'] for a in z])
w,p,ph,h,g,n=M.T; te=g<2; va=g==2; tr=g>2; U=256*150/16646400.
e=(w-p).astype(float)
def rep(name,r):
    m=te; print(f'{name:22s} test rms {np.sqrt((r[m]**2).mean()):.2f}  |x|<400 {np.sqrt((r[m&(abs(w)<400)]**2).mean()):.2f}  phase means',' '.join('%+.1f'%r[m&(ph==k)].mean() for k in range(8)))
print('train/val/test',tr.sum(),va.sum(),te.sum()); rep('projection',e)
b=e.copy()
off=[]
for k in range(8):
    o=np.median(e[tr&(h==k)]) if (tr&(h==k)).any() else 0; off.append(o); b[h==k]-=o
rep('+8 head biases',b); print('  offsets by head',np.round(off,1))
q=e.copy()
for k in range(8): q[ph==k]-=e[tr&(ph==k)].mean()
rep('+phase offsets(ideal)',q)
best=None
for lam in (3,10,30,100,300,1000,3000):
    r=e.copy(); dn=0; D=np.zeros((8,4096)); B=np.zeros(8)
    for k in range(8):
        t=tr&(h==k); 
        if t.sum()<50: continue
        X=(H[t].astype(np.int32)**2>>8).astype(np.float32)*U; y=np.clip(e[t],-60,60); mu=X.mean(0); ym=y.mean(); X=X-mu
        a=np.linalg.solve(X@X.T+lam*np.eye(len(X)),y-ym); d=np.rint(X.T@a); D[k]=d; B[k]=ym-mu@d
        m=h==k; r[m]-=(H[m].astype(np.int32)**2>>8).astype(np.float32)*U@d+B[k]
    v=np.sqrt((r[va]**2).mean()); print('lam',lam,'val rms %.2f'%v,'max|delta| %d nonzero %d'%(abs(D).max(),(D!=0).sum()))
    if best is None or v<best[0]: best=(v,lam,r,D,B)
rep('+head refit lam %g'%best[1],best[2]); np.savez('refit.npz',D=best[3],B=best[4],off=off)
