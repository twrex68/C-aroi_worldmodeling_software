"""Carry explicit physical edge drops through the existing guarded witness.
Default is F91 exactly. Reuse its forest bounds and quadratic terrain fitter;
no new solver, source extraction, or morphology acceptance threshold.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]; old=(p/'l3_plains_stage_v91.py').read_text(encoding='utf-8')
start=old.index('def guarded_earth_forest_witness('); end=old.index('\ndef fit_local_earth_receiving(',start)
f=old[start:end]
f=f.replace('receivers, bank_edges):','receivers, bank_edges, minimum_edge_drop_m=None):',1)
anchor='    order,ok=njit(cache=False)(route.kahn_order.py_func)(rr,vv)'
insert='''    required=None
    if minimum_edge_drop_m is not None:
        value=np.asarray(minimum_edge_drop_m,dtype=float)
        if value.shape!=b.shape or not np.isfinite(value[v]).all() or np.any(value[v]<0):raise ValueError('Guarded physical drops')
        linked=np.flatnonzero(v.ravel()&(r.ravel()>=0))
        inactive=~(f.ravel()[linked]|f.ravel()[r.ravel()[linked]])
        if np.any(value.ravel()[linked[inactive]]!=0) or np.any(value[v&(r<0)]!=0):raise ValueError('Drop on held or terminal edge')
        required=np.r_[value.ravel(),np.zeros(len(g))]
'''
assert f.count(anchor)==1; f=f.replace(anchor,insert+anchor)
f=f.replace('_earth_forest_bounds(bb,ff,rr,order,0.)','_earth_forest_bounds(bb,ff,rr,order,0.,required)')
f=f.replace('_earth_forest_bounds(bb,ff,rr,order,epsilon)','_earth_forest_bounds(bb,ff,rr,order,epsilon,required)')
f=f.replace('_earth_forest_reconstruct(bb,dd,ff,rr,order,cap,epsilon)','_earth_forest_reconstruct(bb,dd,ff,rr,order,cap,epsilon,required)')
anchor="    if np.any(actual<=0) or not np.array_equal(z[~f],b[~f]):raise ValueError('Guard witness reconstruction')"
insert='''    if required is not None:
        extra=np.where(r.ravel()[edges[:,0]]==edges[:,1],required[edges[:,0]],0.)
        drops=extra+np.minimum((actual-extra)*.5,epsilon*.5)
        if np.any(drops<extra) or np.any(actual<drops):raise ValueError('Physical guard drops not realized')
        report['required_edge_drops_preserved']=True
'''
assert f.count(anchor)==1; f=f.replace(anchor,insert+anchor)
new=old[:start]+f+old[end:]; target=p/'l3_plains_stage_v92.py'; assert not target.exists();target.write_text(new,encoding='utf-8')
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
assert all(b[k]==v for k,v in a.items() if k!='guarded_earth_forest_witness'); print(target)
