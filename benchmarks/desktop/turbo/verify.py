"""Verify all measured pairs from benchmark.py after timing."""
from pathlib import Path
import csv,sys,json,hashlib,os,subprocess,shutil,statistics,collections
root=Path(__file__).resolve().parent
out=root/sys.argv[1]
dest=root/'evidence'
dest.mkdir(exist_ok=True)
rows=[r for r in csv.DictReader((out/'timings.csv').open()) if int(r['pair'])>0]
assert len(rows)==96
pairs=collections.defaultdict(dict)
by_case=collections.defaultdict(list)
for r in rows:
    group=f"{r['case']}-c{r['chunks']}"
    name=f"{group}-{r['pair']}"
    pairs[name][r['variant']]=out/f"{name}-{r['variant']}.mp4"
    by_case[group].append(r)
summary=[]
for name in sorted(by_case):
    group=by_case[name]
    assert len(group)==12 and len(set(r['config_hash'] for r in group))==1
    line={'group':name}
    for metric in ['wallSecs','cpuSecs','peakRssMb','prepareMs']:
        x={side:[float(r[metric]) for r in sorted(group,key=lambda r:int(r['pair'])) if r['variant']==side] for side in ['before','after']}
        for side,v in x.items():line[metric+'_'+side]=statistics.median(v)
        line[metric+'_pct']=(statistics.median(x['after'])/statistics.median(x['before'])-1)*100
        line[metric+'_wins']=sum(a<b for b,a in zip(x['before'],x['after']))
    summary.append(line)
    print(name,[round(v,3) for k,v in line.items() if k!='group'],flush=True)
with (dest/'summary.csv').open('w') as f:
    writer=csv.DictWriter(f,summary[0].keys())
    writer.writeheader();writer.writerows(summary)
for path in ('timings.csv','binaries.json'):shutil.copy(out/path,dest/path)
if 'summary' in sys.argv:sys.exit()
assert len(pairs)==48
cmd=['python3','ra/verify.py','--out',str(out/'ra')]
for name,pair in sorted(pairs.items()):
    cmd+=['--pair',name,str(pair['before']),str(pair['after'])]
if not (out/'ra/replay.json').exists():subprocess.run(cmd,check=True,cwd=root)
replay=json.loads((out/'ra/replay.json').read_text())
assert replay['passed']==len(pairs) and replay['skipped']==0
for f in ('negative-control.md','negative-control.json','hidden-control.json','hidden-control.md','record.json','replay.json'):
    shutil.copy(out/'ra'/f,dest/f)
for f in ('before','after'):shutil.copytree(out/'ra'/f,dest/f,dirs_exist_ok=True)
def video(path):
    data=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(path),'-map','0:v:0','-fps_mode','passthrough','-f','framehash','-hash','sha256','-']).decode()
    frames=[x.split(',')[-1].strip() for x in data.splitlines() if not x.startswith('#')]
    assert len(frames)==300
    return frames
hashes=[]
frames_by_blob={}
for name,pair in sorted(pairs.items()):
    record={'case':name}
    frames={}
    for side,path in pair.items():
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        record[side+'_mp4']=digest
        if digest not in frames_by_blob:frames_by_blob[digest]=video(path)
        frames[side]=frames_by_blob[digest]
        record[side+'_decoded']=hashlib.sha256(''.join(frames[side]).encode()).hexdigest()
    assert frames['before']==frames['after'],name
    hashes.append(record)
with (dest/'video.csv').open('w') as f:
    writer=csv.DictWriter(f,hashes[0].keys());writer.writeheader();writer.writerows(hashes)
for side in ('before','after'):
    control=video(pairs['hidden-c2-1'][side]); target=video(pairs['dense-c2-1'][side])
    changed=[i for i,(a,b) in enumerate(zip(control,target)) if a!=b]
    assert 149 in changed and 150 in changed and len(changed)>=295
    print(side,len(changed),'frames distinguish visible/hidden cursor, both sides of the cut included')
    (dest/('visibility-'+side+'.json')).write_text(json.dumps({'differing_frames':changed,'visible_frame_sha256':target,'hidden_frame_sha256':control}))
print('MP4 byte-exact',sum(i['before_mp4']==i['after_mp4'] for i in hashes),'of',len(hashes))
print('decoded picture exact',len(hashes),'of',len(hashes),'unique video files hashed',len(frames_by_blob))
