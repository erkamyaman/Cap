from pathlib import Path
import csv,statistics,sys
d=Path(sys.argv[1])
data=list(csv.DictReader((d/'timings.csv').open()))
with (d/'summary.csv').open('w') as out:
 w=csv.writer(out)
 w.writerow(['scenario','pairs','metric','before','after','pct_time_saved','faster_pairs'])
 for mode in ['mix','idle','move']:
  for metric in ['export_secs','cpu_secs','wall_secs']:
   x,y=([float(r[metric]) for r in data if r['scenario']==mode and r['variant']==s and int(r['pair'])>0] for s in ['before','after'])
   if len(x)!=len(y) or not x:continue
   a,b=statistics.median(x),statistics.median(y)
   row=[mode,len(x),metric,round(a,5),round(b,5),round(100*(1-b/a),2),sum(j<i for i,j in zip(x,y))]
   print(*row);w.writerow(row)
