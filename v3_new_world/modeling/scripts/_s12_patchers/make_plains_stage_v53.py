"""Complete F52's diagnosed missing bound block; no numerical rule change.
REUSE CHECK: F52 fixed-order planner; its patcher missed an integer-zero
text anchor. Assert exact replacement count and unchanged other ASTs.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v52.py').read_text(encoding='utf-8')
start=old.index('def _earth_target_branch_batch(');end=old.index('def plan_earth_target_branches(',start);part=old[start:end]
needle='            energy=0.;contacts=0\n';assert part.count(needle)==1
part=part.replace(needle,'''            bound=np.inf
            if guard_height:
                for j in range(start,start+size):
                    p=(ay+offsets[j,0])*w+ax+offsets[j,1];bound=min(bound,upper[p])
                terminal=q
                while free[terminal]:terminal=routes[terminal]
                if bound<=base[terminal]:continue
            energy=0.;contacts=0
''')
s=old[:start]+part+old[end:];a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
assert {k for k in a if a[k]!=b[k]}=={'_earth_target_branch_batch'}
dest=p/'l3_plains_stage_v53.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==s
else:dest.write_text(s,encoding='utf-8')
print(dest.name,hashlib.sha256(dest.read_bytes()).hexdigest())
