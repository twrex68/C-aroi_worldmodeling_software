"""Bound source references and a guarded regional build context."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def ref(p):return dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
f=read(P/'carrand_families_v1.json')['inputs'];g=read(P/'carrand_gap_range_v1.json')['inputs'];i={k:f[k] for k in ['context','provinces','source','partition','ranges','ruled','district_data','freeze']}
i.update({k:g[k] for k in ['aux','holes','v13_report','transform']});i['reference']=read(R/'ChatGPT/world_model/evidence/saral_bank_fit_diagnostics_v1.work/SARAL_BANK_FIT_DIAGNOSTICS_v1.json')['inputs']['reference']
i['accepted_grade']=ref(R/'ChatGPT/world_model/profiles/saral_valley_grade_approval_v1.json')
v=dict(inputs=i,native_bbox=[2086,2295,2514,2864],guard_native_cells=64)
with (P/'saral_margin_context_v1.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
