"""Open diagnosed numerical receiving support within the existing frame.
REUSE CHECK: F90/F89 guarded local fit identifies the exact limiting held
receiver. Extend the same measured bank-support neighborhood around that
receiver before solving; no arbitrary radius sweep, feature edit or new frame.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v90.py').read_text(encoding='utf-8')
old='checkpoint=None, observer=None):';new='checkpoint=None, observer=None, support_closure_steps=0, support_seed=None):'
assert s.count(old)==1;s=s.replace(old,new)
old="    free=ndimage.distance_transform_edt(~bad,sampling=(step_y,step_x))<=bank_support_m"
new="""    if type(support_closure_steps) is not int or support_closure_steps<0:raise ValueError('Finite support closure budget required')
    seeds=bad.copy() if support_seed is None else np.asarray(support_seed).copy()
    if seeds.shape!=b.shape or seeds.dtype.kind!='b':raise ValueError('Support seed registration')
    seeds|=bad
    free=ndimage.distance_transform_edt(~seeds,sampling=(step_y,step_x))<=bank_support_m"""
assert s.count(old)==1;s=s.replace(old,new)
old="""    if witness is None:
        if checkpoint:checkpoint({},report)
        raise ValueError('Local capture requires further receiving support: '+str(proof))"""
new="""    if witness is None:
        if checkpoint:checkpoint({},report)
        if support_closure_steps:
            node=int(proof['worst_fixed_node'])
            if not 0<=node<bh*bw:raise ValueError('Limiting receiver outside physical crop')
            py,px=divmod(node,bw);py+=y0;px+=x0
            if free[py,px]:raise ValueError('Closure did not identify held receiving terrain')
            seeds[py,px]=True
            result,final=fit_local_earth_receiving(b,d,a,v,metric,anchor_yx,reference_ids,bank_support_m,
                seconds_limit=seconds_limit,checkpoint=checkpoint,observer=observer,
                support_closure_steps=support_closure_steps-1,support_seed=seeds)
            final.setdefault('support_closure',[]).insert(0,dict(released_receiver_yx=[py,px],fixed_headroom_m=proof['fixed_headroom_m'],previous_free_cells=int(free.sum())))
            return result,final
        raise ValueError('Local capture requires further receiving support: '+str(proof))"""
assert s.count(old)==1;s=s.replace(old,new)
target=p/'l3_plains_stage_v91.py';assert not target.exists();target.write_text(s,encoding='utf-8')
a={n.name:ast.dump(n) for n in ast.parse((p/'l3_plains_stage_v90.py').read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
assert all(b[k]==v for k,v in a.items() if k!='fit_local_earth_receiving');print(target)
