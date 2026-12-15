import sys,subprocess as sp,hashlib
from pathlib import Path
for s in sys.argv[1:]:
 f=Path(s)
 if not f.is_file():raise FileNotFoundError(f)
 n=sp.check_output(['ffprobe','-v','error','-of','csv=p=0','-show_entries','stream=width,height,pix_fmt,nb_frames',str(f)],text=True)
 w,h,fmt,count=n.strip().split(',')
 print(f,w,h,fmt,count,flush=True)
 with sp.Popen(['ffmpeg','-v','error','-nostdin','-xerror','-threads','3','-i',str(f),'-vf','alphaextract','-fps_mode','passthrough','-pix_fmt','gray','-threads','1','-f','rawvideo','-'],stdout=sp.PIPE) as p:
  hashes=[];nonzero=[]
  while data:=p.stdout.read(int(w)*int(h)):
   nonzero.append(len(data)-data.count(0));hashes.append(hashlib.sha1(data).hexdigest())
  assert p.wait()==0
  print('frames',len(hashes),'distinct alpha',len(set(hashes)),'repeated alpha',sum(a==b for a,b in zip(hashes,hashes[1:])),'empty',nonzero.count(0),'max visible',max(nonzero))
