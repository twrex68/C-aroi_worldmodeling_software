"""Optional prior-project AMG acceleration for the unchanged gradient energy.
REUSE CHECK: F86 join_earth_gradients and modeling/scripts/05_l4_stommel_v12_amg.py
use SciPy iterative solves; the latter already uses PyAMG SA/V preconditioning.
Current Python lacks PyAMG: this adapter NEVER installs it. Explicit package
approval and numerical/performance qualification precede the optional branch.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v86.py').read_text(encoding='utf-8')
old='constraint_all_rows=False, rectangular_direct=False):'
new="constraint_all_rows=False, rectangular_direct=False, gradient_preconditioner='jacobi', gradient_observer=None):"
assert s.count(old)==1;t=s.replace(old,new)
old='    iteration=[0]\n    def tick(x):iteration[0]+=1'
new='''    if gradient_preconditioner not in ('jacobi','pyamg_5_3_0') or (gradient_observer is not None and not callable(gradient_observer)):
        raise ValueError('Invalid gradient preconditioner/observer')
    if gradient_preconditioner!='jacobi' and (rectangular_direct or skip_screen):
        raise ValueError('AMG is an unconstrained iterative-gradient option only')
    iteration=[0];linear_started=time.perf_counter();preconditioner_report=None
    def tick(x):
        iteration[0]+=1
        if gradient_observer is not None and iteration[0]%50==0:
            gradient_observer(dict(phase='iteration',iteration=iteration[0],elapsed_seconds=time.perf_counter()-linear_started,
                residual_l2=float(np.linalg.norm(matrix@x-rhs))))'''
assert t.count(old)==1;t=t.replace(old,new)
old='''        correction,info=cg(matrix,rhs,x0=np.zeros(m),rtol=rtol,atol=atol,maxiter=maxiter,
                           M=diags(1./diagonal),callback=tick)'''
new='''        preconditioner=diags(1./diagonal)
        if gradient_preconditioner=='pyamg_5_3_0':
            # Prior-project method, no new terrain model. All terrain classes
            # still require 6-12 GIS/image comparisons and actual fidelity.
            import pyamg
            import importlib.metadata
            if importlib.metadata.version('pyamg')!='5.3.0':raise ValueError('Unqualified PyAMG version')
            if gradient_observer:gradient_observer(dict(phase='amg_setup',free_cells=m,nonzeros=matrix.nnz))
            setup=time.perf_counter()
            hierarchy=pyamg.smoothed_aggregation_solver(matrix,symmetry='symmetric',max_coarse=200,
                strength=('symmetric',{'theta':0.05}),coarse_solver='pinv',
                presmoother=('block_gauss_seidel',{'sweep':'symmetric'}),
                postsmoother=('block_gauss_seidel',{'sweep':'symmetric'}))
            preconditioner=hierarchy.aspreconditioner(cycle='V')
            preconditioner_report=dict(method='pyamg_5_3_0_smoothed_aggregation_V',setup_seconds=time.perf_counter()-setup,
                level_cells=[int(level.A.shape[0]) for level in hierarchy.levels],
                operator_complexity=float(hierarchy.operator_complexity()),grid_complexity=float(hierarchy.grid_complexity()))
            if gradient_observer:gradient_observer(dict(phase='amg_ready',**preconditioner_report))
        correction,info=cg(matrix,rhs,x0=np.zeros(m),rtol=rtol,atol=atol,maxiter=maxiter,
                           M=preconditioner,callback=tick)
        if gradient_observer:
            # Retain the returned iterate even on nonconvergence; the caller
            # binds it to exact inputs. This does not certify it as terrain.
            gradient_observer(dict(phase='returned',iterations=iteration[0],info=int(info),correction=correction,
                free_indices=np.flatnonzero(free),elapsed_seconds=time.perf_counter()-linear_started))'''
assert t.count(old)==1;t=t.replace(old,new)
old='    if drainage_report is not None:\n        report[\'downhill_constraints\']=drainage_report'
new="    if preconditioner_report is not None:report['gradient_preconditioner']=preconditioner_report\n"+old
assert t.count(old)==1;t=t.replace(old,new)
funcs=lambda code:{n.name:ast.dump(n) for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t);assert all(after[k]==v for k,v in before.items() if k!='join_earth_gradients')
(p/'l3_plains_stage_v87.py').write_text(t,encoding='utf-8',newline='\n')
print('F87 optional AMG adapter prepared; install/actual backend qualification still gated')
