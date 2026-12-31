#!/usr/bin/env python3
import json, csv, sys
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from spsa_driver import PARAMS

lines=(H/'spsa_state.traj.jsonl').read_text().splitlines()
rows=[]
for l in lines:
 try: rows.append(json.loads(l))
 except json.JSONDecodeError: pass
names=list(PARAMS)
with open(H/'trajectory.csv','w',newline='') as f:
 w=csv.writer(f); w.writerow(['completed','k','result','seconds']+names)
 for i,r in enumerate(rows,1):
  w.writerow([i,r['k'],r['result'],r['secs']]+[r['theta'][n] for n in names])
tail=rows[-max(1,len(rows)//4):]
avg={n:sum(r['theta'][n] for r in tail)/len(tail) for n in names}
tuned={n:int(round(avg[n])) for n in names}
wdl=[sum(r['wdl'][i] for r in rows) for i in range(3)]
out=dict(completed_pairs=len(rows),games=2*len(rows),plus_wdl=wdl,
 averaging=f'mean of the last {len(tail)} completed pairs (final quarter)',
 average=avg,tuned=tuned,defaults={n:v[0] for n,v in PARAMS.items()})
(H/'tuned.json').write_text(json.dumps(out,indent=2)+chr(10))
idx=sorted(set([0]+[min(len(rows)-1,int(len(rows)*q/10)-1) for q in range(1,11)]))
print('| Parameter | Default | Bounds | '+' | '.join(str(i+1) for i in idx)+' | Averaged |')
print('|---|---:|---|'+'---:|'*(len(idx)+1))
for n,(d,lo,hi) in PARAMS.items():
 print(f'| {n} | {d} | {lo}–{hi} | '+' | '.join(str(round(rows[i]['theta'][n],1)) for i in idx)+f' | {tuned[n]} |')
print()
print(f"Completed pairs: {len(rows)}. Plus-side W/D/L: {wdl[0]}/{wdl[1]}/{wdl[2]}.")
