"""Instrument an isolated source copy to trace Titan evaluation keys and feature rows."""
from pathlib import Path
import shutil
root=Path("boards")
root.mkdir(exist_ok=True)
for d in ("src","dep"): shutil.copytree(Path("base")/d,root/d,dirs_exist_ok=True)
shutil.copy("base/mach.toml",root)
p=root/"src/nnue.mach"
s=p.read_text()
def replace(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
replace("val word: u64 = OUTPUTS", """if (NKEY < 262144) { KEYS[NKEY] = key; }
    NKEY = NKEY + 1;
    val word: u64 = OUTPUTS""")
replace("ret (o >> 1) * INPUTS + row * 64 + square;", """val ix: i64 = (o >> 1) * INPUTS + row * 64 + square;
    if (NROW < 4194304) { ROWS[NROW] = ix::u32; }
    NROW = NROW + 1;
    ret ix;""")
replace("if (!AVX2 || !SCRELU || ROLES) {", """MISSES = MISSES + 1;
    if (!AVX2 || !SCRELU || ROLES) {""")
replace("val kept:  *Cached   =","if (REFRESH < 131072) {\n        val start: i64 = REFRESH * 13;\n        var k: i64 = 0;\n        SNAP[start] = (side * 256 + o)::u64;\n        for (k < 12) { SNAP[start + 1 + k] = pieces[k]; k = k + 1; }\n    }\n    REFRESH = REFRESH + 1;\n    val kept:  *Cached   =")
replace("if (!carry_fused(a, parent, side)) {","CARRIES = CARRIES + 1;\n    if (!carry_fused(a, parent, side)) {")
arena=(root/'src/tools/arena.mach').read_text()
s+="\n"+arena[arena.index('fun write_all('):].split('\n}')[0]+"\n}\n"
s+="""
var SNAP: [1703936]u64;
var NKEY: i64 = 0;
var NROW: i64 = 0;
var MISSES: i64 = 0;
var REFRESH: i64 = 0;
var CARRIES: i64 = 0;
var KEYS: [262144]u64;
var ROWS: [4194304]u32;
pub fun save_probe() bool {
    if (REFRESH > 131072 || NKEY > 262144 || NROW > 4194304) { ret false; }
    val created: res[fs.File, io_error.Error] = fs.create("probe.bin", 420);
    if (sel created.err) { ret false; }
    var f: fs.File = created.ok;
    var hdr: [5]i64 = [5]i64{NKEY, NROW, MISSES, REFRESH, CARRIES};
    val ok: bool = write_all(f, (?hdr[0]):~*u8, 40) && write_all(f, (?SNAP[0]):~*u8, REFRESH * 104);
    val shut: err[io_error.Error] = fs.close(?f);
    NKEY = 0;
    NROW = 0;
    MISSES = 0;
    REFRESH = 0;
    CARRIES = 0;
    ret ok;
}
"""
p.write_text(s)
p=root/"src/uci.mach"
s=p.read_text()
replace("    val best:    Move = smp.think(?ENGINE, ?GAME, ?LIMITS, threads);", """    val best:    Move = smp.think(?ENGINE, ?GAME, ?LIMITS, threads);
    if (threads != 1 || !nn.save_probe()) { print.println("info string trace error"); }""")
p.write_text(s)
