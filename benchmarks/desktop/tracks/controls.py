import json,subprocess,hashlib,tempfile
from pathlib import Path
def sha(f):
    with f.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
def run(side,typ,dest,stop=None):
    cmd=['bin/'+side,str(Path('fixtures/short.cap').resolve()),str(dest.resolve()),typ]
    if stop is not None:cmd.append(str(stop))
    run=subprocess.run(cmd,text=True,check=True,capture_output=True)
    info=json.loads(run.stdout.strip().splitlines()[-1])
    if stop is not None:assert info['files']==0 and info['done']>=stop
    return info
def frames(path):
    stream=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-map','0:v:0','-f','framemd5','-'])
    rows=[x for x in stream.splitlines() if not x.startswith(b'#')]
    assert len(rows)==360
    return hashlib.sha256(b'\n'.join(rows)).hexdigest()
def mixed():
    results={}
    for typ in ['screen','screen,mic','screen,system','screen,mic,system']:
        values=[]
        for side in ['before','after']:
            with tempfile.TemporaryDirectory(dir='.') as td:
                out=Path(td)
                info=run(side,typ,out)
                expected=['Screen.mp4']+(['Microphone.wav'] if 'mic' in typ else [])+(['System audio.wav'] if 'system' in typ else [])
                assert sorted(f.name for f in out.iterdir())==sorted(expected)
                values.append({'screen':frames(out/'Screen.mp4'),'steps':info['total'],**{w.name:sha(w) for w in out.glob('*.wav')}})
        assert values[0]==values[1], (typ,values)
        results[typ]=values[0]
        print('Matched',typ,flush=True)
    return results
def cancel():
    results={}
    for typ,stop in [('mic',15),('system',23),('mic,system',400),('screen,mic',370)]:
        for side in ['before','after']:
            with tempfile.TemporaryDirectory(dir='.') as td:
                out=Path(td)
                old={f:b'preexisting' for f in ['Microphone.wav','System audio.wav','Screen.mp4']}
                for f,data in old.items():(out/f).write_bytes(data)
                info=run(side,typ,out,stop)
                assert {p.name:p.read_bytes() for p in out.iterdir()}==old
                results[typ+'-'+side]=info['done']
                print('Cancellation left existing files intact',typ,side,flush=True)
    return results
Path('controls.json').write_text(json.dumps({'video':mixed(),'cancel':cancel()},indent=2))
