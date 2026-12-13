"""Read the preserved CSC diagnostic with its actual frozen producer format."""
import json
from pathlib import Path
import numpy as np
from scipy import sparse
from world_model.safe_io import file_identity
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    path=Path('F:/LP-terrain/ChatGPT/world_model/evidence/cp101/conflict_r1/out/INFEASIBLE-PROBLEM.npz')
    with np.load(path) as d:
        # Frozen conflict_r1 producer stored Clarabel's CSC matrix. The failed
        # first reader assumed CSR; the original file is preserved unchanged.
        matrix=sparse.csc_matrix((d['relation_data'],d['relation_indices'],d['relation_indptr']),shape=tuple(d['relation_shape']))
        matrix.check_format(full_check=True)
        ray=d['dual_ray'];bound=d['relation_bound']
        stationarity=float(np.abs(matrix.T@ray).max());product=float(bound@ray);minimum=float(ray.min())
        top=np.argsort(-np.abs(ray))[:20]
        rows=[dict(row=int(r),original_row=int(d['original_rows'][r]),ray=float(ray[r]),bound=float(bound[r])) for r in top]
    valid=stationarity<1e-6 and minimum>=-1e-9 and product<-.1
    (a.out/'CERTIFICATE.json').write_text(json.dumps(dict(status='PRESERVED_PROBLEM_FORMAT_CORRECTED_READBACK',
        source=dict(path=str(path),**file_identity(path)),sparse_format='csc',valid_dual_ray=bool(valid),
        stationarity=stationarity,bound_product=product,minimum=minimum,top_rows=rows,
        original_evidence_unchanged=True,no_terrain_or_bound_changed=True),indent=2)+'\n',encoding='utf-8')
    if not valid:raise RuntimeError('Dual ray remains unqualified; use independent exact lower-bound contradiction')
    print('Preserved infeasible CSC problem and its dual ray independently verified.')


if __name__=='__main__':dispatch(main)
