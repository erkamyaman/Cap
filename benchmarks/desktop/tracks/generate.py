import subprocess, json,os
from pathlib import Path
root=Path('fixtures')
root.mkdir(exist_ok=True)
def run(out,*args):
    if out.exists():return
    subprocess.run(['ffmpeg','-nostdin','-v','error','-n',*args,str(out)],check=True)
for duration,rate in [(300,48000),(12,44100)]:
    name='meeting' if rate==48000 else 'short'
    project=root/(name+'.cap')
    rel=Path("content/segments/segment-0")
    d=project/rel
    d.mkdir(parents=True,exist_ok=True)
    run(d/'display.mp4','-f','lavfi','-i',f'color=0x1d314e:s=1280x720:r=30:d={duration}','-an','-pix_fmt','yuv420p','-c:v','libx264','-preset','ultrafast','-crf','23','-g','60','-bf','0','-threads','3','-movflags','+faststart')
    run(d/'audio-input.m4a','-f','lavfi','-i',f'sine=frequency=449:sample_rate={rate}:duration={duration}','-c:a','aac','-b:a','96k')
    run(d/'system_audio.m4a','-f','lavfi','-i',f'sine=frequency=751:sample_rate={rate}:duration={duration}','-f','lavfi','-i',f'sine=frequency=953:sample_rate={rate}:duration={duration}','-filter_complex','[0:a][1:a]amerge=inputs=2[out]','-map','[out]','-c:a','aac','-b:a','192k')
    files={'display':'display.mp4','mic':'audio-input.m4a','system_audio':'system_audio.m4a'}
    seg={k:{'path':str(rel/f),'start_time':0.0} for k,f in files.items()}
    seg['display']['fps']=30
    meta={'pretty_name':name,'platform':'MacOS','segments':[seg],'status':{'status':'Complete'}}
    config={'camera':{'hide':True},'cursor':{'hide':True},'clips':[{'index':0,'offsetsAutoCalculated':True}],'audio':{'mute':False,'improve':False},'timeline':{'segments':[{'recordingSegment':0,'timescale':1,'start':0,'end':duration}],'zoomSegments':[],'audioSegments':[]}}
    def save(project):
        (project/'recording-meta.json').write_text(json.dumps(meta,indent=2)+'\n')
        (project/'project-config.json').write_text(json.dumps(config,indent=2)+'\n')
    save(project)
    if duration==300:
        trim=root/'trim.cap'
        (trim/rel).mkdir(parents=True,exist_ok=True)
        for f in files.values():
            if not (trim/rel/f).exists():os.link(d/f,trim/rel/f)
        config['timeline']['segments']=[{'recordingSegment':0,'timescale':1,'start':32,'end':40},{'recordingSegment':0,'timescale':1,'start':268,'end':275}]
        save(trim)
    print('generated',name,flush=True)
