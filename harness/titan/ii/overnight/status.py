import json,pathlib,subprocess,time,shutil
from pathlib import Path
print('UTC', time.strftime('%FT%TZ',time.gmtime()),'free GiB',shutil.disk_usage('.').free//2**30)
print(subprocess.check_output(['nvidia-smi','--query-gpu=memory.used,utilization.gpu','--format=csv']).decode().strip())
for f in ('campaign.log','feed.log','screens.log','early.log','archive.log'):
    lines=Path(f).read_text().splitlines() if Path(f).exists() else []
    print(f,lines[-2:] if f=='campaign.log' else lines[-1:])
for k in ['direct','correction']:
    print(k,Path(k+'/cursor.json').read_text().strip().replace('\n',' '))
for p in sorted(Path('games').glob('*/settings.json'),key=lambda x:x.stat().st_mtime)[-9:]:
    r=p.with_name('results.json')
    if r.exists():
        x=json.loads(r.read_text())
        print(p.parent,x['wdl'],round(x['score'],3),x['ci'],x['flags'])
    else:print(p.parent,'running',len(list((p.parent/'pairs').glob('*.json'))))
