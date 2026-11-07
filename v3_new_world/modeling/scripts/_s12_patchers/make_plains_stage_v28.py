"""Opt-in residual-balanced penalty for the existing constrained source fit.
REUSE CHECK: v27 uses v24's same matrix/factor; the coupled actual-source
fixture stalled at rho=1. Boyd et al. section 3.4.1 supplies dual-rescaled
residual balancing. Preserve default equations, tolerances and physical inputs.
"""
from pathlib import Path
import hashlib,ast
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v27.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='d2544e8b5eac9eecdce483dd53adea0610b622aef0de5954b33c48f6de81dceb'
body=raw.decode()
replacements={
 "constraint_linear_solver='cg'):":"constraint_linear_solver='cg', constraint_adaptive_penalty=False):",
 'maxiter,constraint_linear_solver)':'maxiter,constraint_linear_solver,constraint_adaptive_penalty)',
 "inner_limit, linear_solver='cg'):":"inner_limit, linear_solver='cg', adaptive_penalty=False):",
 "    rho=1.;system=(matrix+rho*(C.T@C)).tocsr();pre=diags(1./system.diagonal());v=np.maximum(lower,cd);dual=np.zeros(k)":
 "    gram=(C.T@C);rho=1.;system=(matrix+rho*gram).tocsr();pre=diags(1./system.diagonal());v=np.maximum(lower,cd);dual=np.zeros(k)\n    if not isinstance(adaptive_penalty,bool):raise ValueError('Adaptive penalty must be boolean')\n    penalty_history=[]",
 '        if primal<=tol and dual_error<=tol:break':'''        if primal<=tol and dual_error<=tol:break
        # Boyd et al. (2011), 3.4.1: retain y=rho*u while changing rho.
        # The finite adaptation prefix leaves a fixed-rho convergence tail.
        if adaptive_penalty and iteration%50==0 and iteration<=outer_limit//2:
            rn=float(np.linalg.norm(cd-v));sn=float(np.linalg.norm(rho*(C.T@(v-old))))
            new_rho=rho*2 if rn>10*sn else rho/2 if sn>10*rn else rho
            if new_rho!=rho:
                prior=rho;dual*=rho/new_rho;rho=new_rho
                # Dispose of the previous large factor BEFORE allocating its replacement.
                factor=None;system=(matrix+rho*gram).tocsr();pre=diags(1./system.diagonal())
                started=time.perf_counter()
                if linear_solver=='factorized':factor=splu(system.tocsc(),permc_spec='MMD_AT_PLUS_A')
                penalty_history.append(dict(iteration=iteration,previous_rho=prior,rho=rho,
                                            primal_l2=rn,dual_l2=sn,refactor_seconds=time.perf_counter()-started))''',
 '    return d,report':'''    if adaptive_penalty:
        report['adaptive_penalty']='Boyd 3.4.1; mu=10, tau=2, cadence=50, finite first-half prefix'
        report['penalty_history']=penalty_history
    return d,report'''
}
for old,new in replacements.items():
 assert body.count(old)==1,(old,body.count(old));body=body.replace(old,new)
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k not in ('join_earth_gradients','_downhill_gradient_fit'))
data=('# REUSE CHECK v28: optional numerical penalty balancing; see patcher and derivation.\n'+body).encode()
p=here/'l3_plains_stage_v28.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
