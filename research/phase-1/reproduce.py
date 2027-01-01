#!/usr/bin/env python3
"""Rerun the published synthetic models in temporary directories, compare every CSV field.
No external data, network, or dependencies beyond Python 3.11+ (Node optional separately)."""
from pathlib import Path
import argparse, csv, concurrent.futures, json, math, shutil, subprocess, sys, tempfile, time
ROOT=Path(__file__).resolve().parent
STUDIES=[
 ('flow-AE','flow',['scenarios.py'],['ae_runs.csv','ae_summary.csv']),
 ('flow-effort','flow',['overnight.py'],['overnight_runs.csv','overnight_summary.csv']),
 ('council-stress','council',['council.py'],['council_runs.csv','council_summary.csv']),
 ('council-guide','council',['aligned.py'],['guide_runs.csv','guide_summary.csv']),
 ('council-adaptive','council',['adaptive.py'],['adaptive_runs.csv','adaptive_summary.csv']),
 ('po','po',['experiment.py','summarise.py'],['runs.csv','summary.csv']),
 ('hydra','hydra',['hydra.py','summarise.py'],['runs.csv','summary.csv']),
]
def identify(r):return tuple(r.get(k,'') for k in ('group','case','seed'))
def records(p):
 with p.open(newline='') as f:
  reader=csv.DictReader(f); fields=reader.fieldnames; rows={}
  for r in reader:
   key=identify(r);assert key not in rows,(p,key);rows[key]=r
 return fields,rows

def same(x,y):
 if x==y:return True
 try:return math.isclose(float(x),float(y),rel_tol=1e-12,abs_tol=1e-10)
 except (ValueError,TypeError):return False

def compare(expected,generated):
 a,x=records(expected); b,y=records(generated)
 assert a==b,(expected,'fields differ')
 assert set(x)==set(y),(expected,'keys differ',len(x),len(y))
 errors=[]; total=0
 for k,r in x.items():
  for field in a:
   if not same(r[field],y[k][field]):
    total+=1
    if len(errors)<8:errors.append({'key':k,'field':field,'archived':r[field],'rerun':y[k][field]})
 return {'file':expected.name,'rows':len(x),'fields':len(a),'cells':len(x)*len(a),'mismatches':total,'examples':errors}
def execute(spec):
 label,folder,commands,files=spec;start=time.monotonic()
 with tempfile.TemporaryDirectory(prefix='atomic-reproduce-') as tmp:
  tmp=Path(tmp);shutil.copytree(ROOT/'models'/folder,tmp/'model'); tmp=tmp/'model'
  log=[]
  try:
   for command in commands:
    r=subprocess.run([sys.executable,command],cwd=tmp,capture_output=True,text=True,check=True)
    log.append(r.stdout)
   items=[compare(ROOT/'results'/folder/f,tmp/f) for f in files]
   return {'study':label,'status':'pass' if not any(x['mismatches'] for x in items) else 'mismatch','seconds':round(time.monotonic()-start,2),'files':items}
  except Exception as exc:
   return {'study':label,'status':'error','seconds':round(time.monotonic()-start,2),'error':str(exc),'stderr':getattr(exc,'stderr','')}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--jobs',type=int,default=3);p.add_argument('--study',choices=[s[0] for s in STUDIES],action='append');p.add_argument('--out',type=Path);args=p.parse_args()
 todo=[s for s in STUDIES if not args.study or s[0] in args.study];results=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
  for f in concurrent.futures.as_completed([pool.submit(execute,s) for s in todo]):
   x=f.result();results.append(x);print(x['study'],x['status'],x['seconds'],'seconds',flush=True)
 report={'python':sys.version,'comparison':'All fields, matched by group/case/seed; numeric tolerances rtol 1e-12, atol 1e-10','studies':sorted(results,key=lambda x:x['study'])}
 print(json.dumps(report,indent=2));
 if args.out:args.out.write_text(json.dumps(report,indent=2)+'\n')
 return int(any(r['status']!='pass' for r in results))
if __name__=='__main__':raise SystemExit(main())
