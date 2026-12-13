"""Check the registry formats, locators, source record and bulk export."""
import argparse,json,os,unittest
from pathlib import Path
from world_model.obligations import declared
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    tests=unittest.defaultTestLoader.loadTestsFromName('world_model.tests.test_obligations_registry')
    with (a.out/'AUDIT.txt').open('w',encoding='utf-8') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(tests)
    if not result.wasSuccessful():raise SystemExit(1)
