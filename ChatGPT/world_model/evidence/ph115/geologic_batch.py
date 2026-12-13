"""Compare the evolved rock bodies with a geologically structured initial state."""
import concurrent.futures,json
from pathlib import Path
from types import SimpleNamespace
from world_model.evidence.ph115.families import run
from world_model.evidence.ph115.structure import geology
from world_model.evidence.ph115.source import freeze
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

def child(root,work,out,family):
    a=SimpleNamespace(root=Path(root),work=Path(work),out=Path(out))
    return run(a,family,size=129,years=3000.,dt=.625,initializer=geology)

def main(a):
    assert declared.record()['declaration']['no_world_region'];freeze(a)
    with concurrent.futures.ProcessPoolExecutor(max_workers=3) as pool:
        futures=[pool.submit(child,str(a.root),str(a.work),str(a.out),name)
            for name in ('canyon_mesa','sharp_alpine','hill_plain')]
        reports=[f.result() for f in futures]
    (a.out/'FAMILIES.json').write_text(json.dumps(reports,indent=2)+'\n')
    print('Three structured rock bodies evolved at native 50 m and saved with restart states.')

if __name__=='__main__':dispatch(main)
