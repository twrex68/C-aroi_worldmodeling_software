"""Repair source-guided connectivity without replacing the approved fitter.
REUSE CHECK: v29 exact-boundary QP; erosion v4 Priority-Flood (Barnes et al.
2014, doi:10.1016/j.cageo.2013.04.024); source-support v19 physical D8.
The accepted source-atlas line already uses this flood/receiver combination.
Only the optional tree changes. Flooded heights are NOT the fitted terrain.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v29.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='247b6e5dffc8c376f8ad91ba8739ca1aa8acc8a11a76741172be13f3fbfe77bc'
body=raw.decode();old='                                    retained_terminal, metric):'
assert body.count(old)==1
body=body.replace(old,"                                    retained_terminal, metric, *, routing_method='excavation_cost'):")
mark='    cut=np.maximum(proposal.ravel()-root_height,0.);rows=[];cols=[];costs=[]'
start=body.index(mark);end=body.index('    upper=np.full(len(ids),np.inf)',start)
prior=body[start:end]
new='''    if routing_method not in ('excavation_cost','priority_flood'):
        raise ValueError('Unknown source routing method')
    if routing_method=='priority_flood':
        # The existing source-atlas algorithm supplies connectivity only. It
        # preserves strict descent outside filled depressions; it does not
        # replace fine GIS morphology with a filled surface. ALL terrain types
        # still require 6-12 fine GIS/image references and final comparisons.
        from numba import njit
        import cearoi_erosion_v4 as erosion
        import l3_source_support_v19 as support
        flood=njit(cache=False)(erosion.fill_epsilon.py_func)
        terrain=np.where(free,proposal,np.inf);seed=np.zeros(shape,bool)
        seed.ravel()[root_node]=True
        terrain.ravel()[root_node]=max(proposal.ravel()[root_node],root_height+1e-4)
        filled=flood(terrain,seed,1e-4,np.ones(8),False).reshape(shape)
        if not np.isfinite(filled[free]).all():raise ValueError('Disconnected source-guided editable domain')
        drainage=support.raw_drainage_transfer(filled,free,metric)
        if not np.all(drainage['terminals'][free]==root_node):raise ValueError('Flood tree does not reach fixed port')
        receivers=drainage['receivers'].ravel()[ids]
        parent=np.full(len(ids),-1,np.int64);other=ids!=root_node
        parent[other]=lookup[receivers[other]]
        if np.any(parent[other]<0):raise ValueError('Flood tree crosses held ownership')
    else:
'''+''.join('    '+line+'\n' for line in prior.splitlines())
body=body[:start]+new+body[end:]
mark='    return witness,edges,drops,report'
assert body.count(mark)==1
body=body.replace(mark,"""    if routing_method=='priority_flood':
        report['routing_method']='priority_flood_then_physical_steepest'
        report['cost_units']=None
        report['connectivity_only_fill_cells']=int(np.sum(filled[free]>proposal[free]+1e-9))
        report['connectivity_only_max_fill_m']=float(np.max(filled[free]-proposal[free]))
        report['limitations'][0]='Priority-flood connectivity is a numerical routing witness, not physical erosion or final filled terrain.'
    return witness,edges,drops,report""")
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k!='source_guided_drainage_witness')
data=('# REUSE CHECK v30: optional existing Priority-Flood source routing; see patcher.\n'+body).encode()
p=here/'l3_plains_stage_v30.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
