"""Outcome-free tests of design, key matching and metric schema."""
import collections,csv,hashlib,json,pathlib,subprocess,sys,tempfile,shutil,gzip,unittest
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from analyse import CORE,H,pair_values
from run_study import rows,validate_runs
class Design(unittest.TestCase):
    def test_cells(self):
        c=rows(ROOT/'design/cells.csv');u=rows(ROOT/'design/configurations.csv');k=rows(ROOT/'design/contrasts.csv')
        self.assertEqual(collections.Counter(x['family'] for x in c if x['block']=='base'),dict(H1=18,H2=24,H3=81,H4=36,H5=45,H6=144,H7=96))
        self.assertEqual((len(c),len(u),len(k)),(805,723,962))
        ids={x['config_id'] for x in u};cells={x['cell_id']:x for x in c}
        self.assertEqual(ids,{x['config_id'] for x in c})
        for x in k:
            for a in ('control','treatment'):
                self.assertEqual(cells[x[a+'_cell']]['config_id'],x[a+'_config'])
        self.assertEqual(len(ids),len(u))
        self.assertEqual([int(x['seed']) for x in rows(ROOT/'design/seeds.csv')],list(range(3101001,3101101)))
    def test_reproducible_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            target=pathlib.Path(d);shutil.copy(ROOT/'design/generate_manifest.py',target)
            subprocess.run([sys.executable,str(target/'generate_manifest.py')],stdout=subprocess.DEVNULL,check=True)
            for name in ['configurations.csv','cells.csv','contrasts.csv','seeds.csv','manifest_summary.json']:
                self.assertEqual((target/name).read_bytes(),(ROOT/'design'/name).read_bytes())
    def test_match_and_undefined(self):
        a,b,n=pair_values(np.array([1.,np.nan,3]),np.array([2.,6.,3.]))
        self.assertEqual(n,2);self.assertEqual((b-a).tolist(),[1,0])
        with self.assertRaises(ValueError):pair_values(np.array([1]),np.array([1,2]))
    def test_duplicate_and_missing_seed_fail(self):
        with tempfile.TemporaryDirectory() as d:
            f=pathlib.Path(d)/'toy.csv.gz'
            head='config_id,seed,external_arrivals,feedback_arrivals,releases,discarded,end_unfinished\n'
            with gzip.open(f,'wt') as w:w.write(head+'toy,1,2,0,1,0,1\n')
            validate_runs(f,{('toy',1)})
            with self.assertRaises(ValueError):validate_runs(f,{('toy',1),('toy',2)})
            with gzip.open(f,'wt') as w:w.write(head+'toy,1,2,0,1,0,1\ntoy,1,2,0,1,0,1\n')
            with self.assertRaises(ValueError):validate_runs(f,{('toy',1)})
    def test_schema(self):
        exe=pathlib.Path(sys.argv[0]).resolve() # executable supplied via env, not simulation
        import os
        exe=os.environ['PHASE2_TEST_EXE']
        schema=subprocess.check_output([exe,'--metric-schema'],text=True).strip().split(',')
        self.assertEqual(len(schema),len(set(schema)))
        self.assertFalse(set(CORE+sum(H.values(),[]))-set(schema))
if __name__=='__main__':unittest.main(verbosity=2)
