"""Repair existing forest witness for measured fixed-interface slope duties.
REUSE CHECK: F58 forest bounds/reconstruction; same optional minimum-drop
constraints already supported by its quadratic fitter. No new terrain solver.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v58.py').read_text(encoding='utf-8')
def change(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
change('def _earth_forest_bounds(base,free,receiver,order,epsilon):','def _earth_forest_bounds(base,free,receiver,order,epsilon,required=None):')
change('cap[r]=min(cap[r],cap[i]-epsilon)','cap[r]=min(cap[r],cap[i]-epsilon-(0. if required is None else required[i]))')
change('def _earth_forest_reconstruct(base,desired,free,receiver,order,cap,epsilon):','def _earth_forest_reconstruct(base,desired,free,receiver,order,cap,epsilon,required=None):')
change('            low=result[r]+epsilon','            low=result[r]+epsilon+(0. if required is None else required[i])')
change('def prescribed_forest_witness(base_m,proposal_m,valid,allowed,receivers):','def prescribed_forest_witness(base_m,proposal_m,valid,allowed,receivers,minimum_edge_drop_m=None):')
change("    order,acyclic=njit(cache=False)(route.kahn_order.py_func)(r.ravel(),v.ravel())", """    required=None
    if minimum_edge_drop_m is not None:
        required=np.asarray(minimum_edge_drop_m,dtype=float)
        if required.shape!=b.shape or not np.isfinite(required[v]).all() or np.any(required[v]<0):raise ValueError('Required forest drops')
        active=f.ravel()[ids]|f.ravel()[dest]
        if np.any(required.ravel()[ids[~active]]!=0) or np.any(required[v&(r<0)]!=0):raise ValueError('Required drop on fixed or terminal edge')
        required=required.ravel()
    order,acyclic=njit(cache=False)(route.kahn_order.py_func)(r.ravel(),v.ravel())""")
change('_earth_forest_bounds(b.ravel(),f.ravel(),r.ravel(),order,0.)','_earth_forest_bounds(b.ravel(),f.ravel(),r.ravel(),order,0.,required)')
change('_earth_forest_bounds(b.ravel(),f.ravel(),r.ravel(),order,epsilon)','_earth_forest_bounds(b.ravel(),f.ravel(),r.ravel(),order,epsilon,required)')
change('_earth_forest_reconstruct(b.ravel(),d.ravel(),f.ravel(),r.ravel(),order,cap,epsilon)','_earth_forest_reconstruct(b.ravel(),d.ravel(),f.ravel(),r.ravel(),order,cap,epsilon,required)')
needle="    drops=np.minimum(actual*.5,epsilon*.5)\n    report.update(status='PRESCRIBED_FOREST_FEASIBLE_NOT_TERRAIN'"
change(needle,"""    drops=np.minimum(actual*.5,epsilon*.5)
    if required is not None:
        drops=required[edges[:,0]]+drops
        if np.any(actual<drops):raise ValueError('Required forest drop not realized')
        report['required_edge_drops_preserved']=True
    report.update(status='PRESCRIBED_FOREST_FEASIBLE_NOT_TERRAIN'""")
ast.parse(s);dest=p/'l3_plains_stage_v59.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
print(dest.name)
