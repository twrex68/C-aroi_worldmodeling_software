"""Repair F82 receiving-placement order; expose pre-solve qualification.
REUSE CHECK: F82 durable profile/gradient solve, F81 derived affine alignment.
The saved near-receiver profile constraint amplified a small height deficit;
qualify receiving-compatible source roots before choosing a connection tree.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'l3_plains_stage_v82.py').read_text(encoding='utf-8');t=s
old='reference_ids,*,checkpoint=None,maxiter=4000):'
new='reference_ids,*,checkpoint=None,maxiter=4000,receiving_first=False,profile_only=False):'
assert t.count(old)==1;t=t.replace(old,new)
old="    roots=np.unique(raw['terminals'][a]);minimum=min(float(z.ravel()[roots].min()),height)"
new=old+'''
    initial_alignment=None
    if receiving_first:
        # All terrain subclasses still require the six-to-twelve real GIS and
        # image comparisons. This numerical repair cannot clear those gates.
        support_mask=a.copy();support_mask.ravel()[roots]=True;support_mask.ravel()[anchor]=False
        z,initial_alignment=prepare_earth_receiving_alignment(z,support_mask,fixed,anchor_yx,height,
            abs(float(np.mean(metric['gxx'])))*1000,abs(float(np.mean(metric['gyy'])))*1000,
            reference_ids,clearance_m=float(np.spacing(height))*16)
        minimum=height
'''
assert t.count(old)==1;t=t.replace(old,new)
old="    if checkpoint is not None:checkpoint(dict(base_m=base,desired_m=placed,held=held,parent=parent.astype(np.int32)),report)"
new="""    if receiving_first:report['initial_receiving_alignment']=initial_alignment
    if checkpoint is not None:checkpoint(dict(base_m=base,desired_m=placed,held=held,parent=parent.astype(np.int32)),report)
    if profile_only:
        report['status']='NUMERICAL_PROFILE_QUALIFICATION_ONLY_NO_TERRAIN'
        return None,report"""
assert t.count(old)==1;t=t.replace(old,new)
funcs=lambda code:{n.name:ast.dump(n) for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t)
assert all(after[k]==v for k,v in before.items() if k!='prepare_earth_connected_bed')
(p/'l3_plains_stage_v83.py').write_text(t,encoding='utf-8',newline='\n')
print('F83 installed: opt-in receiving-first order and numerical profile-only check')
