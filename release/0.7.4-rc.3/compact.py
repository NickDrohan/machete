"""Lossless for valid RC1 positions. A repacked copy cannot restore unused original bytes."""
from pathlib import Path as P
import os,struct,hashlib,itertools,json,sys
F=196608
L=151792
H=2048
N=4096
TAIL=4096+65536+32
MAGIC=b'MCHPRN01'
def sha(f):
 h=hashlib.sha256()
 with open(f,'rb') as fp:
  for s in iter(lambda:fp.read(1048576),b''):h.update(s)
 return h.hexdigest()
def live(i):
 bank,x=divmod(i,768);piece,sq=divmod(x,64)
 king=bank%32//4*8+(bank%4)
 if piece==5:return sq==king
 if sq==king:return False
 if piece in (0,6) and sq//8 in (0,7):return False
 if bank>=128 and piece in (4,10):return False
 if piece==11 and max(abs(sq//8-king//8),abs(sq%8-king%8))<2:return False
 return True
def header(packed):
 return struct.pack('<8s6I',MAGIC if packed else b'MCHTWIN2',L if packed else F,H,255,64,150,8)
def convert(src,dst,compact=True):
 src=P(src);dst=P(dst)
 if dst.exists() or dst.is_symlink():raise FileExistsError(dst)
 tmp=dst.with_suffix('.writing');n=0;h=hashlib.sha256()
 with src.open('rb') as s,tmp.open('xb') as t:
  if s.read(32)!=header(not compact):raise ValueError('format')
  t.write(header(compact))
  for yes,g in itertools.groupby(range(F),key=live):
   k=sum(1 for _ in g)
   if not yes:
    if compact:s.seek(k*N,1)
    else:t.seek(k*N,1)
    continue
   buf=s.read(k*N);assert len(buf)==k*N
   h.update(buf);t.write(buf);n+=k
  tail=s.read(TAIL+1);assert len(tail)==TAIL and n==L
  h.update(tail);t.write(tail);t.flush();os.fsync(t.fileno())
 assert tmp.stat().st_size==32+N*(L if compact else F)+TAIL
 tmp.rename(dst)
 return dict(size=dst.stat().st_size,sha=sha(dst),payload=h.hexdigest())
if __name__=='__main__':
 mode,src,dst=sys.argv[1:]
 assert mode in ('pack','expand')
 print(convert(src,dst,mode=='pack'))
