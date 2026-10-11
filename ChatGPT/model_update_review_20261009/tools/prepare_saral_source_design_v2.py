"""Bind the established 32-cell plain residual support explicitly."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];T=R/'ChatGPT/model_update_review_20261009/tools';P=R/'ChatGPT/world_model/profiles'
def ref(p):return dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
p=json.loads((P/'saral_source_design_v1.json').read_text(encoding='utf-8'));prior=P/'carrand_fresh_carry_v1.json';p['inputs']['carry_policy']=ref(prior);p['parameters']=dict(control_residual_radius_native_cells=json.loads(prior.read_text(encoding='utf-8'))['parameters']['control_residual_radius_native_cells'])
with (P/'saral_source_design_v2.json').open('x',encoding='utf-8') as f:json.dump(p,f,indent=2);f.write('\n')
src=(T/'build_saral_source_design_v1.py').read_text(encoding='utf-8').replace("saral_source_design_v1.json'","saral_source_design_v2.json'").replace('SARAL_DESIGNED_SOURCE_CORE_v1','SARAL_DESIGNED_SOURCE_CORE_v2')
src=src.replace('t.origin,t.step,8)','t.origin,t.step,p[\'parameters\'][\'control_residual_radius_native_cells\'])')
src=src.replace("checks=dict(all_native_grade_controls_present", "checks=dict(established_plain_residual_radius=p['parameters']['control_residual_radius_native_cells']==d['carry_policy']['parameters']['control_residual_radius_native_cells'],all_native_grade_controls_present")
src=src.replace('rec=dict(inputs=p[\'inputs\'],','rec=dict(inputs=p[\'inputs\'],parameters=p[\'parameters\'],')
with (T/'build_saral_source_design_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(src)
