from pathlib import Path
import sys,subprocess as sp
root=Path(sys.argv[1])
cmd=[sys.executable,'verify.py','--out',str(root/'ra')]
for f in sorted(root.glob('*-before.mov')):
 key=f.name.removesuffix('-before.mov')
 if key.endswith('-0'):continue
 cmd+=['--pair',key,str(f),str(root/(key+'-after.mov'))]
sp.run(cmd,check=True)
