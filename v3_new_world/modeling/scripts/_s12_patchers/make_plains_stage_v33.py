"""Exact constraint generation inside the existing Clarabel backend.
REUSE CHECK: v32 free Laplacian and complete C/lower matrix, pinned Clarabel,
independent full KKT and actual-height checks. No new optimizer or terrain law.
Subset optimum + full feasibility implies full optimum; omitted multipliers
are zero. Add ALL newly violated inequalities monotonically, never drop one.
"""
from pathlib import Path
import hashlib,ast
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v32.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='4768f5a3c0eee207b672afd7f4a60d12ef541a4d6457f76638d6f1900afe9255'
body=raw.decode()
changes={
 "constraint_solver_time_limit_s=120.):":"constraint_solver_time_limit_s=120., constraint_generation=False, constraint_observer=None):",
 'constraint_quadratic_solver,constraint_solver_time_limit_s)':'constraint_quadratic_solver,constraint_solver_time_limit_s,constraint_generation,constraint_observer)',
 "quadratic_solver='admm', solver_time_limit_s=120.):":"quadratic_solver='admm', solver_time_limit_s=120., generation=False, observer=None):"}
for old,new in changes.items():assert body.count(old)==1;body=body.replace(old,new)
start=body.index('        # C*d >= lower is exactly -C*d + s = -lower, s >= 0.')
end=body.index('        slack=C@d-lower;violation=',start)
body=body[:start]+'''        if not isinstance(generation,bool) or (observer is not None and not callable(observer)):
            raise ValueError('Invalid constraint generation/observer')
        selected=np.ones(k,bool) if not generation else C@initial<lower-tol
        started=time.perf_counter();history=[];round_index=0
        if not selected.any():
            # Unconstrained optimum already satisfies EVERY original inequality.
            if float(np.max(abs(matrix@initial-rhs)))>tol:raise ValueError('Inactive optimum stationarity failed')
            return initial,dict(status='DOWNHILL_CONSTRAINTS_INACTIVE_EXACT',iterations=0,edges=len(e))
        while True:
            remaining=solver_time_limit_s-(time.perf_counter()-started)
            if remaining<=0:raise ValueError('Constraint-generation total time limit')
            settings.time_limit=float(remaining);round_index+=1
            if observer:observer(dict(phase='constructing',round=round_index,active_edges=int(selected.sum()),all_edges=k,elapsed_seconds=time.perf_counter()-started))
            # C*d >= lower is exactly -C*d + s = -lower, s >= 0.
            qp=clarabel.DefaultSolver(triu(matrix,format='csc'),-rhs,(-C[selected]).tocsc(),-lower[selected],
                                      [clarabel.NonnegativeConeT(int(selected.sum()))],settings)
            if observer:observer(dict(phase='solving',round=round_index,elapsed_seconds=time.perf_counter()-started))
            solution=qp.solve()
            d=np.asarray(solution.x,dtype=float);part=np.asarray(solution.z,dtype=float)
            info=dict(round=round_index,active_edges=int(selected.sum()),status=str(solution.status),
                iterations=int(solution.iterations),solve_seconds=float(solution.solve_time),
                primal_residual=float(solution.r_prim),dual_residual=float(solution.r_dual))
            if observer:observer(dict(phase='returned',info=info,correction=d,multipliers=part))
            if solution.status!=clarabel.SolverStatus.Solved:
                raise ValueError('Clarabel did not return full accuracy: '+str(info))
            if d.shape!=rhs.shape or part.shape!=(int(selected.sum()),) or not np.isfinite(d).all() or not np.isfinite(part).all():
                raise ValueError('Nonfinite/malformed Clarabel result')
            multiplier=np.zeros(k);multiplier[selected]=part
            violation_mask=C@d<lower-tol;new=violation_mask&~selected
            info['new_violations']=int(new.sum());history.append(info)
            if not new.any():break
            if not generation:raise ValueError('Full constraint solve leaves violations')
            selected|=new
            # Keep one native factor alive at a time. Iterates are delivered to
            # the optional observer before release, including failed solutions.
            del qp,solution
        if observer:observer(dict(phase='full_check',rounds=history))
'''+body[end:]
mark="        binary=Path(clarabel.__file__).with_name('clarabel.pyd')"
body=body.replace(mark,mark+"\n        extras=dict(constraint_generation=True,constraint_rounds=history,total_backend_seconds=time.perf_counter()-started) if generation else {}")
mark="            limitation='Numerical fit only; actual saved drainage and reference fidelity remain independent gates.')"
assert body.count(mark)==1;body=body.replace(mark,"            limitation='Numerical fit only; actual saved drainage and reference fidelity remain independent gates.',**extras)")
old={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
new={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(new[k]==v for k,v in old.items() if k not in ('join_earth_gradients','_downhill_gradient_fit'))
data=('# REUSE CHECK v33: exact monotonically generated constraints within existing QP; see patcher.\n'+body).encode();p=here/'l3_plains_stage_v33.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
