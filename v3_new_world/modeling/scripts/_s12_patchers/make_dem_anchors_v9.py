"""v9: raise the sampler's bounded-support capacity for the approved 50 km views.
REUSE CHECK: c1_dem_anchors_v8 owns every sampling, mosaic and comparison
equation; nothing changes but one capacity constant. The _grid guard bounded
views to 3,000,000 cells (1,732 px square, about 43.3 km at 25 m), an
implementation memory bound, not a scientific gate: the approved LP-E024
roster masks are +-25 km, needing 2,000 px square views (50 km at 25 m,
about 32 MB per float64 field). v9 raises the bound to 13,000,000 cells
(3,605 px square, about 90 km at 25 m), still trivially within the 32 GiB
envelope. Every request legal under v8 behaves bit-identically.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'c1_dem_anchors_v8.py').read_text(encoding='utf-8')
OLD="    _need(count >= 5 and count*count <= 3_000_000 and abs(count*step_km-size_km)<1e-8,\n          'physical extent must be exactly divisible by spacing within bounded size')"
NEW="    _need(count >= 5 and count*count <= 13_000_000 and abs(count*step_km-size_km)<1e-8,\n          'physical extent must be exactly divisible by spacing within bounded size')"
assert old.count(OLD)==1
text=old.replace(OLD,NEW,1)
ast.parse(text)
fn=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
aa,bb=fn(old),fn(text)
changed={k for k,v in aa.items() if bb[k]!=v}
assert changed=={'_grid'},changed
assert set(bb)==set(aa)
dest=p/'c1_dem_anchors_v9.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
