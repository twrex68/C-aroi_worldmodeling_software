"""Add an explicit source-height reference to the same Stage F adapter.
REUSE CHECK: Stage F v19 owns warp/sampling; source-support v18 owns the later
drainage check. Parent behavior is exact when source_reference_yx is absent.
Basis: modeling/derivations/earth_feature_adaptation_v1.md, reference datum.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v19.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='dd8b205d9f306ebb975841100ffc6541ff694e62eb855a2a52772043b35ade41'
body=raw.decode('utf-8')
old='                        target_controls_m, target_xy_m, target_base_m):'
new='                        target_controls_m, target_xy_m, target_base_m, *, source_reference_yx=None):'
assert body.count(old)==1;body=body.replace(old,new)
old='    plane=np.linalg.lstsq(design,z[mask],rcond=None)[0]\n'
new='''    plane=np.linalg.lstsq(design,z[mask],rcond=None)[0]
    # Explicit source-height datum, for fitting a verified tributary's outlet
    # to its receiving bed. Preserve source longitudinal slopes and relative
    # ridge/valley relief; no zero-mean fit, arbitrary uplift or amplitude clamp.
    # A reference sample is NOT by itself a verified complete tributary/outlet.
    if source_reference_yx is not None:
        ref=np.asarray(source_reference_yx)
        if ref.shape!=(2,) or ref.dtype.kind not in 'iu':
            raise ValueError('Source height reference must be two integer sample indices')
        ry,rx=map(int,ref)
        if not (0<=ry<z.shape[0] and 0<=rx<z.shape[1]) or not mask[ry,rx]:
            raise ValueError('Source height reference outside eligible source support')
        plane=np.array([0.,0.,z[ry,rx]],dtype=np.float64)
'''
assert body.count(old)==1;body=body.replace(old,new)
old='    return result,mapped,report\n'
new='''    if source_reference_yx is not None:
        report['datum_mode']='explicit_source_height_reference'
        report['source_reference_yx']=[ry,rx]
        report['source_reference_height_m']=float(z[ry,rx])
        report['relative_below_reference_cells']=int(np.sum(relative<0))
        report['limitations'].append('Reference sample identity alone does not prove an outlet, complete tributary, joined bed or drainage continuity.')
    return result,mapped,report
'''
assert body.count(old)==1;body=body.replace(old,new)
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k!='adapt_earth_feature')
p=here/'l3_plains_stage_v20.py';data=body.encode('utf-8')
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
