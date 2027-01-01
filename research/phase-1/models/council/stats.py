import csv,statistics as st,os
def read(n):return list(csv.DictReader(open(n+'.csv')))
rows={}
for f in ['council','guide','adaptive']:
 if not os.path.exists(f+'_runs.csv'):continue
 for r in read(f+'_runs'):
  name=r.pop('case');rows.setdefault(name,[]).append({k:float(v) for k,v in r.items()})
def m(n,k):return st.mean(r[k] for r in rows[n])
def rate(n,k,d):return 100*m(n,k)/m(n,d) if m(n,d) else 0
if __name__=='__main__':
 for n in rows:print(n,*[round(m(n,k),1) for k in 'queue6 queue12 released12 builds_left12 voter_hours late async_done pending_late mean2 mean3 tail2 tail3 pending5'.split()],round(rate(n,'late','async_done'),1))
