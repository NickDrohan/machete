#!/usr/bin/env bash
# Usage from an empty scratch directory with three Mach projects and their dependencies
# bash count-build.sh path/to/p14 path/to/rc3 path/to/candidate [windows-x86_64]
set -eu
target=${4:-darwin-x86_64}
ext=
if [ "$target" = windows-x86_64 ]; then ext=.exe; fi
for name in stock rc3 r24; do
 input=$1
 shift
 dir=probe-$name
 mkdir "$dir"
 cp -R "$input"/{src,dep,mach.toml} "$dir"/
 python - "$dir/src/uci.mach" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
needle='    var spelled: [6]u8;'
assert needle in s and 'smp.think(?ENGINE' in s.split(needle)[0]
p.write_text(s.replace(needle,'    print.printlnf("info nodes {}", ENGINE.nodes);\n'+needle,1))
PY
 (cd "$dir"; mach build -p release -t "$target" .)
 cp "$dir/out/$target/release/bin/machete$ext" "count-$name$ext"
done
