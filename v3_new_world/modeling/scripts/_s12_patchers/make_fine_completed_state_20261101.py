"""Extend F56 recovery to the checkpoint immediately before output publication.
Reuse F56's full state validation/certificate and existing return contract;
avoid re-solving an already fully certified final numerical state.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v56.py').read_text(encoding='utf-8')
needle="                raise ValueError('Saved state history/time malformed')\n        started=time.perf_counter()"
assert s.count(needle)==1
s=s.replace(needle,"""                raise ValueError('Saved state history/time malformed')
            if not np.any(slack<-tol):
                # A crash between the final certificate and output publication
                # needs readback, not another numerical solve. Owner time still
                # counts all validation and prior failed attempts externally.
                objective=float(.5*np.dot(d,matrix@d)-np.dot(rhs,d))
                binary=Path(clarabel.__file__).with_name('clarabel.pyd')
                return d,dict(status='DOWNHILL_CONSTRAINTS_NUMERICALLY_SATISFIED',edges=len(e),
                    quadratic_solver='clarabel_0.11.1_qdldl',iterations=int(history[-1]['iterations']),
                    max_violation_m=float(np.max(np.maximum(-slack,0.))),
                    stationarity_max=float(np.max(abs(matrix@d-rhs-C.T@mult))),
                    negative_multiplier_max=float(np.max(np.maximum(-mult,0.))),
                    complementarity_gap=float(abs(np.dot(mult,slack))),complementarity_limit=tol*(1.+abs(objective)),
                    objective=objective,tolerance_m=tol,internal_scaled_tolerance=numeric_tol,
                    solve_seconds=float(history[-1]['solve_seconds']),
                    solver_binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                    limitation='Numerical fit only; actual saved drainage and reference fidelity remain independent gates.',
                    constraint_generation=True,constraint_rounds=history,total_backend_seconds=spent,
                    resumed_completed_certificate=True)
        started=time.perf_counter()""")
for name,code in [('l3_plains_stage_v57.py',s),('c1_s12_medium_chain_v52.py',(p/'c1_s12_medium_chain_v51.py').read_text(encoding='utf-8').replace("command=['l3_plains_stage_v56.py'","command=['l3_plains_stage_v57.py'"))]:
 ast.parse(code);dest=p/name
 if dest.exists():assert dest.read_text(encoding='utf-8')==code
 else:dest.write_text(code,encoding='utf-8')
 print(name,flush=True)
