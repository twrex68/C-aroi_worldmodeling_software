"""Joint surface construction at two physical sizes, with complete producer pins."""
import json,shutil,sys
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
    for name in ('coupled_landform.py','evidence/cp101/fixtures.py','evidence/cp101/relationships.py',
                 'district_descriptors.py'):
        source=a.root/'ChatGPT/world_model'/name;target=folder/Path(name).name;shutil.copyfile(source,target)
        sources.append(dict(original=name,saved=str(target),**file_identity(target)))
    records=[]
    for family in ('canyon_mesa','sharp_alpine','hill_plain'):
        for half in (4000.,6000.):
            result=build(family,half,ordered=True)
            path=a.out/(family+'-'+str(int(half))+'.npz')
            np.savez_compressed(path,**{k:v for k,v in result.items() if isinstance(v,np.ndarray)})
            with np.load(path) as saved:
                z=saved['height_m'];fixed=saved['fixed'];floor=saved['floor'];domain=saved['domain']
                exact=np.array_equal(z[fixed],saved['controls_m'][fixed])
                floor_exact=np.array_equal(z[floor],saved['floor_stage_m'][floor])
            rec,_=_d8_receivers(z,domain,50.);terminals=np.flatnonzero(rec<0)
            f=floor.ravel();exits=np.flatnonzero(f&(rec>=0)&~f[np.maximum(rec,0)])
            outlet=int(np.ravel_multi_index(result['declared_outlet'],z.shape))
            record=dict(family=family,core_extent_km=half*.002,physical_extent_km=result['physical_half_m']*.002,
                file=dict(path=str(path),**file_identity(path)),joint=result['joint_relationships'],
                counts=result['relationship_counts'],terminals=terminals.tolist(),declared_outlet=outlet,
                all_raw_cells_reach_declared_outlet=terminals.tolist()==[outlet],floor_exits=exits.tolist(),
                exact_controls=bool(exact),exact_floors=bool(floor_exact),
                unconstrained_residual=result['max_unconstrained_equation_residual'],
                final_stationarity=result['max_final_stationarity_residual'],F3_qualified=False)
            records.append(record)
            print(family,int(half),'terminals',len(terminals),'floor exits',len(exits),flush=True)
    (a.out/'ORDERED.json').write_text(json.dumps(dict(status='TWO_SIZE_JOINT_SURFACE_CONSTRUCTION',
        sources=sources,records=records,numpy=np.__version__,python=sys.version,
        no_post_solve_lifts_or_breaches=True,world_cells=0,no_production_expansion=True,morphology_acceptance=False),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':dispatch(main)
