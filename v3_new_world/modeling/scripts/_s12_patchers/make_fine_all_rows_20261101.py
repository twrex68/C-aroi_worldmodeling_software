"""Use the existing full QP without discovery-only screening work.
REUSE CHECK: F57 exact full constraint backend/state validation, chain52,
full_quadratic_resource_check_v2. Same equations, optional initial-set choice.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v57.py').read_text(encoding='utf-8')
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
replace('constraint_checkpoint=None):','constraint_checkpoint=None, constraint_all_rows=False):')
replace('constraint_generation_seed,constraint_resume,constraint_checkpoint)','constraint_generation_seed,constraint_resume,constraint_checkpoint,constraint_all_rows)')
replace('resume=None, checkpoint=None):','resume=None, checkpoint=None, all_rows=False):')
replace("    h,w=base.shape;n=base.size;free=v&~fixed", """    if type(constraint_all_rows) is not bool:raise ValueError('All-rows mode must be boolean')
    skip_screen=constraint_all_rows or constraint_resume is not None
    if skip_screen and (drainage_edges is None or constraint_quadratic_solver!='clarabel' or not constraint_generation):
        raise ValueError('Screen-free initialization requires exact generated Clarabel constraints')
    h,w=base.shape;n=base.size;free=v&~fixed""")
replace('''    correction,info=cg(matrix,rhs,x0=np.zeros(m),rtol=rtol,atol=atol,maxiter=maxiter,
                       M=diags(1./diagonal),callback=tick)''','''    if skip_screen:
        # The unconstrained optimum selects omitted rows only. When every row
        # is present, or exact saved rows are restored, it supplies no QP input.
        correction=np.zeros(m);info=0
    else:
        correction,info=cg(matrix,rhs,x0=np.zeros(m),rtol=rtol,atol=atol,maxiter=maxiter,
                           M=diags(1./diagonal),callback=tick)''')
replace('if info!=0 or not np.isfinite(correction).all() or float(np.linalg.norm(error))>threshold:', 'if not skip_screen and (info!=0 or not np.isfinite(correction).all() or float(np.linalg.norm(error))>threshold):')
replace('selected=np.ones(k,bool) if not generation else C@initial<lower-tol','selected=np.ones(k,bool) if (not generation or all_rows) else C@initial<lower-tol')
replace("        report['unconstrained_normal_residual_l2']=report.pop('residual_l2')\n        report['unconstrained_normal_residual_limit']=report.pop('residual_limit')", """        if skip_screen:
            report['unconstrained_screen_skipped']=True
            report['initial_normal_residual_l2']=report.pop('residual_l2')
            report.pop('residual_limit')
        else:
            report['unconstrained_normal_residual_l2']=report.pop('residual_l2')
            report['unconstrained_normal_residual_limit']=report.pop('residual_limit')""")
replace('constraint_resume=exact_state,constraint_checkpoint=checkpoint)',"constraint_resume=exact_state,constraint_checkpoint=checkpoint,constraint_all_rows=cfg.get('all_constraints_initially',False))")
for name,code in [('l3_plains_stage_v58.py',s),('c1_s12_medium_chain_v53.py',(p/'c1_s12_medium_chain_v52.py').read_text(encoding='utf-8').replace("command=['l3_plains_stage_v57.py'","command=['l3_plains_stage_v58.py'"))]:
 ast.parse(code);dest=p/name
 if dest.exists():assert dest.read_text(encoding='utf-8')==code
 else:dest.write_text(code,encoding='utf-8')
 print(name,flush=True)
