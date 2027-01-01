#!/usr/bin/env python3
"""Predeclared independent paired-seed summaries, conditional Monte Carlo intervals."""
import argparse,csv,gzip,json,pathlib,os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
from run_study import ROOT,verify,rows,sha
SEED=3101999;B=2000
# All families share core measures; targeted endpoints added by family.
CORE='releases external_releases feedback_releases releases_per_pair average_upstream average_admitted_wip average_total_inventory end_upstream end_wip end_unfinished end_queue_age_p90 end_upstream_age_p90 lead_completed_count lead_completed_p50 lead_completed_p90 mature_count mature_release_fraction mature_discard_fraction mature_incomplete_fraction week6_upstream week6_wip week12_upstream week12_wip week12_cumulative_releases week24_upstream week24_wip week24_cumulative_releases'.split()
BLOCK='po dev council orchestrator platform'.split()
STAFF='po dev'.split()
H={
'H1':[f'{prefix}blocked_{r}_h' for prefix in ('','tail_') for r in BLOCK],
'H2':'average_staff_waiting upstream_card_day_age_mean discarded'.split(),
'H3':'ready_build_wait_p90 assistance_hours'.split()+[f'{r}_{m}' for r in STAFF for m in ['occupied_hours','busy_fraction','assistance_hours','handover_hours','switch_hours','joint_hours','high_fraction']],
'H4':[f'tier{t}_{m}' for t in (1,2) for m in ('due','late','late_fraction','pending','pending_overdue','early_not_due','completed','decision_lead_p50','decision_lead_p90','first_service_wait_p50','first_service_wait_p90','pending_age_p90')]+['council_reserved_hours','council_setup_hours','orchestrator_vote_hours','architect_vote_hours','po_review_hours','orchestrator_used_coord_hours','overflow_days'],
'H5':[f'{r}_{m}' for r in STAFF for m in ('people','attended_hours','occupied_hours','busy_fraction','zero_attendance_weeks','high_fraction','individual_week_hours_mean','individual_week_hours_p90','individual_week_occup_p50','individual_week_occup_p90','uncovered_days_per_domain','uncovered_hours_per_domain','max_uncovered_days','handover_hours','repair_hours','protected_hours','documentation_hours')]+['async_handover_fallbacks','total_reserved_shared_hours','total_pair_attended_hours']+[f'{pay}_ratio_{ratio}' for pay in ('fullpay','prorata') for ratio in ('08','10','12')],
'H6':'worst_domain_releases domain_releases_p90 borrowed_releases borrowed_release_fraction borrowed_handoffs build_worker_domain_changes ready_build_wait_p90'.split()+[f'{r}_{m}' for r in STAFF for m in ('free_hours','busy_fraction','context_hours','handover_hours')],
'H7':'releases_per_attended_plus_reserved_hour total_reserved_shared_hours total_pair_attended_hours council_reserved_hours platform_reserved_hours platform_used_hours orchestrator_reserved_coord_hours orchestrator_used_coord_hours'.split()+[f'{prefix}blocked_{r}_h' for prefix in ('','tail_') for r in BLOCK],
}
def pair_values(a,b):
    if len(a)!=len(b):raise ValueError('Unmatched seed vectors')
    valid=np.isfinite(a)&np.isfinite(b)
    return a[valid],b[valid],valid.sum()
def distribution(x):
    if len(x)==0:return [None]*4
    return [float(np.mean(x)),*map(float,np.quantile(x,[.5,.1,.9]))]
def main():
    p=argparse.ArgumentParser();p.add_argument('results',type=pathlib.Path);a=p.parse_args()
    verify();root=a.results
    done=json.loads((root/'complete.json').read_text())
    if sha(root/'runs.csv.gz')!=done['sha256']['runs']:raise ValueError('Run artifact changed')
    conf=rows(ROOT/'design/configurations.csv'); seeds=[int(r['seed']) for r in rows(ROOT/'design/seeds.csv')]
    ids={r['config_id']:i for i,r in enumerate(conf)}; ss={s:i for i,s in enumerate(seeds)}
    with gzip.open(root/'runs.csv.gz','rt',newline='') as f:
        reader=csv.DictReader(f)
        # Match all requested names before accepting results, including category fields.
        metrics=list(dict.fromkeys(CORE+sum(H.values(),[])+['dominant_resource','tail_dominant_resource','pairs','horizon_days']))
        missing=set(metrics)-set(reader.fieldnames)
        if missing:raise ValueError(f'Missing metrics: {missing}')
        data=np.full((len(ids),len(ss),len(metrics)),np.nan);seen=set()
        for r in reader:
            k=(ids[r['config_id']],ss[int(r['seed'])])
            if k in seen:raise ValueError('Duplicate run '+str(k))
            seen.add(k);data[k]=[float(r[m]) if r[m] else np.nan for m in metrics]
        if len(seen)!=len(ids)*len(ss):raise ValueError('Incomplete run keys')
    inds={m:i for i,m in enumerate(metrics)}
    def rngweights(n):return np.random.default_rng(SEED).multinomial(n,[1/n]*n,size=B).astype(float)/n
    weights={n:rngweights(n) for n in range(2,len(ss)+1)}
    states=['PO','Developer','Council','Orchestrator','Platform']
    with (root/'config-summary.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['config_id','metric','defined_n','mean','median','p10','p90'])
        for cid,i in ids.items():
            for m,j in inds.items():
                x=data[i,:,j];x=x[np.isfinite(x)]
                if m in ('dominant_resource','tail_dominant_resource'):
                    for z,label in enumerate(states):w.writerow([cid,m+'_'+label,len(x),float(np.mean(x==z)),None,None,None])
                    w.writerow([cid,m+'_none',len(x),float(np.mean(x==-1)),None,None,None])
                else:w.writerow([cid,m,len(x),*distribution(x)])
    with (root/'paired-summary.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['contrast_id','family','kind','control_config','treatment_config','metric','matched_defined','control_mean','control_median','control_p10','control_p90','treatment_mean','treatment_median','treatment_p10','treatment_p90','paired_mean','absolute_mean_difference','relative_difference','paired_p10','paired_p90','positive','zero','negative','ci95_low','ci95_high','direction'])
        for r in rows(ROOT/'design/contrasts.csv'):
            ia,ib=ids[r['control_config']],ids[r['treatment_config']]
            names=list(dict.fromkeys(CORE+H[r['family']]))
            if r['kind']=='marginal_pair':names+=['marginal_releases_per_added_pair']
            if r['kind']=='capacity_perturbation':names+=['marginal_releases_per_extra_person_hour']
            for name in names:
                metric='releases' if name.startswith('marginal_releases') else name
                ca,cb,n=pair_values(data[ia,:,inds[metric]],data[ib,:,inds[metric]])
                delta=cb-ca
                if name.endswith('added_pair'):delta=delta/(int(conf[ib]['pairs'])-int(conf[ia]['pairs']))
                if name.endswith('extra_person_hour'):delta=delta/(int(conf[ib]['days'])*(2 if int(conf[ib]['perturb'])==3 else 1))
                if n:
                    dm=float(np.mean(delta));d10,d90=map(float,np.quantile(delta,[.1,.9]));rel=float(np.mean(cb-ca)/np.mean(ca)) if np.mean(ca)!=0 else None
                    if n>=2:lo,hi=map(float,np.quantile(weights[n]@delta,[.025,.975]))
                    else:lo=hi=None
                    direction='positive' if n==len(ss) and lo>0 else 'negative' if n==len(ss) and hi<0 else 'inconclusive'
                else:dm=d10=d90=rel=lo=hi=None;direction='undefined'
                w.writerow([r['contrast_id'],r['family'],r['kind'],r['control_config'],r['treatment_config'],name,n,*distribution(ca),*distribution(cb),dm,abs(dm) if dm is not None else None,rel,d10,d90,int(np.sum(delta>0)),int(np.sum(delta==0)),int(np.sum(delta<0)),lo,hi,direction])
    print('All predeclared paired contrasts written; directions are conditional simulation precision, not real-world confidence.')
if __name__=='__main__':main()
