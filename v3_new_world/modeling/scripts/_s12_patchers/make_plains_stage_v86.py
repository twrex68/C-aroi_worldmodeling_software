"""Permit reference-guided profile initialization without old-height fitting.
REUSE CHECK: F85 supplied guidance, route3 topology, existing gradient fitter.
The soft old-height objective still creates a 2.119-km epsilon-grade pool.
Generated heights are not authored locks; keep the receiving anchor and use
source-guided drops as an initial profile, released again during erosion.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v85.py').read_text(encoding='utf-8')
old='reference_ids, *, seconds_limit=90., observer=None):'
new='reference_ids, *, seconds_limit=90., observer=None, height_objective=True):'
assert s.count(old)==1;t=s.replace(old,new)
old="    area=abs(metric['gxx']*metric['gyy']-metric['gxy']*metric['gyx']).ravel();mass=area[ids]/np.mean(area[ids])"
new='''    if type(height_objective) is not bool:raise ValueError('Height objective selector must be boolean')
    if not height_objective:
        # ALL subclasses still need 6-12 GIS/image references and final
        # morphology comparison. These are initial conditions, never authored
        # channel constraints or a universal physical slope floor.
        import cearoi_route_v3 as route
        restricted=np.where(mask.ravel(),parent,-1)
        order,ok=_earth_njit(cache=False)(route.kahn_order.py_func)(restricted,mask.ravel())
        if not ok:raise ValueError('Receiving-profile cycle')
        steps=np.zeros(z.size);steps[ids]=length
        values=_earth_integrate_profile_guidance(order,restricted,z.ravel(),grade,steps)
        drops=values[ids]-values[q]
        if not np.all(drops>0) or values[roots[0]]!=z.ravel()[roots[0]]:raise ValueError('Reference-profile integration failed')
        return dict(indices=selected,height_m=values[selected]),dict(status='REFERENCE_GUIDED_INITIAL_PROFILE_NOT_TERRAIN',
            receiving_anchor_exact=True,profile_cells=len(selected),minimum_drop_m=float(drops.min()),
            reference_ids=list(reference_ids),grade_m_per_km_range=(1000*np.array([np.min(drops/length),np.max(drops/length)])).tolist(),
            height_objective=False,limitations=['Source-course means guide the regional profile, not final morphology.',
            'All internal profile points must be released during physical evolution; only authored/receiving obligations remain fixed.',
            'Full-surface detail, longitudinal shape, actual drainage, lateral context and novelty still require checks.'])
'''+old
assert t.count(old)==1;t=t.replace(old,new)
t+='''


@_earth_njit(cache=False)
def _earth_integrate_profile_guidance(order,parent,base,grade,steps):
    values=base.copy()
    for i in range(len(order)-1,-1,-1):
        p=order[i];q=parent[p]
        if q>=0:values[p]=values[q]+.5*(grade[p]+grade[q])*steps[p]
    return values
'''
funcs=lambda code:{n.name:ast.dump(n) for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t);assert all(after[k]==v for k,v in before.items() if k!='fit_earth_receiving_profile')
(p/'l3_plains_stage_v86.py').write_text(t,encoding='utf-8',newline='\n')
print('F86: opt-in reference-profile initialization; other functions exact')
