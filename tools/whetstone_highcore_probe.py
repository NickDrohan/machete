"""Bounded UCI lifecycle/scaling diagnostic; not an Elo or promotion test."""
import hashlib, json, os, queue, subprocess, sys, threading, time

if len(sys.argv) != 3:
    raise SystemExit('usage: python3 probe.py ENGINE NETWORK')
exe, network = sys.argv[1:]
expected_exe = 'd90c10168aa93501fa82115f570072471d86f1996e61d711e17616badbb3a2d7'
expected_net = 'a086c7a3e5e33e30723a240d0a198bcbacdb8afd66b3f9104dac4b259861cd63'
def sha(path):
    h = hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
if sha(exe) != expected_exe or sha(network) != expected_net:
    raise SystemExit('engine or network hash mismatch')
affinity = len(os.sched_getaffinity(0))
try:
    with open('/sys/fs/cgroup/cpu.max') as f: cpu_max = f.read().strip()
except OSError:
    cpu_max = 'unavailable'
print(json.dumps({'affinity_count':affinity,'cpu_max':cpu_max}),flush=True)
if affinity < 256:
    raise SystemExit('fewer than 256 CPUs in process affinity; no 256-worker scaling test')
if cpu_max != 'unavailable':
    quota,period=cpu_max.split()
    if quota != 'max' and int(quota) < 256*int(period):
        raise SystemExit('cgroup CPU quota below 256 CPUs; no full-machine scaling claim')
p = subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
q=queue.Queue()
def reader():
    for line in p.stdout:q.put(line.strip())
threading.Thread(target=reader,daemon=True).start()
def send(line):p.stdin.write(line+'\n');p.stdin.flush()
def until(marker, timeout=60):
    end=time.monotonic()+timeout; lines=[]
    while time.monotonic()<end:
        try: line=q.get(timeout=.2)
        except queue.Empty:
            if p.poll() is not None: raise RuntimeError('engine exited')
            continue
        lines.append(line)
        if marker in line:return lines
    raise TimeoutError((marker,lines[-6:]))
def status():
    with open('/proc/%d/status'%p.pid) as f:
        d=dict(x.rstrip().split(':',1) for x in f if ':' in x)
    return {'threads':int(d['Threads'].strip()),'rss':d.get('VmRSS','').strip()}
def cpu_seconds():
    with open('/proc/%d/stat'%p.pid) as f: fields=f.read().rsplit(')',1)[1].split()
    return (int(fields[11])+int(fields[12]))/os.sysconf('SC_CLK_TCK')
rows=[]
try:
    send('uci'); out=until('uciok')
    if not any('option name Threads ' in s and 'max 256' in s for s in out):raise RuntimeError('wrong thread limit')
    send('setoption name EvalFile value '+network);until('network loaded',180)
    for count in (1,8,32,64,128,256,256,32,1):
        send('setoption name Threads value '+str(count));send('isready');until('readyok')
        send('position startpos');send('go infinite')
        start=time.monotonic(); deadline=start+45
        while time.monotonic()<deadline:
            snap=status()
            if snap['threads'] >= count+1:break
            time.sleep(.1)
        else:raise RuntimeError(('worker shortfall',count,snap))
        c0=cpu_seconds(); t0=time.monotonic();time.sleep(2)
        cpu=cpu_seconds()-c0; elapsed=time.monotonic()-t0
        send('stop'); stopped=until('bestmove',90); end=time.monotonic()
        row={'requested':count,'process_threads':snap['threads'],'rss':snap['rss'],'cpu_seconds':cpu,'sample_seconds':elapsed,'stop_and_start_elapsed':end-start,'bestmove':stopped[-1], 'last_info':next((x for x in reversed(stopped) if x.startswith('info depth ')),None)}
        rows.append(row);print(json.dumps(row),flush=True)
    send('quit');p.wait(timeout=20)
    if p.returncode:raise RuntimeError(('nonzero exit',p.returncode))
    print('PASS lifecycle only; CPU use and NPS are not playing-strength evidence',flush=True)
finally:
    if p.poll() is None:p.kill();p.wait()
    with open('whetstone-highcore-probe.json','w') as f:json.dump(rows,f,indent=2)
