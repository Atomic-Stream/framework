import csv,statistics as st
from collections import defaultdict
data=defaultdict(list)
for r in csv.DictReader(open('runs.csv')):
  key=r.pop('group'),r.pop('case')
  data[key].append({k:float(v) for k,v in r.items()})
def m(g,c,key='releases'):return st.mean(r[key] for r in data[g,c])
def diff(g,c,control=None):
 a=data[control or (g,'A')];b=data[g,c]
 assert len(a)==len(b)==100 and [r['seed'] for r in a]==[r['seed'] for r in b]
 d=[y['releases']-x['releases'] for x,y in zip(a,b)]
 q=st.quantiles(d,n=10,method='inclusive')
 return [round(st.mean(d),3),round(q[0],2),round(q[-1],2),sum(x>0 for x in d)]
if __name__=='__main__':
 result=[]
 for g,c in list(data):
    q=diff(g,c,('Main',c) if g in ('PO loss','Dev loss','Switch') else None)
    a=dict(group=g,case=c,**{k:round(m(g,c,k),4) for k in data[g,c][0] if k!='seed'},**dict(zip(['change','p10_change','p90_change','wins'],q)))
    result.append(a)
    print(g,c,*[round(a[k],2) for k in ['releases','dev_discovery','po_build','without_build','blocked','queue12']],q)
 with open('summary.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=result[0]);w.writeheader();w.writerows(result)
