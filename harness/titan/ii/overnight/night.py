"""Sequential offline batches. Restart the same command to resume completed games."""
import argparse,os,subprocess,sys,time,shutil
from pathlib import Path

def idle():
    if os.name!='nt':
        return True
    result=subprocess.run(['tasklist','/FI','IMAGENAME eq steam.exe','/NH'],capture_output=True)
    return result.returncode==0 and b'steam.exe' not in result.stdout.lower()

def main():
    p=argparse.ArgumentParser()
    p.add_argument('first',type=int)
    p.add_argument('workers',type=int)
    p.add_argument('engine')
    p.add_argument('net')
    p.add_argument('exclude')
    p.add_argument('stop',type=int)
    args=p.parse_args()
    for i in range(12):
        start=args.first+600*i
        root=Path('night-'+str(start))
        if (root/'pairs.npz').exists():
            continue
        if time.time()>args.stop or not idle() or Path('NIGHT_STOP').exists() or shutil.disk_usage('.').free<1200000000:
            break
        exe=[sys.executable,'-u']
        gen=subprocess.Popen(exe+['self1.py','--engine',args.engine,'--net',args.net,
            '--out',str(root),'--workers',str(args.workers),'--nodes','16000',
            '--book','nightbook.epd','--exclude',args.exclude,'--start',str(start),'--count','600'])
        while not (root/'manifest.json').exists():
            if gen.poll() is not None:
                raise RuntimeError(gen.returncode)
            time.sleep(1)
        analysis=subprocess.Popen(exe+['decisions.py',str(root)])
        while gen.poll() is None or analysis.poll() is None:
            if time.time()>args.stop or not idle() or Path('NIGHT_STOP').exists() or gen.poll() or analysis.poll():
                (root/'STOP').touch()
                if (root/'losses').is_dir():
                    (root/'losses'/'STOP').touch()
                gen.wait()
                analysis.wait()
                return
            time.sleep(10)
        if gen.returncode or analysis.returncode:
            raise RuntimeError((gen.returncode,analysis.returncode))
        subprocess.run(exe+['pack.py',str(root)],check=True)
        print('COMPLETE',root,flush=True)
if __name__=='__main__':
    main()
