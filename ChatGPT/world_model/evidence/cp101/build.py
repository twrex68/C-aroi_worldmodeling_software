"""Build compact native coupled surfaces before any larger terrain dispatch."""
import json,shutil,sys
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.district_descriptors import _d8_receivers
from world_model.evidence.cp101.fixtures import build
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    sources=[];producer=a.out/'producer';producer.mkdir()
    for relative in ('ChatGPT/world_model/coupled_landform.py','ChatGPT/world_model/evidence/cp101/fixtures.py',
                     'ChatGPT/world_model/district_descriptors.py'):
        source=a.root/relative;target=producer/Path(relative).name;shutil.copyfile(source,target)
        sources.append(dict(original=relative,saved=str(target),**file_identity(target)))
    (a.out/'PRODUCER.json').write_text(json.dumps(dict(sources=sources,python=sys.version,
        numpy=np.__version__,analytical_only=True,no_earth_height_seed=True),indent=2)+'\n',encoding='utf-8')
    rows=[]
    for family in ('canyon_mesa','sharp_alpine','hill_plain'):
        for half_m in (4000.,6000.):
            result=build(family,half_m)
            path=a.out/f'{family}-{int(half_m)}.npz'
            np.savez_compressed(path,**{k:v for k,v in result.items() if isinstance(v,np.ndarray)})
            with np.load(path) as stored:
                height=stored['height_m'];floor=stored['floor'];fixed=stored['fixed']
                np.testing.assert_array_equal(height[fixed],stored['controls_m'][fixed])
                np.testing.assert_array_equal(height[floor],stored['floor_stage_m'][floor])
            rec,_=_d8_receivers(height,result['domain'],50.)
            terminals=np.flatnonzero(rec<0)
            outlet=np.ravel_multi_index(result['declared_outlet'],height.shape)
            rows.append(dict(family=family,core_extent_km=2*half_m/1000.,
                physical_extent_km=2*result['physical_half_m']/1000.,spacing_m=50.,
                file=dict(path=str(path),**file_identity(path)),
                exact_fixed_heights=True,exact_floor_heights=True,
                iterations=result['iterations'],floor_iterations=result['floor_iterations'],
                unconstrained_equation_residual=result['max_unconstrained_equation_residual'],
                terminals=terminals.tolist(),declared_outlet=int(outlet),
                all_raw_cells_reach_declared_outlet=terminals.tolist()==[int(outlet)],
                free_terminal_count=int((~fixed.ravel()[terminals]).sum()),
                F3_qualified=False,world_cells=0))
            print(family,int(half_m),'terminals',len(terminals),'free',rows[-1]['free_terminal_count'],flush=True)
    (a.out/'BUILD.json').write_text(json.dumps(dict(status='COUPLED_NATIVE_MATH_AND_GEOMETRY_PROBES',
        rows=rows,no_post_solve_conditioning=True,no_production_expansion=True,
        morphology_acceptance=False),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':dispatch(main)
