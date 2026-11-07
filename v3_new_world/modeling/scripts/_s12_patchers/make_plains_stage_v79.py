"""Refresh qualified source gradients on reopened numerical fitting space.
REUSE CHECK: F78 retained-neighbourhood sampler (F76), S23 policy support,
and the existing gradient join. Prior gradients inherited fitted detail loss;
new opt-in refresh reuses the same source differences and regional bed once.
Default branch remains exact; accepted core heights are held by the caller.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v78.py').read_text(encoding='utf-8');t=s
old='north_step_m, primary_centres_yx, feature_key, retained=None, regional_bed_m=None):'
new='north_step_m, primary_centres_yx, feature_key, retained=None, regional_bed_m=None, refresh_mutable_source_gradients=False):'
assert t.count(old)==1;t=t.replace(old,new)
anchor='    prior_owner=None;domain=free\n'
addition='''    if type(refresh_mutable_source_gradients) is not bool:
        raise ValueError('Source-gradient refresh must be boolean')
    if refresh_mutable_source_gradients and retained is None:
        raise ValueError('Source-gradient refresh requires retained placements and regional bed')
'''
assert t.count(anchor)==1;t=t.replace(anchor,addition+anchor)
anchor='        gx[ex]=(np.diff(bed.astype(float),axis=1)+.5*(differences[0,:,:-1]+differences[1,:,1:]))[ex]'
addition='''        if refresh_mutable_source_gradients:
            # ALL terrain families require 6-12 varied fine GIS/scientific-image
            # sources before/after shaping. Restore the qualified source signal
            # on mutable edges, not a second copy atop already fitted terrain.
            # The held cores and actual authored controls remain fixed values.
            ex|=domain[:,:-1]&domain[:,1:]&(free[:,:-1]|free[:,1:])
            ey|=domain[:-1]&domain[1:]&(free[:-1]|free[1:])
'''
assert t.count(anchor)==1;t=t.replace(anchor,addition+anchor)
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(s),funcs(t);assert all(b[k]==v for k,v in a.items() if k!='prepare_distinct_earth_target_neighbourhoods')
(p/'l3_plains_stage_v79.py').write_text(t,encoding='utf-8',newline='\n')
print('F79: opt-in source-gradient refresh; inherited other functions unchanged')
