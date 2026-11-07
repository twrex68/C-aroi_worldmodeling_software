"""REUSE CHECK: F72 coverage prefix, actual 27-window census, F70 source inputs.
Replace an invalid novelty proxy (one source/rotation use) with explicit input
reuse accounting. A unique rotation never proved novelty, and a repeated input
does not prove an exact final copy. Actual post-fit repetition remains a RED /
unresolved admission gate until independently checked. No terrain is approved.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'l3_plains_stage_v72.py').read_text(encoding='utf-8')
old="        if len(records)>=4*len(banks):raise ValueError('Distinct rigid donor orientations exhausted; no repeated stamp admitted')\n"
assert s.count(old)==1;t=s.replace(old,'')
t=t.replace('uses=np.zeros(len(banks),int);used=set()','uses=np.zeros(len(banks),int);used={}')
t=t.replace("if (bi,quarter) not in used:candidates.append((uses[bi],float(np.sum((r.T@sg-tg)**2)),float(rng.random()),bi,quarter))","candidates.append((uses[bi],used.get((bi,quarter),0),float(np.sum((r.T@sg-tg)**2)),float(rng.random()),bi,quarter))")
t=t.replace("_,cost,_,bi,quarter=min(candidates);used.add((bi,quarter));bank=banks[bi]","_,_,cost,_,bi,quarter=min(candidates);used[(bi,quarter)]=used.get((bi,quarter),0)+1;bank=banks[bi]")
t=t.replace("        per_reference_placements={b['id']:sum(p['bank_index']==i for p in records) for i,b in enumerate(banks)},","        per_reference_placements={b['id']:sum(p['bank_index']==i for p in records) for i,b in enumerate(banks)},\n        source_orientation_uses=[dict(reference_id=banks[bi]['id'],quarter_turn=q,uses=n) for (bi,q),n in sorted(used.items())],\n        repetition_gate='UNRESOLVED: actual integrated/fitted fields and overlap lineage required before candidate',")
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(s),funcs(t);assert {k for k in a if a[k]!=b[k]}=={'prepare_earth_target_neighbourhoods'}
(p/'l3_plains_stage_v73.py').write_text(t,encoding='utf-8',newline='\n')
check=(p/'_scratch/whole_target_context_check_20261101.py').read_text(encoding='utf-8').replace('l3_plains_stage_v71','l3_plains_stage_v73').replace("'whole_target_context_20261101'","'whole_target_context_20261101_r3'").replace("'_w_whole_target_context_20261101'","'_w_whole_target_context_20261101_r3'")
(p/'_scratch/whole_target_context_check_20261101_v3.py').write_text(check,encoding='utf-8',newline='\n')
