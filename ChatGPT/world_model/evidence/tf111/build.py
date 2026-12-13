"""Build actual contiguous terrain plus physical receivers, restart and pins."""
import json,shutil,time
from pathlib import Path
import numpy as np
from world_model.evidence.tf111.continuous import build
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    producer=a.out/'producer';producer.mkdir();sources=[]
    for name in ('evidence/tf111/terrain.py','evidence/tf111/continuous.py','evidence/tf111/build.py','evidence/fv31/form.py','evidence/fv32/relief.py','landscape_incision.py','district_descriptors.py'):
        path=a.root/'ChatGPT/world_model'/name;target=producer/Path(name).name;shutil.copyfile(path,target)
        sources.append(dict(path=name,saved=str(target),**file_identity(target)))
    records=[]
    import os
    halves=[float(v) for v in os.environ.get('CEAROI_TF_HALVES','6400').split(',')]
    for family in os.environ.get('CEAROI_TF_FAMILIES','canyon_mesa,sharp_alpine,hill_plain').split(','):
        for half in halves:
            start=time.monotonic();result=build(family,half)
            path=a.out/f'{family}-{int(half)}.npz'
            np.savez_compressed(path,**{k:v for k,v in result.items() if isinstance(v,np.ndarray)})
            with np.load(path) as saved:np.testing.assert_array_equal(saved['height_m'],result['height_m'])
            report={k:v for k,v in result.items() if not isinstance(v,np.ndarray)}
            records.append(dict(report,file=dict(path=str(path),**file_identity(path)),elapsed_s=time.monotonic()-start))
            print(family,half,'saved',result['height_m'].shape,flush=True)
    (a.out/'TERRAIN.json').write_text(json.dumps(dict(records=records,sources=sources,
        actual_elevation_surfaces=True,target_field=False,source_height_transfer=False,
        LP_site_bindings=False,production_expansion_held=True,morphology_acceptance=False),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':dispatch(main)
