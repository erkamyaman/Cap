import hashlib,json,subprocess as sp,sys
from pathlib import Path
root=Path(__file__).resolve().parent
mode,name = sys.argv[1:]
path=Path(json.loads((root/'pairs.json').read_text())[name]['before' if mode=='negative' else mode])
info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_packets','-show_entries','stream=codec_name,width,height,pix_fmt,time_base,nb_frames,duration:packet=pts,dts,duration,size,pts_time','-of','json',str(path)]))
assert len(info['streams'])==1
s=info['streams'][0]; packets=info['packets']
assert s['codec_name']=='prores' and 'a' in s['pix_fmt'] and int(s['nb_frames'])==120
assert len(packets)==120 and all(abs(i/30-float(pkt['pts_time']))<0.00001 for i,pkt in enumerate(packets))
sha=hashlib.sha256()
read=0
cmd=['ffmpeg','-v','error','-nostdin','-xerror','-threads','3','-i',str(path),'-vf','alphaextract','-fps_mode','passthrough','-pix_fmt','gray','-threads','1','-f','rawvideo','-']
with sp.Popen(cmd,stdout=sp.PIPE) as proc:
 while chunk:=proc.stdout.read(1048576):
  if read==0 and mode=='negative': chunk=bytes([chunk[0]^1])+chunk[1:]
  sha.update(chunk)
  read+=len(chunk)
 assert proc.wait()==0 and read==120*s['width']*s['height']
out={'alpha_sha256':sha.hexdigest(),'file_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'stream':s,'timing_sha256':hashlib.sha256(json.dumps(packets,sort_keys=True).encode()).hexdigest()}
content=json.dumps(out,sort_keys=True)+'\n'
(root/mode/(name+'.json')).write_text(content)
print(content,end='')
