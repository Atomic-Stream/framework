#!/usr/bin/env python3
"""Frozen batch executor. Refuses outcome runs without published freeze commit."""
import argparse, csv, gzip, hashlib, json, os, pathlib, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
ROOT=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def verify():
    hashes=json.loads((ROOT/'audit/freeze.json').read_text())
    for name,digest in hashes['sha256'].items():
        if sha(ROOT/name)!=digest:raise ValueError(f'Freeze mismatch: {name}')
    return hashes
def validate_runs(path,expected):
    with gzip.open(path,'rt',newline='') as f:
        seen=set()
        for row in csv.DictReader(f):
            k=(row['config_id'],int(row['seed']))
            if k not in expected or k in seen:raise ValueError(f'Unexpected/duplicate run key {k}')
            if int(float(row['external_arrivals']))+int(float(row['feedback_arrivals']))!=int(float(row['releases']))+int(float(row['discarded']))+int(float(row['end_unfinished'])):raise ValueError(f'Conservation failed {k}')
            seen.add(k)
        if seen!=expected:raise ValueError(f'Missing run keys: {len(expected-seen)}')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--commit',required=True,help='Published GitHub commit SHA containing exact frozen files')
    p.add_argument('--execute',action='store_true',required=True)
    p.add_argument('--output',type=pathlib.Path,required=True)
    p.add_argument('--workers',type=int,default=min(8,os.cpu_count() or 1))
    a=p.parse_args()
    if not re.fullmatch('[0-9a-f]{40}',a.commit):p.error('Full 40-character published Git commit SHA required')
    hashes=verify();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    meta=dict(commit=a.commit,freeze_sha256=sha(ROOT/'audit/freeze.json'),manifest_sha256=sha(ROOT/'design/configurations.csv'),seeds_sha256=sha(ROOT/'design/seeds.csv'))
    m=out/'execution.json'
    if m.exists() and json.loads(m.read_text())!=meta:raise ValueError('Output belongs to a different frozen study')
    m.write_text(json.dumps(meta,indent=2)+'\n')
    configurations=rows(ROOT/'design/configurations.csv');seeds=[int(r['seed']) for r in rows(ROOT/'design/seeds.csv')]
    exe=out/'model'
    subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Wpedantic',str(ROOT/'engine/model.cpp'),'-o',str(exe)],check=True)
    with (out/'self-test.log').open('w') as f:subprocess.run([str(exe),'--self-test'],stdout=f,stderr=subprocess.STDOUT,check=True)
    (out/'runtime.txt').write_text(sys.version+'\n'+subprocess.check_output(['g++','--version'],text=True))
    parts=out/'parts';parts.mkdir(exist_ok=True)
    kinds=['runs','domains','workers']
    def chunk(start,stop):
        name=f'{start:04d}-{stop:04d}'
        prefix=parts/name;marker=parts/(name+'.complete')
        expected={(r['config_id'],s) for r in configurations[start:stop] for s in seeds}
        gz={k:pathlib.Path(f'{prefix}.{k}.csv.gz') for k in kinds}
        if marker.exists():
            if json.loads(marker.read_text())!={k:sha(v) for k,v in gz.items()}:raise ValueError(f'Completed chunk checksum mismatch {name}')
            validate_runs(gz['runs'],expected);return name
        attempt=1
        while (parts/f'{name}.attempt{attempt}.log').exists():attempt+=1
        with (parts/f'{name}.attempt{attempt}.log').open('w') as log:
            subprocess.run([str(exe),'--outcomes',str(ROOT/'design/configurations.csv'),str(start),str(stop),str(seeds[0]),str(seeds[-1]),str(prefix)],stdout=log,stderr=subprocess.STDOUT,check=True)
        for k in kinds:
            raw=pathlib.Path(f'{prefix}.{k}.csv')
            with raw.open('rb') as src,gzip.open(gz[k],'wb',compresslevel=3) as dest:shutil.copyfileobj(src,dest)
            raw.unlink()
        validate_runs(gz['runs'],expected)
        marker.write_text(json.dumps({k:sha(v) for k,v in gz.items()}))
        return name
    batches=[(i,min(i+4,len(configurations))) for i in range(0,len(configurations),4)]
    failures=[]
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        future={pool.submit(chunk,i,j):(i,j) for i,j in batches}
        for f in as_completed(future):
            try:print('COMPLETE',f.result(),flush=True)
            except Exception as exc:failures.append(dict(batch=future[f],error=str(exc)));print('FAIL',failures[-1],flush=True)
    (out/'failures.json').write_text(json.dumps(failures,indent=2)+'\n')
    if failures:raise SystemExit('One or more chunks failed; no aggregate generated. Logs kept. Correct only technical problems with versioned changes.')
    for kind in kinds:
        destination=out/(kind+'.csv.gz');tmp=out/(kind+'.tmp.gz')
        with gzip.open(tmp,'wb',compresslevel=3) as w:
            header=None
            for i,j in batches:
                with gzip.open(parts/f'{i:04d}-{j:04d}.{kind}.csv.gz','rb') as r:
                    h=r.readline()
                    if header is None:header=h;w.write(h)
                    elif h!=header:raise ValueError('Schema mismatch')
                    shutil.copyfileobj(r,w)
        tmp.replace(destination)
    validate_runs(out/'runs.csv.gz',{(r['config_id'],s) for r in configurations for s in seeds})
    (out/'complete.json').write_text(json.dumps(dict(expected_runs=len(configurations)*len(seeds),sha256={k:sha(out/(k+'.csv.gz')) for k in kinds}),indent=2)+'\n')
if __name__=='__main__':main()
