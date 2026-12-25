"""Build independent TT experiments from the same counted round-six tree."""
import shutil, subprocess
from pathlib import Path
for name in ('empty','packed','straight'):
    dest=Path(name)
    shutil.copytree('six',dest,ignore=shutil.ignore_patterns('out'))
    f=dest/'src/tt.mach'
    s=f.read_text()
    if name=='empty':
        # Probe still verifies keys. Empty slots are filled in order and
        # never deleted individually. A new store uses the first empty.
        old='        val value: i64 = worth(b, way);'
        assert s.count(old)==1
        s=s.replace(old, old+"""
        if (value == 0 - 1000) {
            victim = way;
            brk;
        }""")
    elif name=='packed':
        old='ret (x >> 48) == 0 && b.low[way] == (x & 0xFFFFFFFF)::u32 && b.high[way]::u64 == x >> 32;'
        assert s.count(old)==1
        s=s.replace(old,'ret x == (b.low[way]::u64 | (b.high[way]::u64 << 32));')
    else:
        start=s.index('    var way:',s.index('pub fun probe('))
        end=s.index('    ret false;',start)
        assert 'way < WAYS' in s[start:end]
        s=s[:start]+''.join(f"""    val x{i}: u64 = b.guard[{i}] ^ key;
    if (holds(b, {i}, x{i})) {{
        out.key = key;
        unpack(x{i}, out);
        ret true;
    }}
""" for i in range(4))+s[end:]
    f.write_text(s)
    subprocess.run(['mach','fmt','src/tt.mach'],cwd=dest,check=True)
    for host,ext in [('darwin-x86_64',''),('windows-x86_64','.exe')]:
        with open(name+ext+'.build','w') as log:
            subprocess.run(['mach','build','.','-a','machete','-p','release','-t',host],cwd=dest,stdout=log,stderr=subprocess.STDOUT,check=True)
        shutil.copy2(dest/'out'/host/'release/bin'/('machete'+ext),'diag-'+name+ext)
        print(name,host,flush=True)
