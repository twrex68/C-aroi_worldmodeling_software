"""Parameterize the existing branch inspector for preserved corrected fields.
REUSE CHECK: v13 already renders source/fit/imagery at fixed scale; remove its
first-fixture paths/counts while preserving the default input identities.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'_scratch/earth_source_inspection_20261031_v13.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='1f24d8eae3e112c7c776a590af40ae09fa91b3ec95887ad16e2387be55a568ec'
body=raw.decode();anchor="    for key in ('branch-review','out'):ap.add_argument('--'+key,required=True)"
assert body.count(anchor)==1;body=body.replace(anchor,anchor+"\n    ap.add_argument('--composition');ap.add_argument('--fit-readback')")
body=body.replace("    src=ev/'branch_composition_20261101_v3';check=ev/'branch_fit_readback_20261101'","    src=Path(a.composition) if a.composition else ev/'branch_composition_20261101_v3';check=Path(a.fit_readback) if a.fit_readback else ev/'branch_fit_readback_20261101'")
body=body.replace("'Whole connected field: 11.55 x 6.90 km'","f'Whole connected field: {z.shape[1]*.075:.2f} x {z.shape[0]*.075:.2f} km'")
body=body.replace("'12,869 valid cells; every cell reaches the test outlet.'","f'{receipt[\"valid_cells\"]:,} valid cells; every cell reaches the test outlet.'")
body=body.replace("'2,159 prescribed source edges descend.'","f'{receipt[\"prescribed_edges\"]:,} prescribed source edges descend.'")
body=body.replace("'1,871 retain their original steepest receiver.'","f'{receipt[\"actual_receiver_matches\"]:,} retain their original steepest receiver.'")
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)};after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k!='inspect_branch_review')
p=here/'_scratch/earth_source_inspection_20261031_v14.py';data=body.encode()
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
