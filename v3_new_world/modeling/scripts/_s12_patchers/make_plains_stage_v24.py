"""Reuse one factorization in Stage F's constrained gradient solve.
REUSE CHECK: v23 solves an unchanged SPD system 530 times using 328,953 CG
iterations on the retained source fixture. Repair that same numerical line;
no new landscape method or dependency. Default CG behavior remains exact.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v23.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='0c60c6fdd6475f0ea409af3dc81b68fb30aa9fe343c85f5013f204951584e673'
body=raw.decode('utf-8')
replacements={
 'constraint_tol_m=1e-7, constraint_maxiter=2000):':"constraint_tol_m=1e-7, constraint_maxiter=2000, constraint_linear_solver='cg'):",
 'drainage_edges,minimum_drop_m,drainage_witness_m,constraint_tol_m,constraint_maxiter,maxiter)':
 'drainage_edges,minimum_drop_m,drainage_witness_m,constraint_tol_m,constraint_maxiter,maxiter,constraint_linear_solver)',
 'edges, drops, witness, tol, outer_limit, inner_limit):':"edges, drops, witness, tol, outer_limit, inner_limit, linear_solver='cg'):",
 '    primal=float(\'inf\');dual_error=float(\'inf\');cg_total=0':'''    if linear_solver not in ('cg','factorized'):raise ValueError('Unknown constrained linear solver')
    factor=None
    if linear_solver=='factorized':
        from scipy.sparse.linalg import splu
        factor=splu(system.tocsc(),permc_spec='MMD_AT_PLUS_A')
    primal=float('inf');dual_error=float('inf');cg_total=0''',
 '        d,info=cg(system,target,x0=d,M=pre,rtol=1e-12,atol=tol*.01,maxiter=inner_limit,callback=tick)':'''        if factor is None:
            d,info=cg(system,target,x0=d,M=pre,rtol=1e-12,atol=tol*.01,maxiter=inner_limit,callback=tick)
        else:
            d=factor.solve(target);info=0
            residual=system@d-target
            if np.linalg.norm(residual)>max(tol*.01,1e-12*np.linalg.norm(target)):
                raise ValueError('Factorized downhill solve residual failed')''',
 "    return d,dict(status='DOWNHILL_CONSTRAINTS_NUMERICALLY_SATISFIED'":"    report=dict(status='DOWNHILL_CONSTRAINTS_NUMERICALLY_SATISFIED'",
 "        limitation='Not actual steepest-flow destination, hydrology or morphology acceptance.')":'''        limitation='Not actual steepest-flow destination, hydrology or morphology acceptance.')
    if factor is not None:
        report['linear_solver']='single_reused_SuperLU_factorization'
        report['factor_nonzeros']=int(factor.L.nnz+factor.U.nnz)
        report['factor_array_bytes']=int(sum(a.nbytes for matrix in (factor.L,factor.U) for a in (matrix.data,matrix.indices,matrix.indptr)))
    return d,report'''
}
for old,new in replacements.items():
 assert body.count(old)==1,(old,body.count(old));body=body.replace(old,new)
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k not in ('join_earth_gradients','_downhill_gradient_fit'))
body='# REUSE CHECK v24: reuse the unchanged constrained linear system factor; see patcher.\n'+body
p=here/'l3_plains_stage_v24.py';data=body.encode('utf-8')
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
