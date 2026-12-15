import hashlib,sys,os,random,json,csv,subprocess,wave,time
from pathlib import Path
from statistics import median
os.chdir(Path(__file__).resolve().parent)
out=Path(sys.argv[1]).resolve()
out.mkdir(exist_ok=False)
def sha(f):
    with f.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
cases=[(p,k) for p in ['meeting','trim','short'] for k in ['mic','system','both']]
variants=['before','after']
pairs=6
jobs=[]
results=[]
configs={}
rng=random.Random(3592)
def check(f,dur):
    with wave.open(str(f)) as w:
        assert (w.getnchannels(),w.getframerate(),w.getsampwidth(),w.getnframes())==(2,48000,3,dur*48000)
        data=w.readframes(4800)
        assert any(data)
    return sha(f)
with (out/'raw.csv').open('w') as log:
    fields='case,track,pair,first,build,wall,cpu,rss,total,done,files,config,mic_sha,system_sha'.split(',')
    writer=csv.DictWriter(log,fieldnames=fields)
    writer.writeheader()
    for i in range(0,pairs+1):
        rng.shuffle(cases)
        for project,kind in cases:
            sides=variants if (i+len(project)+len(kind))%2==0 else variants[::-1]
            paths={}
            dur={'meeting':300,'trim':15,'short':12}[project]
            root=Path('fixtures',project+'.cap').resolve()
            for j,side in enumerate(sides):
                key=f'{project}-{kind}-{i}'
                dest=out/(key+'-'+side)
                src=root/'project-config.json'
                prior=sha(src)
                cp=subprocess.run(['bin/'+side,str(root),str(dest),'mic,system' if kind=='both' else kind],capture_output=True,text=True,check=True)
                result=json.loads(cp.stdout.strip().splitlines()[-1])
                assert result['done']==result['total']==dur*30*(2 if kind=='both' else 1)
                assert sorted(x.name for x in dest.iterdir())==[x for k,x in [('mic','Microphone.wav'),('system','System audio.wav')] if kind in [k,'both']]
                if i:
                    assert prior==sha(src)==configs[project]
                else:
                    configs[project]=sha(src)
                paths[side]=dest
                results.append(dict(case=project,track=kind,pair=i,first=int(j==0),build=side,config=prior,**result))
            rows=results[-2:]
            for typ,filename in [('mic','Microphone.wav'),('system','System audio.wav')]:
                if kind not in (typ,'both'):continue
                files=[paths[s]/filename for s in variants]
                digests=[check(f,dur) for f in files]
                assert digests[0]==digests[1]
                for row in rows:row[typ+'_sha']=digests[0]
                if i:jobs.append([key+'-'+typ,*[str(f.relative_to(out)) for f in files]])
                else:
                    for f in files:f.unlink()
            writer.writerows(rows)
            log.flush()
        print('completed',i,flush=True)
assert len(jobs)==pairs*12
(out/'jobs.json').write_text(json.dumps(jobs,indent=2))
with (out/'summary.csv').open('w') as f:
    table=csv.writer(f)
    table.writerow(['case','track','pairs']+[key+'_'+name for key in ('wall','cpu','rss') for name in ['before','after','change_pct']])
    for p,k in sorted(cases):
        row=[p,k,pairs]
        for key in ['wall','cpu','rss']:
            vals=[]
            for side in variants:
                sel=[r for r in results if r['pair'] and r['case']==p and r['track']==k and r['build']==side]
                assert len(sel)==pairs and sum(r['first'] for r in sel)==pairs//2
                vals.append(median(r[key] for r in sel))
            row.extend([round(x,6) for x in [*vals,100*(vals[1]/vals[0]-1)]])
        table.writerow(row)
        print(row)
