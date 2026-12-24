"""Exact distribution of inserts/removals from the previous board for the same reading."""
from collections import Counter
import json,struct
from pathlib import Path
slots={}
counts=Counter()
for g in range(6):
    for path in [Path(f'board-{g}.bin')]+([Path(f'cold-{g}.snap')] if g<2 else []):
        warm=path.name.startswith('board')
        for rec in struct.iter_unpack('<13Q',path.read_bytes()):
            k=rec[0]
            b=int.from_bytes(struct.pack('<12Q',*rec[1:]),'little')
            prev=slots.get(k,0)
            if warm:
                a=(b & ~prev).bit_count()
                r=(prev & ~b).bit_count()
                counts[f"{a}+{r}"]+=1
            slots[k]=b
assert sum(counts.values())==1285070
assert sum(sum(map(int,k.split('+')))*v for k,v in counts.items())==6838826
print(counts.most_common(10))
Path('mix.json').write_text(json.dumps(dict(counts.most_common()),indent=1)+'\n')
