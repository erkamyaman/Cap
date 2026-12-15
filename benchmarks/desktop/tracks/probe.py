import hashlib,json,sys,wave
from pathlib import Path
variant,case=sys.argv[1:]
folder=Path(__file__).resolve().parent
source=Path(json.loads((folder/'pairs.json').read_text())[case]['before' if variant=='negative' else variant])
h=hashlib.sha256()
count=0
with wave.open(str(source)) as w:
    meta={'rate':w.getframerate(),'channels':w.getnchannels(),'width':w.getsampwidth(),'frames':w.getnframes()}
    assert (meta['rate'],meta['channels'],meta['width'])==(48000,2,3)
    while data:=w.readframes(65536):
        if not count:
            assert any(data)
            if variant=='negative':
                data=bytes([data[0]^1])+data[1:]
        count+=len(data)
        h.update(data)
    assert count==meta['frames']*6
meta['pcm_sha256']=h.hexdigest()
report=json.dumps(meta,indent=2,sort_keys=True)
(folder/variant/(case+'.json')).write_text(report+'\n')
print(report)
