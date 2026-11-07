"""Prepare an optional standard sparse QP backend; package approval pending.
REUSE CHECK: extend v28's EXACT free Laplacian, RHS and C/lower constraints.
No new terrain model or runner. Clarabel is a proposed numerical dependency,
not installed by this patcher; default ADMM remains unchanged and import-free.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v28.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='bc5eae0c4f898dbcfbb42c575bbffdb201999d3f2c210f0f2634c893a5710d65'
body=raw.decode()
replacements={
 'constraint_adaptive_penalty=False):':"constraint_adaptive_penalty=False, constraint_quadratic_solver='admm', constraint_solver_time_limit_s=120.):",
 'constraint_linear_solver,constraint_adaptive_penalty)':'constraint_linear_solver,constraint_adaptive_penalty,constraint_quadratic_solver,constraint_solver_time_limit_s)',
 "linear_solver='cg', adaptive_penalty=False):":"linear_solver='cg', adaptive_penalty=False, quadratic_solver='admm', solver_time_limit_s=120.):",
 '    d=initial.copy();cd=C@d':'''    if quadratic_solver not in ('admm','clarabel'):raise ValueError('Unknown quadratic solver')
    if quadratic_solver=='clarabel':
        if adaptive_penalty or linear_solver!='cg':raise ValueError('ADMM-only options supplied to Clarabel')
        if not np.isfinite(solver_time_limit_s) or solver_time_limit_s<=0:raise ValueError('Explicit finite solver deadline required')
        # Optional dependency: never imported on the historical/default path.
        import clarabel
        import importlib.metadata,hashlib
        from scipy.sparse import triu
        if importlib.metadata.version('clarabel')!='0.11.1':raise ValueError('Unqualified Clarabel version')
        settings=clarabel.DefaultSettings();settings.verbose=False
        settings.max_threads=4;settings.direct_solve_method='qdldl'
        settings.max_iter=outer_limit;settings.time_limit=float(solver_time_limit_s)
        scale=1.+max(float(np.max(abs(rhs))),float(np.max(abs(lower))))
        numeric_tol=min(1e-8,tol/(10*scale))
        settings.tol_feas=numeric_tol;settings.tol_gap_abs=numeric_tol;settings.tol_gap_rel=numeric_tol
        # C*d >= lower is exactly -C*d + s = -lower, s >= 0.
        qp=clarabel.DefaultSolver(triu(matrix,format='csc'),-rhs,(-C).tocsc(),-lower,
                                  [clarabel.NonnegativeConeT(k)],settings)
        solution=qp.solve()
        if solution.status!=clarabel.SolverStatus.Solved:
            raise ValueError('Clarabel did not return full accuracy: '+str(solution.status))
        d=np.asarray(solution.x,dtype=float);multiplier=np.asarray(solution.z,dtype=float)
        if d.shape!=rhs.shape or multiplier.shape!=(k,) or not np.isfinite(d).all() or not np.isfinite(multiplier).all():
            raise ValueError('Nonfinite/malformed Clarabel result')
        slack=C@d-lower;violation=float(np.max(np.maximum(-slack,0.)))
        stationarity=float(np.max(abs(matrix@d-rhs-C.T@multiplier)))
        dual_negative=float(np.max(np.maximum(-multiplier,0.)))
        objective=float(.5*np.dot(d,matrix@d)-np.dot(rhs,d))
        complementarity=float(abs(np.dot(multiplier,slack)));gap_limit=tol*(1.+abs(objective))
        if violation>tol or stationarity>tol or dual_negative>tol or complementarity>gap_limit:
            raise ValueError('Independent Clarabel KKT check failed: '+str((violation,stationarity,dual_negative,complementarity,gap_limit)))
        binary=Path(clarabel.__file__).with_name('clarabel.pyd')
        return d,dict(status='DOWNHILL_CONSTRAINTS_NUMERICALLY_SATISFIED',edges=len(e),
            quadratic_solver='clarabel_0.11.1_qdldl',iterations=int(solution.iterations),
            max_violation_m=violation,stationarity_max=stationarity,negative_multiplier_max=dual_negative,
            complementarity_gap= complementarity,complementarity_limit=gap_limit,objective=objective,
            tolerance_m=tol,internal_scaled_tolerance=numeric_tol,solve_seconds=float(solution.solve_time),
            solver_binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
            limitation='Numerical fit only; actual saved drainage and reference fidelity remain independent gates.')
    d=initial.copy();cd=C@d'''
}
for old,new in replacements.items():
 assert body.count(old)==1,(old,body.count(old));body=body.replace(old,new)
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k not in ('join_earth_gradients','_downhill_gradient_fit'))
data=('# REUSE CHECK v29: optional Clarabel adapter PREPARED, dependency not yet authorized; see patcher.\n'+body).encode()
p=here/'l3_plains_stage_v29.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
