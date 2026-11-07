"""Enumerate actual recipient confluences instead of one cut per source unit.
REUSE CHECK: F41 source courses and retained per-unit source indices already
contain the required branch nodes; no graph extraction or renderer replacement.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v41.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e2610d5fedc22edde450b509c8335156ac7bf0c724a88dc6b7884787b425b154'
body=raw.decode();old='                candidates=[];parents=units if units else [None]'
new=r'''                candidates=[];parents=[]
                for unit,known in zip(units,unit_nodes):
                    pbank=banks[unit['bank_index']];source=known['source_indices'];pr=pbank['receivers'].ravel()
                    degree=np.bincount(pr[source],minlength=pbank['height_m'].size)
                    for src,q in zip(source,known['coordinates_yx']):
                        if degree[src]<2:continue
                        if all(tuple(q+d) in occupied for d in stencil if np.any(d)):continue
                        parent=dict(unit);parent['attachment_yx_global']=q.tolist();parent['attachment_source_index']=int(src)
                        parent['attachment_height_m']=float(pbank['height_m'].ravel()[src]+unit['datum_shift_m']);parents.append(parent)
                if not units:parents=[None]'''
assert body.count(old)==1;body=body.replace(old,new)
body=body.replace("target=np.asarray(parent['outlet_yx_global']) if parent is not None else np.array([0,0])", "target=np.asarray(parent['attachment_yx_global']) if parent is not None else np.array([0,0])")
body=body.replace("offset=(parent['outlet_height_m'] if parent is not None else root_height_m)", "offset=(parent['attachment_height_m'] if parent is not None else root_height_m)")
# Preserve exact chosen recipient identity in the candidate tuple and receipt.
body=body.replace('rotation,shift,moved,offset,target))','rotation,shift,moved,offset,target,-1 if parent is None else parent[\'attachment_source_index\']))')
body=body.replace('cost,quarter,parent_id,rotation,shift,moved,offset,target=chosen','cost,quarter,parent_id,rotation,shift,moved,offset,target,parent_source_index=chosen')
body=body.replace('datum_shift_m=offset,parent_unit=parent_id,','datum_shift_m=offset,parent_unit=parent_id,parent_source_index=parent_source_index,')
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k!='compose_earth_branch_units')
data=('# REUSE CHECK v42: complete recipient confluence inventory; see patcher.\n'+body).encode();p=here/'l3_plains_stage_v42.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
check=(here/'_scratch/earth_branch_composition_check_20261101_v2.py').read_text().replace('import l3_plains_stage_v41 as F','import l3_plains_stage_v42 as F').replace("out=ev/'branch_composition_20261101_v2'","out=ev/'branch_composition_20261101_v3'")
check=check.replace('progress={}\ntry:',"progress={}\ndef observe(event):\n progress.update(event);save('unit_%02d.json'%event['completed_units'],event)\ntry:")
check=check.replace('observer=lambda event:progress.update(event)','observer=observe')
cp=here/'_scratch/earth_branch_composition_check_20261101_v3.py'
if cp.exists():assert cp.read_text()==check
else:cp.write_text(check,encoding='utf-8')
print(p.name,hashlib.sha256(data).hexdigest())
