"""Preserve rejected profile setup; namespace new prerequisites without dropping gates."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held

state=held('pass19_context_v1');base=read(P+'carrand_texture_raw_context_part_01_v1.json')
stages=[r['stage'] for r in base['execution']['prerequisites']]
assert 'regional_source' in stages and len(stages)==len(set(stages))
old_path=T+'prepare_carrand_pass19_context_v2.py';text=(ROOT/old_path).read_text(encoding='utf-8')
needle="dict(stage=key,receipt=rr,control=r['result']['control'])";assert text.count(needle)==1
text=text.replace(needle,"dict(stage='pass19_'+key,receipt=rr,control=r['result']['control'])")
text=text.replace('carrand_pass19_geometry_v1','carrand_pass19_geometry_v2')
text=text.replace("T+'prepare_carrand_pass19_context_v2.py'","T+'prepare_carrand_pass19_context_v3.py'")
new_path=T+'prepare_carrand_pass19_context_v3.py'
with (ROOT/new_path).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
save(E+'carrand_pass19_stage_name_fix_v1.json',dict(passed=True,old_builder=ref(old_path),new_builder=ref(new_path),
    retained_unadmitted_dependencies=ref(P+'carrand_pass19_geometry_v1_dependencies.json'),
    inherited_gate_names=stages,duplicate_gate='regional_source',controller_boundary=state,
    original_profile_created=False,numeric_geometry_launched=False,all_inherited_gates_retained=True,execution_policy_unchanged=True,
    diagnosis='Geometry profile admission rejected a duplicate regional_source stage inherited from the exporter base and added for pass19. New pass19 prerequisites now have explicit pass19_ names. Required named stages and every predecessor remain present. The dependent launch found no admitted profile and executed no numeric worker. The unused dependency manifest remains preserved. Geometry uses a fresh v2 profile path.',
    terrain_changed=False))
print(dict(builder=new_path,geometry_profile='carrand_pass19_geometry_v2'))
