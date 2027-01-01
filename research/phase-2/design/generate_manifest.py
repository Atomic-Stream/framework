#!/usr/bin/env python3
"""Outcome-free construction of all protocol v0.1 cases and contrasts."""
import csv, hashlib, itertools as it, json, pathlib
ROOT=pathlib.Path(__file__).resolve().parent
BASE=dict(pairs=5,days=60,week_hours=35,arrivals=3.,build=4.,discovery=6.,customer=3.,agent=4.,tier1=.60,revision=.25,cv=.30,maintenance=.20,council=2.,orch=1.,platform=3.,dep=.25,wip=4,policy=0,assist=0,switch=0.,assist_eff=1.,council_setup=0.,roster=0,absence=0,hand=.75,mismatch=.15,protect=0.,pool=0,imbalance=0,arrangement=0,context=1.,borrow_eff=1.,scaled=0,scale_schedule=0,perturb=0,priority=0)
# enum: policy 0 fixed,1 protected,2 adaptive,3 standing;
# assist 0 fixed,1 targeted,2 broad; roster 0 standard,1 equal PO,
# 2 PO Hydra,3 equal both,4 full Hydra; pool 0 dedicated,1 cohort,2 shared;
# perturb 0 none,1 PO,2 Dev,3 Council,4 Orchestrator,5 Platform.
configs={}; cells=[]; contrasts=[]
def add(family,block,profile,arm,**kw):
    d=dict(BASE,**kw)
    # Deduplicate semantically inactive borrowed-transfer costs/skill and roster parameters:
    if d['pool']==0:d.update(context=1.,borrow_eff=1.,arrangement=d['arrangement'])
    if d['assist']==0:d['assist_eff']=1.
    if d['roster']==0:d.update(hand=.75,mismatch=.15)
    if d['absence']==2 and d['roster']==0:d['absence']=1 # no partner correlation possible
    # canonical configuration ID independent of generation order.
    canon=json.dumps(d,sort_keys=True,separators=(',',':'))
    cid=hashlib.sha256(canon.encode()).hexdigest()[:16]
    assert cid not in configs or configs[cid]==d
    configs[cid]=d
    cell_id=f'{family}-{len(cells)+1:04d}'
    cells.append(dict(cell_id=cell_id,family=family,block=block,profile=profile,arm=str(arm),config_id=cid))
    return cells[-1]
def pair(a,b,kind):
    assert a['family']==b['family']
    contrasts.append(dict(contrast_id=f'K{len(contrasts)+1:04d}',family=a['family'],kind=kind,control_cell=a['cell_id'],treatment_cell=b['cell_id'],control_config=a['config_id'],treatment_config=b['config_id'],profile=b['profile']))
def group(f,b,profile,arms,params):
    return [add(f,b,profile,a,**dict(params,**kw)) for a,kw in arms]
def against_first(g,kind):
    for x in g[1:]:pair(g[0],x,kind)
def allpairs(g,kind):
    for a,b in it.combinations(g,2):pair(a,b,kind)
F='H1'
for dis,c in it.product([4.,6.,10.],[2.,3.]):
    g=group(F,'base',f'discovery={dis},council={c}',[(n,dict(build=n)) for n in [20.,10.,4.]],dict(discovery=dis,council=c));allpairs(g,'speed')
for build in [20.,10.,4.]:
    g=group(F,'diagnostic',f'build={build}',[(n,dict(perturb=i)) for i,n in enumerate(['none','PO','Dev','Council','Orchestrator','Platform'])],dict(build=build));against_first(g,'capacity_perturbation')
for ar,c in it.product([2.,3.,5.],[2.,3.]):
    g=group('H2','base',f'arrivals={ar},council={c}',[(str(n) if n else 'unlimited',dict(wip=n)) for n in [4,2,8,0]],dict(arrivals=ar,council=c));allpairs(g,'wip')
def h3(block,profile,params):
    g=group('H3',block,profile,[(n,dict(assist=i)) for i,n in enumerate(['fixed','targeted','broad'])],params);allpairs(g,'assistance');return g
for b,d,s in it.product([4.,10.,20.],[4.,6.,10.],[.25,.5,1.]):
    h3('base',f'build={b},discovery={d},switch={s}',dict(build=b,discovery=d,switch=s))
g=h3('skill','eff=0.5',dict(switch=.25,assist_eff=.5));h3('skill','eff=1',dict(switch=.25))
for i in [1,2]:
    a=add('H3','skill_cross','skill',f'{i}:1',assist=i,switch=.25)
    b=add('H3','skill_cross','skill',f'{i}:0.5',assist=i,switch=.25,assist_eff=.5);pair(a,b,'assistance_eff')
def h4(block,profile,params):
    g=group('H4',block,profile,[(n,dict(policy=i)) for i,n in enumerate(['fixed','protected','adaptive','standing'])],params);allpairs(g,'decision');return g
for n,t in it.product([5,8,12],[.4,.6,.8]):h4('base',f'pairs={n},tier1={t}',dict(pairs=n,tier1=t))
g0=h4('setup','setup=0',dict(pairs=8));g1=h4('setup','setup=0.25',dict(pairs=8,council_setup=.25))
for a,b in zip(g0,g1):pair(a,b,'decision_setup')
def h5(block,profile,params):
    g=group('H5',block,profile,[(n,dict(roster=i)) for i,n in enumerate(['standard','equal_po','po_hydra','equal_both','full_hydra'])],params);against_first(g,'roster');pair(g[1],g[2],'extra_po_capacity');pair(g[3],g[4],'extra_both_capacity');pair(g[2],g[4],'additional_dev_hydra');return g
for a,(h,m) in it.product(range(3),[(.5,.05),(.75,.15),(1.5,.30)]):
    h5('base',f'absence={a},hand={h},mismatch={m}',dict(absence=a,hand=h,mismatch=m))
g0=h5('protection','protected=0',dict(absence=1))
for p in [.10,.20]:
    g=h5('protection',f'protected={p}',dict(absence=1,protect=p))
    for a,b in zip(g0,g):pair(a,b,'protected_capacity')
def h6(block,profile,params):
    g=group('H6',block,profile,[(n,dict(pool=i)) for i,n in enumerate(['dedicated','cohort','shared'])],dict(pairs=8,**params));allpairs(g,'pool');return g
for b,im,ct,a in it.product([4.,20.],[0,1,2],[.25,1.,2.,4.],[0,1]):
    h6('base',f'build={b},imbalance={im},context={ct},absence={a}',dict(build=b,imbalance=im,context=ct,absence=a))
for im in [1,2]:
    g0=h6('arrangement',f'imbalance={im},alternating',dict(imbalance=im))
    g1=h6('arrangement',f'imbalance={im},grouped',dict(imbalance=im,arrangement=1))
    for a,b in zip(g0,g1):pair(a,b,'arrangement')
    g2=h6('borrow_skill',f'imbalance={im},eff=0.5',dict(imbalance=im,borrow_eff=.5))
    for a,b in zip(g0,g2):pair(a,b,'borrow_eff')
def h7(block,profile,params,sizes):
    g=[]
    for p in sizes:
        g.append(group('H7',block,profile+f',pairs={p}',[(n,dict(scaled=i)) for i,n in enumerate(['fixed','scaled'])],dict(params,pairs=p,scale_schedule=1)))
        pair(g[-1][0],g[-1][1],'scaled_capacity')
    for gg,hh in zip(g,g[1:]):
        for a,b in zip(gg,hh):pair(a,b,'marginal_pair')
    return g
for b,dep in it.product([4.,10.],[.25,.5,.75]):
    h7('base',f'build={b},dep={dep}',dict(build=b,dep=dep),[2,4,5,6,8,10,12,15])
for n,dep in it.product([8,12,15],[.25,.75]):
    g=group('H7','diagnostic',f'pairs={n},dep={dep}',[(label,dict(perturb=i)) for i,label in enumerate(['none','PO','Dev','Council','Orchestrator','Platform'])],dict(pairs=n,dep=dep,scale_schedule=1));against_first(g,'capacity_perturbation')
profiles={
'fast_feedback':dict(customer=1.),'slow_feedback':dict(customer=7.),
'short_agent':dict(agent=1.),'long_agent':dict(agent=12.),
'low_revision':dict(revision=.10),'high_revision':dict(revision=.40),
'low_maintenance':dict(maintenance=.10),'high_maintenance':dict(maintenance=.40),
'homogeneous':dict(cv=0.),'variable':dict(cv=.60),
'reduced_week':dict(week_hours=28),'expanded_week':dict(week_hours=40),
'changed_priority':dict(priority=1),
'compound_stress':dict(customer=7.,revision=.40,maintenance=.40,cv=.60,week_hours=28),
'compound_favourable':dict(customer=1.,revision=.10,maintenance=.10,cv=0.,week_hours=40),
'longer_horizon':dict(days=120),
}
for k,v in profiles.items():
    h3('robustness',k,dict(switch=.25,**v))
    h4('robustness',k,dict(pairs=8,**v))
    h6('robustness',k,dict(imbalance=1,**v))
    h7('robustness',k,v,[6,8,12])
# explicit map of matched contrast endpoints, no simulation data.
def write(name,rows,keys=None):
    if keys is None:keys=list(rows[0])
    with (ROOT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
if __name__=='__main__':
    write('configurations.csv',[dict(config_id=k,**v) for k,v in sorted(configs.items())])
    write('cells.csv',cells)
    write('contrasts.csv',contrasts)
    seeds=list(range(3101001,3101101))
    write('seeds.csv',[dict(seed=s) for s in seeds])
    base=[x for x in cells if x['block']=='base']
    expected={'H1':18,'H2':24,'H3':81,'H4':36,'H5':45,'H6':144,'H7':96}
    assert {h:sum(x['family']==h for x in base) for h in expected}==expected
    assert len(base)==444
    assert len({x['cell_id'] for x in cells})==len(cells)
    assert all(x['config_id'] in configs for x in cells)
    idset={x['cell_id'] for x in cells}
    assert all(x['control_cell'] in idset and x['treatment_cell'] in idset for x in contrasts)
    report=dict(protocol='7180d3388f09bff967715c2479f1de3cdf15b12c',base_nominal=len(base),base_nominal_by_family=expected,all_nominal_cells=len(cells),unique_configurations=len(configs),paired_contrasts=len(contrasts),seeds_per_configuration=len(seeds),planned_outcome_runs=len(configs)*len(seeds),seed_first=seeds[0],seed_last=seeds[-1],bootstrap_seed=3101999,bootstrap_resamples=2000)
    (ROOT/'manifest_summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
