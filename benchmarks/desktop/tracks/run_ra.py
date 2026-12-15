from pathlib import Path
import json,subprocess,sys
run=Path(sys.argv[1])
jobs=json.loads((run/'jobs.json').read_text())
cmd=[sys.executable,'verify.py','--out',str(run/'ra')]
for case,b,a in jobs: cmd+=['--pair',case,str(run/b),str(run/a)]
subprocess.run(cmd,check=True)
