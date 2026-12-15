"""Generate repeatable 720p screen motion with click markers on both sides of a cut."""
from pathlib import Path
import subprocess,json,os,math
base=Path(__file__).resolve().parent
def run(*args):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-n',*map(str,args)],check=True)
def store(p,obj): p.write_text(json.dumps(obj,separators=(',',':'))+'\n')
def make(path,source):
    if not path.exists():os.link(source,path)
def cursor(path,rate,duration,phase):
    if path.exists(): return
    def coords(t):return {'x':round(.5+.35*math.sin(phase+t*2),6),'y':round(.48+.35*math.cos(phase+t*3),6),'cursor_id':'pointer','time_ms':round(t*1000,4),'active_modifiers':[]}
    moves=[coords(i/rate) for i in range(duration*rate)]
    clicks=[{k:v for k,v in coords(s+offset).items() if k not in ('x','y')}|{'down':offset<.4,'cursor_num':1} for s in range(0,duration,2) for offset in (.3,.45)]
    store(path,{'moves':moves,'clicks':clicks})
def generate():
    media=base/'media'; media.mkdir(exist_ok=True)
    short=media/'short.mp4'
    long=media/'long.mp4'
    wav=media/'tone.wav'
    if not short.exists():
        run('-f','lavfi','-i','testsrc2=size=1280x720:rate=30:duration=10','-an','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-crf','25','-threads',2,'-g',60,'-bf',0,'-movflags','+faststart',short)
    if not long.exists():run('-stream_loop',179,'-i',short,'-c','copy','-movflags','+faststart',long)
    if not wav.exists():run('-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=11','-ac',2,'-c:a','pcm_s16le',wav)
    for video,count in ((short,300),(long,54000)):
        info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))['streams'][0]
        assert int(info['nb_frames'])==count and info['avg_frame_rate']=='30/1'
    for name,duration,rate,hidden,multi in [('dense',1800,60,False,False),('light',1800,15,False,False),('noevents',10,0,False,False),('short',10,60,False,False),('hidden',1800,60,True,False),('mixed',10,60,False,True)]:
        project=base/(name+'.cap')
        project.mkdir(exist_ok=True)
        make(project/'tone.wav',wav)
        sources=[]
        for i in range(1+multi):
            video=f'display-{i}.mp4'
            make(project/video,short if duration==10 else long)
            station={'display':{'path':video,'fps':30,'start_time':0}}
            if i==1:
                make(project/'camera.mp4',short)
                station['camera']={'path':'camera.mp4','fps':30,'start_time':0}
            if rate:
                ptr=media/f'cursor-{duration}-{rate}-{i}.json'
                cursor(ptr,rate,duration,i*3)
                station['cursor']=f'cursor-{i}.json'
                make(project/station['cursor'],ptr)
                station['keyboard']=f'keys-{i}.json'
                keys=[{'timeMs':s*1000+x,'key':'A','keyCode':'KeyA','down':x==200} for s in range(1,duration,2) for x in [200,250]]
                store(project/station['keyboard'],{'presses':keys})
            sources.append(station)
        meta={'pretty_name':name,'platform':'MacOS','segments':sources,'status':{'status':'Complete'},'cursorShapeVersion':1}
        config={'camera':{'hide':not multi},'cursor':{'hide':hidden,'type':'circle','raw':False,'interactionAnchors':True,'size':160},'screenMotionBlur':0,'clips':[{'index':i,'offsetsAutoCalculated':True} for i in range(len(sources))],'background':{'padding':0,'inset':0,'shadow':0,'rounding':0,'advancedShadow':None},'audio':{'mute':False,'improve':False},'timeline':{'segments':[{'recordingSegment':index,'timescale':1,'start':start,'end':start+5} for index,start in [(0,0),(int(multi),duration-5)]],'zoomSegments':[],'audioSegments':[{'start':0,'end':10,'track':0,'path':'tone.wav','name':'Synthetic tone','trimStart':0,'volumeDb':0,'enabled':True,'fadeIn':0,'fadeOut':0,'duration':11}]}}
        store(project/'recording-meta.json',meta)
        store(project/'project-config.json',config)
        print(name,rate*duration,'events per segment',flush=True)
if __name__=='__main__':generate()
