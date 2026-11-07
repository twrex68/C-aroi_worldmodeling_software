"""Repair F55 working-set recovery in its existing producer/chain line.
REUSE CHECK: installed plains producers, code inventory checkpoint entries,
F55 retry patcher and accepted-fixture qualification. Erosion checkpoints do
not encode this QP. Extend F55; retain default equations and all final gates.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'l3_plains_stage_v55.py').read_text(encoding='utf-8')
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
replace('constraint_generation_seed=None):','constraint_generation_seed=None, constraint_resume=None, constraint_checkpoint=None):')
replace('constraint_generation,constraint_observer,constraint_generation_seed)','constraint_generation,constraint_observer,constraint_generation_seed,constraint_resume,constraint_checkpoint)')
replace('generation_seed=None):','generation_seed=None, resume=None, checkpoint=None):')
replace("    if quadratic_solver=='clarabel':", "    if (resume is not None or checkpoint is not None) and quadratic_solver!='clarabel':raise ValueError('Exact state requires Clarabel')\n    if quadratic_solver=='clarabel':")
replace('        started=time.perf_counter();history=[];round_index=0', '''        state_enabled=resume is not None or checkpoint is not None
        if state_enabled and (not generation or generation_seed is not None or (checkpoint is not None and not callable(checkpoint))):
            raise ValueError('Exact state requires constraint generation without guessed iterate seed')
        problem_hash=None;spent=0.;history=[];round_index=0
        if state_enabled:
            digest=hashlib.sha256()
            for item in (matrix.indptr,matrix.indices,matrix.data,rhs,C.indptr,C.indices,C.data,lower,base,valid,held,e,drop,proof,np.array([tol,numeric_tol])):
                arr=np.ascontiguousarray(item);digest.update(str((arr.shape,arr.dtype.str)).encode());digest.update(arr.view(np.uint8))
            problem_hash=digest.hexdigest()
        def certify_subset(d,mult,rows):
            slack=C@d-lower;objective=float(.5*np.dot(d,matrix@d)-np.dot(rhs,d))
            if (np.max(np.maximum(-slack[rows],0.))>tol or np.max(abs(matrix@d-rhs-C.T@mult))>tol
                or np.max(np.maximum(-mult,0.))>tol or abs(np.dot(mult,slack))>tol*(1.+abs(objective))):
                raise ValueError('Saved subproblem certificate failed')
            return slack
        if resume is not None:
            if not isinstance(resume,dict) or resume.get('schema')!='earth-qp-working-state-v1' or resume.get('problem_sha256')!=problem_hash:
                raise ValueError('Saved state problem identity mismatch')
            rows=np.asarray(resume['solved_rows']);next_rows=np.asarray(resume['selected_rows'])
            for arr in (rows,next_rows):
                if arr.ndim!=1 or arr.dtype.kind not in 'iu' or not len(arr) or np.any(arr<0) or np.any(arr>=k) or np.any(np.diff(arr)<=0):
                    raise ValueError('Saved state row identity malformed')
            d=np.asarray(resume['correction']);mult=np.asarray(resume['multipliers'])
            if d.shape!=rhs.shape or mult.shape!=(k,) or not np.isfinite(d).all() or not np.isfinite(mult).all():
                raise ValueError('Saved state vector malformed')
            solved_mask=np.zeros(k,bool);solved_mask[rows]=True
            if np.any(mult[~solved_mask]!=0):raise ValueError('Saved multiplier outside solved rows')
            slack=certify_subset(d,mult,rows);expected=solved_mask|(slack<-tol)
            selected=np.zeros(k,bool);selected[next_rows]=True
            if not np.array_equal(selected,expected):raise ValueError('Saved state lost or invented working rows')
            history=[dict(row) for row in resume['history']];round_index=int(resume['round'])
            spent=float(resume['elapsed_backend_seconds'])
            if (len(history)!=round_index or round_index<1 or not np.isfinite(spent) or spent<0
                or [row['round'] for row in history]!=list(range(1,round_index+1))
                or any(row['status']!='Solved' for row in history)
                or spent+1e-6<sum(row['solve_seconds'] for row in history)):
                raise ValueError('Saved state history/time malformed')
        started=time.perf_counter()''')
replace('remaining=solver_time_limit_s-(time.perf_counter()-started)','remaining=solver_time_limit_s-spent-(time.perf_counter()-started)')
replace("            info['new_violations']=int(new.sum());history.append(info)",'''            info['new_violations']=int(new.sum());history.append(info)
            if checkpoint is not None:
                certify_subset(d,multiplier,np.flatnonzero(selected))
                checkpoint(dict(schema='earth-qp-working-state-v1',problem_sha256=problem_hash,
                    solved_rows=np.flatnonzero(selected),selected_rows=np.flatnonzero(selected|new),
                    correction=d.copy(),multipliers=multiplier.copy(),round=round_index,
                    history=[dict(row) for row in history],elapsed_backend_seconds=spent+time.perf_counter()-started))''')
replace('total_backend_seconds=time.perf_counter()-started','total_backend_seconds=spent+time.perf_counter()-started')
replace('    retained_seed=None\n', '''    if cfg.get('retained_solver_seed'):raise ValueError('Unfinished iterate is not an exact working-set checkpoint')
    exact_state=None
    if cfg.get('solver_state'):
        if cfg['solver_state'] not in cfg['inputs']:raise ValueError('Resume state must have frozen input hash')
        exact_state=read_earth_solver_state(cfg['solver_state'])
    def checkpoint(state):
        write_earth_solver_state(out/('solver_state_%04d.npz'%state['round']),state)
    retained_seed=None
''')
replace("constraint_observer=observe,constraint_generation_seed=retained_seed)","constraint_observer=observe,constraint_resume=exact_state,constraint_checkpoint=checkpoint)")
helpers='''
def write_earth_solver_state(path,state):
    """Immutable fsynced checkpoint; partial ZIPs are refused on read.

    This records a certified subproblem, never accepted terrain. Every terrain
    family still requires 6-12 qualified GIS/imagery references and final fidelity.
    """
    import os
    names=('solved_rows','selected_rows','correction','multipliers')
    metadata={k:v for k,v in state.items() if k not in names}
    with Path(path).open('xb') as stream:
        np.savez_compressed(stream,metadata=np.array(json.dumps(metadata)),**{k:state[k] for k in names})
        stream.flush();os.fsync(stream.fileno())

def read_earth_solver_state(path):
    with np.load(path,allow_pickle=False) as saved:
        result=json.loads(str(saved['metadata']))
        for key in ('solved_rows','selected_rows','correction','multipliers'):result[key]=saved[key]
    return result

'''
replace('def fine_review_main():',helpers+'def fine_review_main():')
for name,code in [('l3_plains_stage_v56.py',s),('c1_s12_medium_chain_v51.py',(p/'c1_s12_medium_chain_v50.py').read_text(encoding='utf-8').replace("command=['l3_plains_stage_v55.py'","command=['l3_plains_stage_v56.py'"))]:
 ast.parse(code);dest=p/name
 if dest.exists():assert dest.read_text(encoding='utf-8')==code
 else:dest.write_text(code,encoding='utf-8')
 print(name,hashlib.sha256(dest.read_bytes()).hexdigest())
