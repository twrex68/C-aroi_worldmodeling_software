"""Match the inherited float64 base arithmetic for float32 saved inputs.
F99's bounded path was qualified on float64 analytic fixtures. Explicitly
promote once, as F96 does, before compiled arithmetic and state binding.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];new=(p/'l3_plains_stage_v99.py').read_text(encoding='utf-8')
start=new.index('def _bounded_constrained_gradient_join(')
needle='    h,w=base.shape;n=base.size\n';position=new.index(needle,start)
new=new[:position]+'''    # ALL terrain families retain their fine GIS/reference fidelity gates.
    # Match legacy arithmetic; saved float32 elevations are promoted, not
    # requantized or modified. This is not a terrain-resolution change.
    base=np.asarray(base,dtype=np.float64)
'''+new[position:]
a="all_rows=False, fixed_bank_guards=False, direct_solver='qdldl'):";assert new.count(a)==1
new=new.replace(a,"all_rows=False, fixed_bank_guards=False, direct_solver='qdldl', bounded_workspace=False):")
a='        time_limit,True,observer,seed,resume,checkpoint,all_rows,guards,backend)';assert new.count(a)==1
new=new.replace(a,'        time_limit,True,observer,seed,resume,checkpoint,all_rows,guards,backend,True)')
a="    if direct_solver not in ('qdldl','faer')";assert new.count(a)==1
new=new.replace(a,'''    if type(bounded_workspace) is not bool:raise ValueError('Bounded workspace must be boolean')
    if bounded_workspace:
        # Constraint matrix and lower bounds now own all required information;
        # endpoint validation/assembly temporaries need not survive the factor.
        del y,x,nodes,counts,active_edges,pi,qi,row,fp,fq,active
'''+a)
ast.parse(new);target=p/'l3_plains_stage_v100.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
