"""One small wall/crest joint inequality problem before expanding the probe."""
import json,shutil
from pathlib import Path
import numpy as np
from world_model.evidence.cp101.fixtures import build
from world_model.district_descriptors import _d8_receivers
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    sources=[];folder=a.out/'producer';folder.mkdir()
    for name in ('coupled_landform.py','evidence/cp101/fixtures.py','evidence/cp101/relationships.py'):
        source=a.root/'ChatGPT/world_model'/name;target=folder/Path(name).name;shutil.copyfile(source,target)
        sources.append(dict(original=name,saved=str(target),**file_identity(target)))
    records=[]
    for family in ('canyon_mesa','sharp_alpine','hill_plain'):
        result=build(family,4000.,ordered=True)
        path=a.out/(family+'-4000.npz')
        np.savez_compressed(path,**{k:v for k,v in result.items() if isinstance(v,np.ndarray)})
        rec,_=_d8_receivers(result['height_m'],result['domain'],50.)
        terminals=np.flatnonzero(rec<0)
        floor=result['floor'].ravel();validrec=rec>=0
        exits=np.count_nonzero(floor&validrec&~floor[np.maximum(rec,0)])
        record=dict(family=family,file=dict(path=str(path),**file_identity(path)),
            joint=result['joint_relationships'],counts=result['relationship_counts'],
            terminals=terminals.tolist(),floor_exits=int(exits),
            exact_controls=bool(np.array_equal(result['height_m'][result['fixed']],result['controls_m'][result['fixed']])),
            F3_qualified=False)
        records.append(record);print(family,'joint',record['joint'],'floor exits',exits,flush=True)
    (a.out/'ORDERED.json').write_text(json.dumps(dict(status='COMPACT_JOINT_ROLE_CONSTRUCTION',sources=sources,records=records,
        world_cells=0,no_production_expansion=True,morphology_acceptance=False),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':dispatch(main)
