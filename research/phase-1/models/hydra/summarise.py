import csv,statistics as st
from collections import defaultdict
R=defaultdict(list)
for row in csv.DictReader(open('runs.csv')):
 k=row.pop('group'),row.pop('case')
 R[k].append({k:float(v) for k,v in row.items()})
def m(g,c,k):return st.mean(r[k] for r in R[g,c])
def change(g,c,k):
 base=R[g if g!='high friction' else 'base','Pair']
 dif=[b[k]-a[k] for a,b in zip(base,R[g,c])]
 q=st.quantiles(dif,n=10,method='inclusive')
 return [round(v,2) for v in (st.mean(dif),q[0],q[-1])]
if __name__=='__main__':
 rows=[]
 for g,c in list(R):
    assert [r['seed'] for r in R[g,c]]==list(range(100,150))
    r=dict(group=g,case=c,**{k:round(m(g,c,k),4) for k in R[g,c][0] if k!='seed'})
    for k in ['busy','work','releases','high']:
        r.update({k+'_'+key:v for key,v in zip(['delta','p10','p90'],change(g,c,k))})
    rows.append(r);print(g,c,*[round(r[k],2) for k in 'work busy high releases days_no_po second_plus backup'.split()],change(g,c,'busy'))
 with open('summary.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
