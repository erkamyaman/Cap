import statistics as st,csv,pathlib
rows=list(csv.DictReader(open("timings.csv")))
assert len(rows)==81
out=csv.writer(open('summary.csv','w'))
out.writerow(['case','pairs','median_before_ms','median_after_ms','reduction_pct','min_paired_change_ms','max_paired_change_ms','candidate_faster_pairs'])
for name in dict.fromkeys(a['case'] for a in rows):
 records=[r for r in rows if r['case']==name and int(r['pair'])!=0]
 assert len(records)==8 and sum(i['candidate_first']=='true' for i in records)==4
 medians=[st.median(int(i[k])/1e6 for i in records) for k in ['stock_ns','candidate_ns']]
 delta=[(int(i['candidate_ns'])-int(i['stock_ns']))/1e6 for i in records]
 a,b=medians
 out.writerow([name,len(records),round(a,4),round(b,4),round((a-b)/a*100,2),round(min(delta),4),round(max(delta),4),sum(d<0 for d in delta)])
