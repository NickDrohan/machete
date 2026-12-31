"""Old against new build on long histories, a missing network and ordinary searches: longgame.py NETWORK, beside rc3old.exe and rc3new.exe (Windows)."""
import os,sys,json,random,subprocess,chess
NET=sys.argv[1]
def run(exe,cmds,net=True):
    t=('setoption name EvalFile value '+NET+'\n' if net else '')+'\n'.join(cmds)+'\n'
    p=subprocess.Popen([os.path.abspath(exe)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,universal_newlines=True,creationflags=0x40)
    out=[]
    for c in t.splitlines():
        try: p.stdin.write(c+'\n'); p.stdin.flush()
        except OSError: out.append('ENGINE GONE'); break
        if c.startswith('go'):
            while True:
                l=p.stdout.readline()
                if not l: out.append('ENGINE GONE'); break
                out.append(l.strip())
                if l.startswith('bestmove'): break
    try: p.stdin.write('quit\n'); p.stdin.flush()
    except OSError: pass
    out+=[l.strip() for l in p.stdout]; p.wait(); return out
def game(n,seed,shuffle):
    """n legal plies. shuffle: long quiet stretches up to 140 plies between pawn moves or captures"""
    r=random.Random(seed); b=chess.Board(); ms=[]
    while len(ms)<n:
        L=list(b.legal_moves); q=[m for m in L if not b.is_zeroing(m)]
        if shuffle and q and b.halfmove_clock<140: L=q
        elif shuffle: L=[m for m in L if not b.is_capture(m) and not m.promotion] or L
        m=r.choice(L); b.push(m)
        if not any(b.legal_moves) or (not shuffle and False): b.pop(); continue
        ms.append(m.uci())
    return ms,b
for n in (300,956,958,960,961,1100,1500,1640,3000,6000,9000):
    ms,b=game(n,n,True); row=[]
    for e in ('rc3old.exe','rc3new.exe'):
        o=run(e,['position startpos moves '+' '.join(ms),'d','go nodes 3000'])
        fen=[l for l in o if l.count('/')==7 and ' ' in l and not l.startswith('info')]
        best=[l.split()[1] for l in o if l.startswith('bestmove')]
        ok=bool(fen) and fen[-1].split()[:2]==b.fen().split()[:2] and fen[-1].split()[4:]==b.fen().split()[4:]
        row.append('board %s, move %s'%('right' if ok else 'WRONG' if fen else 'none','legal' if best and chess.Move.from_uci(best[0]) in b.legal_moves else 'ILLEGAL' if best else 'NONE'))
    print('plies',n,'halfmove',b.halfmove_clock,'| old:',row[0],'| new:',row[1],flush=True)
S=[json.loads(l) for l in open('pg.jsonl')] if os.path.exists('pg.jsonl') else [game(random.Random(i).randrange(4,200),i,False)[0] for i in range(60)]
c=[]
for ms in S: c+=['ucinewgame','position startpos moves '+' '.join(ms),'go nodes 20000']
f=lambda o:[' '.join(w for i,w in enumerate(l.split()) if not (l.split()[i-1] in('nps','time') or w in('nps','time'))) for l in o if l.startswith(('info depth','bestmove'))]
a,b=f(run('rc3old.exe',c)),f(run('rc3new.exe',c)); print('ordinary searches: identical output',a==b,len(a),'lines over',len(S),'positions')
for e in ('rc3old.exe','rc3new.exe'): print(e,'no network:',[l for l in run(e,['position startpos','go nodes 1000'],False) if 'network' in l])
