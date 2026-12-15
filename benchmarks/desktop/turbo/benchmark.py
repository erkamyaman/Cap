"""Measure full Cap MP4s with an alternating A/B order and independent child processes."""
from pathlib import Path
import csv,sys,json,hashlib,os,subprocess,random,time
root=Path(__file__).resolve().parent
out=root/sys.argv[1]
out.mkdir(exist_ok=False)
env=dict(os.environ)
for name in ["TURBO_BENCH_COMPRESSION","TURBO_BENCH_OPTIMIZE","TURBO_BENCH_CHUNKS"]:
    env.pop(name,None)
cases=[("dense",2),("dense",4),("light",2),("short",2),("noevents",2),("mixed",2),("dense",1),("hidden",2)]
variants=['before','after']
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
bins={k:digest(root/'bin'/k) for k in variants}
assert bins['before']!=bins['after']
(out/'binaries.json').write_text(json.dumps(bins,indent=2))
def emit(case,chunks,pair,variant,order):
    stem=f'{case}-c{chunks}-{pair}-{variant}'
    project=root/'fixture'/(case+'.cap')
    config=project/'project-config.json'
    initial=digest(config)
    path=out/(stem+'.mp4')
    cmd=[str(root/'bin'/variant),str(project),str(path),'1280','720','30','turbo']
    start=time.perf_counter()
    p=subprocess.run(cmd,env=env|{'TURBO_BENCH_CHUNKS':str(chunks)},timeout=150,text=True,capture_output=True)
    wall=time.perf_counter()-start
    (out/(stem+'.log')).write_text(p.stderr)
    if p.returncode:raise RuntimeError((stem,p.returncode,p.stderr[-900:]))
    report=json.loads(p.stdout.strip().splitlines()[-1])
    assert report['height']==720 and report['width']==1280 and report['frames']==300 and report['mode']=='turbo'
    assert path.stat().st_size==report['bytes'] and report['bytes']>1000
    assert pair==0 or initial==digest(config)
    result=dict(case=case,chunks=chunks,pair=pair,variant=variant,order=order,config_hash=initial,process_seconds=wall,**report)
    with open(out/'timings.csv','a') as f:
        writer=csv.DictWriter(f,result.keys())
        if not f.tell():writer.writeheader()
        writer.writerow(result)
    print(stem,round(report['wallSecs'],3),round(report['peakRssMb'],1),flush=True)
    if pair==0:path.unlink()
rng=random.Random(615)
for i in range(7):
    order=list(enumerate(cases))
    rng.shuffle(order)
    for index,(case,chunks) in order:
        for n,variant in enumerate(variants if (i+index)%2==0 else variants[::-1]):
            emit(case,chunks,i,variant,n)
