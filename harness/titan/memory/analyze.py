import numpy as np,json,subprocess
from pathlib import Path
data=json.loads(Path('profile.json').read_text())
assert len(data)==96
out={}
for name in ['warm','cold','pairedwarm']:
    sel=[x for x in data if x['key'].startswith(name.replace('paired','')) and (name!='pairedwarm' or int(x['key'].split('-')[1])<2)]
    streams=[[] for i in range(6)] if name!='cold' else [[] for i in sel]
    hist=np.zeros(98304,dtype=np.int64)
    for j,x in enumerate(sel):
        file=x['key']+'.bin'
        streams[j if name=='cold' else int(x['key'].split('-')[1])].append(file)
        rows=np.fromfile(file,dtype='<u4',offset=40+8*x['evals'])
        hist+=np.bincount(rows,minlength=98304)
    sums={k:sum(x[k] for x in sel) for k in ['nodes','evals','misses','refresh','carries','rows']}
    sizes=np.zeros(22,dtype=np.int64)
    for stream in streams:
        if stream:sizes+=np.fromstring(subprocess.check_output(['./sim']+stream),dtype=np.int64,sep=' ')
    assert sizes[0]==sums['evals'] and sizes[-3]==sizes[0]-sums['misses'],(sums,sizes)
    sums['cache']={str(512<<i):dict(direct=int(d),two_way=int(t),empty=int(e)) for i,(d,t,e) in enumerate(sizes[1:].reshape(7,3))}
    sums['phase_rows']=hist.reshape(8,-1).sum(axis=1).tolist()
    sums['hot_pages']=[int(np.searchsorted(np.cumsum(np.sort(hist)[::-1]),hist.sum()*q)+1) for q in (.5,.9,.99)]
    sums['rows_by_piece']=hist.reshape(128,12,64).sum(axis=(0,2)).tolist()
    print(name,sums,flush=True)
    out[name]=sums
Path('aggregate.json').write_text(json.dumps(out,indent=2)+'\n')
