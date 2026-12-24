"""Compare per-orientation refresh-cache layouts on captured board streams."""
import json
from pathlib import Path
from collections import Counter
out=[]
slots={}
for g in range(6):
    import struct
    f=Path(f'board-{g}.bin').read_bytes()
    count=Counter()
    for rec in struct.iter_unpack('<13Q',f):
        k=rec[0]
        board=int.from_bytes(struct.pack('<12Q',*rec[1:]),'little')
        if k not in slots:slots[k]=[0]*8
        s=slots[k]
        distances=[(x^board).bit_count() for x in s]
        count['events']+=1
        count['rows']+=distances[0]
        count['exact']+=int(s[0]==board)
        for size in (2,4,8):
            count['nearest'+str(size)]+=min(distances[:size])
            count['reuse'+str(size)]+=int(board in s[:size])
        if board in s:s.remove(board)
        else:s.pop()
        s.insert(0,board)
    if g<2:
        for rec in struct.iter_unpack('<13Q',Path(f'cold-{g}.snap').read_bytes()):
            board=int.from_bytes(struct.pack('<12Q',*rec[1:]),'little')
            s=slots.setdefault(rec[0],[0]*8)
            if board in s:s.remove(board)
            else:s.pop()
            s.insert(0,board)
    print(g,count,flush=True)
    out.append(count)
total=sum(out,Counter())
print(total)
Path('alternates.json').write_text(json.dumps(dict(games=out,total=total),indent=1)+'\n')
