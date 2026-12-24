"""Generate isolated variants. No changes to the model, eval scores or feature rows."""
from pathlib import Path
import shutil,sys,subprocess,json
for name in sys.argv[1:]:
    if name not in ("d20","d23","w22"): raise ValueError(name)
    d=Path(name)
    d.mkdir(exist_ok=True)
    for x in ['src','dep']:shutil.copytree(Path('base')/x,d/x,dirs_exist_ok=True)
    shutil.copy('base/mach.toml',d)
    f=d/'src/nnue.mach'
    s=f.read_text()
    bits=int(name[1:])
    assert bits>=17 and name[0] in "dw"
    s=s.replace('4194304;',str(1<<bits)+';')
    if name.startswith('w'):
        s=s.replace('(key & (KEPT - 1)::u64)::i64','(key & (KEPT / 2 - 1)::u64)::i64 * 2')
        s=s.replace('val word: u64 = OUTPUTS[(key & (KEPT / 2 - 1)::u64)::i64 * 2];',"""val ix: i64 = (key & (KEPT / 2 - 1)::u64)::i64 * 2;
    var word: u64 = OUTPUTS[ix];
    if (word == 0 || ((word ^ key) >> 16) != 0) {
        word = OUTPUTS[ix + 1];
    }""")
        s=s.replace('OUTPUTS[(key & (KEPT / 2 - 1)::u64)::i64 * 2] =',"""val ix: i64 = (key & (KEPT / 2 - 1)::u64)::i64 * 2;
    OUTPUTS[ix + 1] = OUTPUTS[ix];
    OUTPUTS[ix] =""")
        assert 'OUTPUTS[ix + 1] = OUTPUTS[ix]' in s
    f.write_text(s)
    subprocess.run(['mach','build','.', '-p','release'],cwd=d,check=True)
