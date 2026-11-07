"""Optional containment of abandoned hybrid-breach branches.
REUSE CHECK: integrity9 hybrid_flood is the installed local mechanism. It
currently enqueues an abandoned raw low as if its receiving repair succeeded.
Keep default byte-for-byte algorithm semantics; explicit isolation is tested
against actual surface routes, not assumed to solve every abandoned basin.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];source=p/'l3_drainage_integrity_v9.py'
s=source.read_text(encoding='utf-8')
old='path, spath, repair_trigger=None):';new='path, spath, repair_trigger=None, isolate_abandoned=False):'
assert s.count(old)==1;s=s.replace(old,new)
old='''                elif best - z[nb] > max_fill:
                    n_abandon += 1
'''
new='''                elif best - z[nb] > max_fill:
                    n_abandon += 1
                    # ALL terrain subclasses require 6-12 fine GIS/image
                    # references before and after shaping. A failed depression
                    # is not a qualified receiving branch. Optional isolation
                    # leaves its heights intact and lets other flood fronts
                    # reach unvisited upstream terrain. Actual D8/Dinf checks
                    # must still detect capture by the untouched low basin.
                    if isolate_abandoned:
                        continue
'''
assert s.count(old)==1;s=s.replace(old,new)
target=p/'l3_drainage_integrity_v10.py'
assert not target.exists();target.write_text(s,encoding='utf-8')
funcs=lambda text:{n.name:ast.dump(n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(source.read_text(encoding='utf-8')),funcs(s)
assert all(b[k]==v for k,v in a.items() if k!='hybrid_flood')
print(target)
