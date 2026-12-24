import struct,json
from pathlib import Path
from collections import Counter
c=Counter()
slots={}
for g in range(6):
    for path in [Path(f'board-{g}.bin')]+([Path(f'cold-{g}.snap')] if g<2 else []):
        warm=path.name.startswith('board')
        for rec in struct.iter_unpack('<13Q',path.read_bytes()):
            k=rec[0]
            b=int.from_bytes(struct.pack('<12Q',*rec[1:]),'little')
            s=slots.setdefault(k,[0]*9)
            distances=[(x^b).bit_count() for x in s[:3]]
            # Keep last, and a previous base if its update cost warranted retention.
            i=1 if distances[1] <= distances[2] else 2
            change=distances[i]
            if change>=4 and i==1:i=2
            s[i]=b
            if i==2:s[1],s[2]=s[2],s[1]
            opp=6 if k<256 else 0
            j=3+((rec[opp+6].bit_length()-1)&1)
            l=5+((rec[opp+6].bit_length()-1)&3)
            if warm:
                c['baseline']+=distances[0]
                c['two']+=change
                c['odd']+=(s[j]^b).bit_count()
                c['four']+=(s[l]^b).bit_count()
                c['distance'+str(min(12,distances[0]))]+=1
            s[j]=s[l]=s[0]=b
print(c)
Path('split.json').write_text(json.dumps(c,indent=1)+'\n')
