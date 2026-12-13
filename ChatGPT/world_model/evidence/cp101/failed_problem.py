"""Retain and check the larger alpine role conflict instead of relaxing it."""
import json,shutil
from pathlib import Path
import numpy as np
from scipy import sparse
from world_model.coupled_landform import SurfaceRelationshipFailure
from world_model.evidence.cp101.fixtures import build
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    sources=[]
    for name in ('coupled_landform.py','evidence/cp101/fixtures.py','evidence/cp101/relationships.py'):
        source=a.root/'ChatGPT/world_model'/name;target=a.out/Path(name).name;shutil.copyfile(source,target)
        sources.append(dict(path=str(target),**file_identity(target)))
    try:build('sharp_alpine',6000.,ordered=True)
    except SurfaceRelationshipFailure as exc:
        path=a.out/'INFEASIBLE-PROBLEM.npz';np.savez_compressed(path,**exc.arrays)
        with np.load(path) as d:
            matrix=sparse.csr_matrix((d['relation_data'],d['relation_indices'],d['relation_indptr']),shape=tuple(d['relation_shape']))
            ray=d['dual_ray'];bound=d['relation_bound']
            product=float(bound@ray);stationarity=float(np.abs(matrix.T@ray).max());minimum=float(ray.min())
            top=np.argsort(-np.abs(ray))[:30]
            rows=[dict(row=int(r),original_row=int(d['original_rows'][r]),ray=float(ray[r]),
                bound=float(bound[r]),free_global_indices=d['free_global_indices'][matrix[r].indices].tolist(),
                coefficients=matrix[r].data.tolist()) for r in top]
        valid=product<-.1 and stationarity<1e-6 and minimum>=-1e-9
        (a.out/'CERTIFICATE.json').write_text(json.dumps(dict(status='INFEASIBILITY_PRESERVED_AND_INDEPENDENTLY_CHECKED',
            valid_dual_ray=bool(valid),bound_product=product,stationarity=stationarity,minimum=minimum,
            top_rows=rows,solver=exc.report,sources=sources,input= dict(path=str(path),**file_identity(path)),
            no_constraint_relaxed=True),indent=2)+'\n',encoding='utf-8')
        if not valid:raise RuntimeError('Infeasibility certificate could not be verified')
        print('Larger alpine conflict certificate retained and checked; no heights or relationships relaxed.')
    else:raise RuntimeError('Expected larger analytical conflict did not reproduce')


if __name__=='__main__':dispatch(main)
