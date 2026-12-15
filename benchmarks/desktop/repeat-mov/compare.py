import csv,subprocess as sp,os,sys,resource,re,time,statistics,hashlib,pathlib,json
from pathlib import Path
D=Path(sys.argv[1]);D.mkdir(exist_ok=False)
modes=['idle','mix','move']; sides=['before','after']
N=int(os.environ.get('N','6'))
width=int(os.environ.get('W','1920'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
binaries={s:digest(Path('bin')/s) for s in sides}
assert len(set(binaries.values()))==2
(D/'binaries.json').write_text(json.dumps(binaries,indent=2))
with (D/'timings.csv').open('w') as out:
 w=csv.writer(out);w.writerow(['scenario','pair','order','variant','frames','width','setup_secs','export_secs','cpu_secs','wall_secs','sha256'])
 for k in range(N+1):
  for mode in modes[k%3:]+modes[:k%3]:
   stats={}; hashes=[]
   for i,s in enumerate(sides if k%2==0 else sides[::-1]):
    f=D/f'{mode}-{k}-{s}.mov'
    cpu=resource.getrusage(resource.RUSAGE_CHILDREN)
    then=time.perf_counter()
    res=sp.run([f'bin/{s}',mode+'.cap',str(width),'999',str(f)],capture_output=True,text=True)
    t=time.perf_counter()-then
    end=resource.getrusage(resource.RUSAGE_CHILDREN)
    if res.returncode:
     print(res.stdout[-500:],res.stderr[-700:]);sys.exit(res.returncode)
    measured=re.search(r'MOVSTATS ([0-9.]+) ([0-9.]+) (\d+)',res.stdout)
    assert measured
    st,wall,n=measured.groups()
    assert n=='120' and f.is_file() and f.stat().st_size>100
    elapsed=end.ru_utime+end.ru_stime-cpu.ru_utime-cpu.ru_stime
    hashes.append(digest(f))
    w.writerow([mode,k,i,s,n,width,st,wall,round(elapsed,6),round(t,6),hashes[-1]])
    stats[s]=float(wall)
   out.flush()
   print(mode,k,stats,'delta',round(100*(stats['after']/stats['before']-1),1),'%',hashes[0]==hashes[1],flush=True)
   assert hashes[0]==hashes[1]
