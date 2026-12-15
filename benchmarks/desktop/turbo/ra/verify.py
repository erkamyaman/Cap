"""Run Rust Anything app record and replay around post-export media checks."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--ra", default=os.environ.get("RA_BIN","rust-anything"))
parser.add_argument("--out", required=True, type=Path, help="New directory for Rust Anything evidence")
parser.add_argument("--pair", action="append", nargs=3, metavar=("NAME","BASELINE","CANDIDATE"), required=True)
args=parser.parse_args()
ra=shutil.which(args.ra)
if not ra:
    parser.error("Set --ra to Rust Anything 6.1.0")
ra=Path(ra).resolve()
out=args.out.resolve()
jobs={}
for name,left,right in args.pair:
    if not re.fullmatch("[a-z][a-z0-9-]{0,62}",name) or name in jobs:
        parser.error("Case names must be unique lowercase ASCII slugs (at most 63 characters)")
    a,b=Path(left).resolve(strict=True), Path(right).resolve(strict=True)
    if not a.is_file() or not b.is_file() or a.samefile(b):
        parser.error("Pass two distinct export files per pair")
    jobs[name]={"before":str(a),"after":str(b)}
out.mkdir(parents=True,exist_ok=False)
for mode in ["before","after","negative","overlay"]:
    (out/mode).mkdir()
def dump(name, value):
    (out/(name+".json")).write_text(json.dumps(value,indent=2)+"\n")
dump("pairs", jobs)
shutil.copy(Path(__file__).with_name("probe.py"),out/"probe.py")
(out/"inputs.jsonl").write_text("".join(json.dumps({"name":name,"args":[name]})+"\n" for name in jobs))
dump("provenance", { "rust_anything_sha256":hashlib.sha256(ra.read_bytes()).hexdigest(),
    "rust_anything":subprocess.check_output([ra,"--version"],text=True).strip(),
    "ffmpeg":subprocess.check_output(["ffmpeg","-version"],text=True).splitlines()[0],
    "ffprobe":subprocess.check_output(["ffprobe","-version"],text=True).splitlines()[0]})

def run(label,*params):
    cmd=[str(ra),"app",*params]
    result=subprocess.run(cmd,cwd=out,text=True,capture_output=True)
    (out/(label+".json")).write_text(result.stdout)
    (out/(label+".log")).write_text(result.stderr)
    if not result.stdout.strip().startswith("{"):
        raise RuntimeError(f"Rust Anything failed {result.returncode}: {result.stderr}")
    return result.returncode,json.loads(result.stdout)

def require(ok, message):
    if not ok:raise SystemExit(message+" (see "+str(out)+")")

rc,report=run("record","record",".","--json","--no-traps","--inputs","inputs.jsonl",
              "--timeout","120","--","python3","probe.py","before")
case_dir=out/"rust"/"app-cases"
require(rc==0 and report["cases"]==len(jobs) and set(report["recorded"])==set(jobs)
    and not any(report[k] for k in ["stale","noisy","unstable","timed_out"]),"Incomplete or unstable baseline")
for name in jobs:
    actual=out/"before"/(name+".json")
    require(actual.exists() and actual.read_bytes()==(case_dir/(name+".stdout")).read_bytes()
        and "status.code = 0" in (case_dir/(name+".toml")).read_text(),"Invalid baseline "+name)
first=next(iter(jobs))
rc,negative=run("negative-control","replay",".","--build","python3 probe.py negative","--case",first,"--json")
shutil.copy(case_dir/"replay-report.md",out/"negative-control.md")
require(rc!=0 and negative["passed"]==0 and negative["total"]==1 and negative["skipped"]==0
        and len(negative["failures"])==1 and negative["failures"][0]["case"]==first
        and [p["field"] for p in negative["failures"][0]["problems"]]==["stdout"]
        and negative["failures"][0]["problems"][0]["at"]["path"]=="$.pcm_sha256",
        "Negative control was not rejected for the expected reason")
def load(mode, case):
    return json.loads((out/mode/(case+".json")).read_text())
orig=load("before",first)
altered=load("negative",first)
require(orig.pop("pcm_sha256")!=altered.pop("pcm_sha256") and orig==altered,
        "Negative control changed extra fields")
print("Rust Anything rejected the one-sample negative control",flush=True)
rc,changed=run("hidden-control","replay",".","--build","python3 probe.py overlay","--case","dense-c2-1","--json")
shutil.copy(case_dir/"replay-report.md",out/"hidden-control.md")
require(rc!=0 and changed["passed"]==0 and changed["total"]==1 and changed["skipped"]==0 and
        len(changed["failures"])==1 and changed["failures"][0]["problems"][0]["at"]["path"]=="$.video_payload_sha256",
        "Hidden cursor control failed at unexpected location")
visible=load("before","dense-c2-1")
hidden=load("overlay","dense-c2-1")
require(visible.pop("video_payload_sha256")!=hidden.pop("video_payload_sha256") and visible==hidden,"Unexpected extra delta")
print("Rust Anything rejected the hidden cursor control",flush=True)
rc,replay=run("replay","replay",".","--build","python3 probe.py after","--json")
print(f"Rust Anything matched {replay['passed']}/{replay['total']} exports, {replay['skipped']} skipped")
require(rc==0 and replay["total"]==replay["passed"]==len(jobs)
    and replay["skipped"]==0 and not replay["failures"],"Export comparison failed")
for name in jobs:
    require(load("before",name)==load("after",name),"Additional exact comparison failed for "+name)
print("Evidence",out)
