#!/bin/bash
set -euo pipefail
ulimit -n 2048
python3 - <<'PY'
import json,pathlib
d=pathlib.Path('stock')
paths=sorted(p.name for p in d.iterdir() if p.is_dir())
assert len(paths)==9
pathlib.Path("cases.jsonl").write_text("".join(json.dumps(dict(name=i,args=[i]))+"\n" for i in paths))
PY
"$RA_BIN" app record . --inputs cases.jsonl --no-traps -- python3 verify.py stock >record.log
for f in rust/app-cases/*.toml; do grep -qx 'status.code = 0' "$f";done
"$RA_BIN" app replay . --build "python3 verify.py candidate" >replay.log
cat replay.log
