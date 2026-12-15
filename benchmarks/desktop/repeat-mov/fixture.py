from pathlib import Path
import subprocess as sp,zlib,struct,json
def chunk(kind,payload):
 return struct.pack('!I',len(payload))+kind+payload+struct.pack('!I',zlib.crc32(kind+payload))
def make_png():
 header=struct.pack('!IIBBBBB',32,36,8,6,0,0,0)
 pixels=b''.join(b'\0'+b''.join((bytes([212,235,255,255]) if 1<=x<y//2 else bytes([10,17,36,225]) if x<=y//2 else bytes(4)) for x in range(32)) for y in range(36))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(pixels))+chunk(b'IEND',b'')
def generate(mode):
 p=Path(mode+'.cap'); p.mkdir(exist_ok=True)
 (p/'arrow.png').write_bytes(make_png())
 meta={"pretty_name":"Repeat MOV", "sharing":None, "segments":[{"display":{"path":"display.mp4","fps":30,"start_time":0.0},"cursor":"cursor.json"}],"cursors":{"a":{"imagePath":"arrow.png","hotspot":{"x":0.12,"y":0.07}}},"status":{"status":"Complete"}}
 (p/'recording-meta.json').write_text(json.dumps(meta))
 moves=[]
 for i in range(120*2+1):
  f=i/2
  x=.19; y=.38
  if mode=='move': x+=f/210; y+=f/780
  if mode=='mix':
   x+=min(f,19)/100+max(0,min(f-69,18))/100
   if 51<=f<68: x=y=-1.
  moves.append(dict(time_ms=i*1000/60,active_modifiers=[],x=x,y=y,cursor_id="a"))
 (p/'cursor.json').write_text(json.dumps(dict(clicks=[],moves=moves)))
 if not (p/'display.mp4').exists():
  sp.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','color=c=gray:size=1920x1080:duration=4:rate=30','-c:v','libx264','-threads','1','-preset','ultrafast','-pix_fmt','yuv420p',str(p/'display.mp4')],check=True)
for mode in ['idle','move','mix']:generate(mode)
