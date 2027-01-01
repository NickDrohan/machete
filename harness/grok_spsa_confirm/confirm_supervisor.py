#!/usr/bin/env python3
"""Persistent confirmation supervisor. Completed games and pairs resume automatically."""
import fcntl, json, os, signal, subprocess, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent
PY = H.parent / '.venv/bin/python'

def log(s):
    with open(H / 'supervisor.log', 'a') as f:
        f.write(time.strftime('%Y-%m-%d %H:%M:%S ') + s + '\n')

def count():
    return len(list((H / 'games').glob('*.json')))

def kill_group(pgid):
    try:
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        return
    time.sleep(2)
    try:
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        pass

def main():
    if (H / 'DONE').exists():
        return
    lock = open(H / 'supervisor.lock', 'a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return
    cfg = json.loads((H / 'config.json').read_text())
    (H / 'supervisor.pid').write_text(str(os.getpid()) + '\n')
    child = None

    def stop(sig, frame):
        raise SystemExit(128 + sig)
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    # Clean up only a leftover worker from this confirmation run.
    marker = H / 'worker.pid.json'
    if marker.exists():
        try:
            m = json.loads(marker.read_text())
            cmd = Path(f"/proc/{m['pid']}/cmdline").read_bytes()
            if m['boot'] == Path('/proc/sys/kernel/random/boot_id').read_text().strip() and str(H / 'confirm_worker.py').encode() in cmd:
                kill_group(m['pid'])
        except (FileNotFoundError, ProcessLookupError):
            pass
    log(f'supervisor start pid={os.getpid()} completed={count()}')
    failures = 0
    try:
        while count() < cfg['pairs']:
            before = count()
            env = dict(os.environ)
            env.pop('SPSA_ENGINE', None); env.pop('SPSA_ROOT', None)
            with open(H / 'worker.log', 'a') as f:
                child = subprocess.Popen([str(PY), str(H / 'confirm_worker.py')], cwd=H,
                                         stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT,
                                         env=env, start_new_session=True)
            marker.write_text(json.dumps(dict(pid=child.pid, boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip())))
            log(f'worker start pid={child.pid} completed={before}')
            last = time.time()
            while child.poll() is None:
                time.sleep(10)
                files = list((H / 'games').glob('*.json')) + list((H / 'partial').glob('*.json'))
                latest = max([last] + [p.stat().st_mtime for p in files]) if files else last
                if time.time() - latest > 1200:
                    log('no game completed for 20 minutes; restarting worker')
                    kill_group(child.pid)
                    child.wait()
                    break
            kill_group(child.pid)
            child.wait()
            log(f'worker exit code={child.returncode} completed={count()}')
            child = None
            marker.unlink(missing_ok=True)
            if count() >= cfg['pairs']:
                break
            failures = 1 if count() > before else failures + 1
            if failures >= 10:
                log('too many consecutive failures; supervisor stopped')
                return
            time.sleep(min(60, 5 * failures))
        (H / 'DONE').write_text(time.strftime('%Y-%m-%d %H:%M:%S') + '\n')
        log(f'ALL DONE completed={count()}')
    finally:
        if child is not None:
            kill_group(child.pid)
            child.wait()

if __name__ == '__main__':
    main()
