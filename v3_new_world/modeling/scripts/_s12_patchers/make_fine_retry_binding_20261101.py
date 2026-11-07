"""Reuse a retained failed iterate to seed the same constraint-generation QP.
REUSE CHECK: F54 exact objective/backend, stopped candidate1 correction,
chain49 real before contracts/tracker. No tolerance or physical-rule change.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1]
def publish(name,s):
 ast.parse(s);dest=p/name
 if dest.exists():assert dest.read_text(encoding='utf-8')==s
 else:dest.write_text(s,encoding='utf-8')
 print(name,hashlib.sha256(dest.read_bytes()).hexdigest())
old=(p/'l3_plains_stage_v54.py').read_text(encoding='utf-8');s=old
s=s.replace('constraint_generation=False, constraint_observer=None):','constraint_generation=False, constraint_observer=None, constraint_generation_seed=None):')
needle='constraint_solver_time_limit_s,constraint_generation,constraint_observer)';assert s.count(needle)==1
s=s.replace(needle,'constraint_solver_time_limit_s,constraint_generation,constraint_observer,constraint_generation_seed)')
needle="generation=False, observer=None):";assert s.count(needle)==1;s=s.replace(needle,"generation=False, observer=None, generation_seed=None):")
needle='        started=time.perf_counter();history=[];round_index=0';assert s.count(needle)==1
s=s.replace(needle,'''        if generation_seed is not None:
            seed=np.asarray(generation_seed,dtype=float)
            if not generation or seed.shape!=initial.shape or not np.isfinite(seed).all():raise ValueError('Malformed retained constraint seed')
            # The same numerical tolerance identifies potentially binding rows.
            # This affects the first subset only; all full constraints and KKT
            # conditions remain unchanged and are independently checked below.
            selected|=C@seed<=lower+tol
        started=time.perf_counter();history=[];round_index=0''')
needle='    history=[]\n    def observe(event):';assert s.count(needle)==1
s=s.replace(needle,'''    retained_seed=None
    if cfg.get('retained_solver_seed'):
        with np.load(cfg['retained_solver_seed']) as saved:retained_seed=saved['correction']
        if retained_seed.shape!=(int(free.sum()),) or not np.isfinite(retained_seed).all():raise ValueError('Retained solver seed registration')
    history=[]
    def observe(event):''')
needle="constraint_solver_time_limit_s=cfg['solver_seconds'],constraint_observer=observe)";assert s.count(needle)==1
s=s.replace(needle,"constraint_solver_time_limit_s=cfg['solver_seconds'],constraint_observer=observe,constraint_generation_seed=retained_seed)")
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)};assert {k for k in a if a[k]!=b[k]}=={'join_earth_gradients','_downhill_gradient_fit','fine_review_main'}
publish('l3_plains_stage_v55.py',s)
old=(p/'c1_s12_medium_chain_v49.py').read_text(encoding='utf-8');assert old.count("command=['l3_plains_stage_v54.py'")==1
publish('c1_s12_medium_chain_v50.py',old.replace("command=['l3_plains_stage_v54.py'","command=['l3_plains_stage_v55.py'"))
