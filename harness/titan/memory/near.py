"""Prototype an extra refresh slot per orientation. Build only in scratch."""
from pathlib import Path
import shutil,subprocess
for name,threshold in [('near2',4),('near6',6)]:
    d=Path(name)
    d.mkdir(exist_ok=True)
    for part in ('src','dep'):shutil.copytree(Path('base')/part,d/part,dirs_exist_ok=True)
    shutil.copy('base/mach.toml',d)
    p=d/'src/nnue.mach'
    s=p.read_text().replace('var CACHE:    [STACK_COUNT * 2 * READINGS]Cached;', '''var CACHE:    [STACK_COUNT * 2 * READINGS]Cached;
#[align(64)]
var SPARE: [STACK_COUNT * 2 * READINGS]Cached;
var RECENT: [STACK_COUNT * 2 * READINGS]u8;
#[inline("always")]
fun difference(b: *Cached, pieces: *u64) i64 {
    var diff: i64 = 0;
    var k: i64 = 0;
    for (k < 12) {
        diff = diff + bb.count(b.pieces[k] ^ pieces[k]);
        k = k + 1;
    }
    ret diff;
}
fun select_board(ix: i64, pieces: *u64) *Cached {
    var src: *Cached = ?CACHE[ix];
    var other: *Cached = ?SPARE[ix];
    if (RECENT[ix] != 0) {
        src = ?SPARE[ix];
        other = ?CACHE[ix];
    }
    if (src.valid == 0) { ret src; }
    val d: i64 = difference(src, pieces);
    if (d <= 2) { ret src; }
    if (other.valid != 0 && difference(other, pieces) < d) {
        RECENT[ix] = RECENT[ix] ^ 1;
        ret other;
    }
    if (d < THRESHOLD) { ret src; }
    copy_values(?other.v[0], ?src.v[0]);
    var at: i64 = 0;
    for (at < 12) {
        other.pieces[at] = src.pieces[at];
        at = at + 1;
    }
    other.valid = 1;
    RECENT[ix] = RECENT[ix] ^ 1;
    ret other;
}
'''.replace("THRESHOLD",str(threshold)))
    s=s.replace('CACHE[i].valid = 0;', 'CACHE[i].valid = 0;\n        SPARE[i].valid = 0;\n        RECENT[i] = 0;')
    s=s.replace('?CACHE[(id * 2 + side) * READINGS + o];','select_board((id * 2 + side) * READINGS + o, pieces);')
    assert s.count('select_board(')==2
    p.write_text(s)
    subprocess.run(['mach','build','.', '-p','release'],cwd=d,check=True)
