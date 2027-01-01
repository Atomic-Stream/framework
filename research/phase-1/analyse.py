#!/usr/bin/env python3
"""Independent aggregation and invariants from run-level CSVs; no simulations or client data."""
from pathlib import Path
import csv, collections, statistics as st, math, json
ROOT=Path(__file__).resolve().parent
MAP={'A-E':'flow/ae_runs.csv','Effort':'flow/overnight_runs.csv','Council stress':'council/council_runs.csv','Council guide':'council/guide_runs.csv','Council adaptive':'council/adaptive_runs.csv','PO':'po/runs.csv','Hydra':'hydra/runs.csv','Mini':'mini/runs.csv'}
RES=['PO','Developer','Council','Orchestrator','Platform','none']
def read(f):
 with (ROOT/'results'/f).open(newline='') as h:return list(csv.DictReader(h))
def write(f,rows):
 p=ROOT/'results'/f;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def numeric(v):
 try:return float(v)
 except (ValueError,TypeError):return None
def quant(v):
 p=st.quantiles(v,n=10,method='inclusive');return p[0],p[-1]
def groups():
 data={};allrows=0
 for study,f in MAP.items():
  rr=read(f);allrows+=len(rr)
  for r in rr:
   k=(study,r.get('group',''),r['case']);d=data.setdefault(k,{})
   seed=int(r['seed']);assert seed not in d,(k,seed);d[seed]=r
   def N(k):return float(r[k])
   if 'open12' in r:
    assert N('started')==N('approved')+N('open12')
    assert 10+2*N('approved')==N('released12')+N('builds_left12')+N('openbuild')
    assert 0<=N('po')<=35 and 0<=N('developer')<=35
   elif study=='PO':
    assert N('started')==N('approved')+N('open_proposals')
    assert 10+2*N('approved')>=N('releases')+N('queue12')
   elif study=='Hydra':
    assert 0<=N('busy')<=100 and 0<=N('high')<=100 and N('work')<=N('attended')
   else:
    assert N('pre_release_wip')<=N('pairs')*N('wip') and N('released')>=0
  assert len(rr)>0
 for k,v in data.items():
  if k[0]=='Mini':assert len(v)==50
  elif k[0]=='Hydra':assert sorted(v)==list(range(100,150))
  else:assert sorted(v)==list(range(100,200))
 return data,allrows
D,N=groups()
def vals(k,field):return [float(r[field]) for r in D[k].values()]
def mean(k,field):return st.mean(vals(k,field))
def delta(a,b,field):
 assert D[a].keys()==D[b].keys()
 return [float(D[b][s][field])-float(D[a][s][field]) for s in D[a]]
def stats(v):
 a,b=quant(v);return dict(mean=round(st.mean(v),6),sd=round(st.stdev(v),6),p10=round(a,6),p90=round(b,6),min=min(v),max=max(v))
def main():
 aggregate=[];mini=[]
 for k,rr in D.items():
  for field,v in next(iter(rr.values())).items():
   if field in ('case','seed','group') or numeric(v) is None:continue
   vv=vals(k,field);assert all(math.isfinite(x) for x in vv)
   aggregate.append(dict(study=k[0],group=k[1],case=k[2],metric=field,n=len(vv),**stats(vv)))
  if k[0]=='Mini':
   row=dict(case=k[2],n=len(rr),pairs=next(iter(rr.values()))['pairs'],released_mean=round(mean(k,'released'),4),released_p10=round(quant(vals(k,'released'))[0],3),released_p90=round(quant(vals(k,'released'))[1],3),mean_completed_lead_workdays=round(mean(k,'lead'),4),pre_release_wip=round(mean(k,'pre_release_wip'),4))
   for field in ('current_constraint','whole_run_constraint'):
    for r in RES:row[field+'_'+r]=sum(x[field]==r for x in rr.values())
   mini.append(row)
 write('audit_aggregate.csv',aggregate);write('mini/summary.csv',mini)
 comparisons=[]
 def add(a,b,f):
  x=delta(a,b,f);comparisons.append(dict(study=b[0],group=b[1],control_group=a[1],control=a[2],case=b[2],metric=f,n=len(x),**stats(x),higher=sum(p>0 for p in x),equal=sum(p==0 for p in x)))
 for k in D:
  study,g,c=k
  if study=='A-E':a=(study,'','A');f='released12'
  elif study=='Effort':a=(study,'',c.split()[0]+' fixed');f='released12'
  elif study=='PO':a=(study,'Main',c) if g in ('PO loss','Dev loss','Switch') else (study,g,'A');f='releases'
  elif study=='Hydra':a=(study,'base' if g=='high friction' else g,'Pair');f='releases'
  elif study=='Council guide':a=(study,'','Coverage 40%' if c.startswith('Coverage') else 'Guide block');f='released12'
  elif study=='Council stress':a=(study,'','Fixed');f='released12'
  elif study=='Council adaptive':a=('Council guide','','Coverage 40%' if '40%' in c else 'Guide coverage');f='released12'
  elif study=='Mini':
   if c.startswith('8 Pairs slow '):a=(study,'','8 Pairs slow dedicated')
   elif c.startswith('8 Pairs '):a=(study,'','8 Pairs')
   elif c.startswith('12 Pairs '):a=(study,'','12 Pairs')
   elif c in ('Reference','2x','5x'):a=(study,'','Reference')
   else:a=(study,'','5x')
   f='released'
  if a!=k:add(a,k,f)
 write('paired_differences.csv',comparisons)
 print(f'Independent raw-record checks: {N} records, {len(D)} configurations, {len(aggregate)} metric summaries. All passed.')
 print('Mini comparisons:')
 for r in comparisons:
  if r['study']=='Mini' and r['case'] in ['Cohort','Shared','8 Pairs cohort','8 Pairs shared','8 Pairs slow cohort','8 Pairs slow shared','Dev assistance','12 Pairs','12 Pairs Council 4h']:print(r['control'],r['case'],r['mean'],r['p10'],r['p90'])
if __name__=='__main__':main()
