"""Keep legacy exporter control identities in their exact declared format."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref
from carrand_controller_identity_v1 import held
from carrand_durable_metadata_v1 import save
held('texture_dependencies_v1')
r=read(E+'carrand_texture_extension_sources_v1.json')
assert not r['passed'] and not r['changed'] and r['accounting']['active_processes']==0
assert "terrain.record['inputs']['native_bank_control']==cfg['inputs']['native_bank_control']" in r['result']['error']
cfg=read(P+'carrand_texture_extension_sources_v1.json');terrain=read(cfg['inputs']['terrain']['path'])
for key in ('native_bank_control','native_valley_control'):
    old=cfg['inputs'][key];declared=terrain['inputs'][key]
    assert {k:old[k] for k in ('path','sha256')}==declared and ref(declared['path'])==old
source=(ROOT/T/'prepare_carrand_texture_extensions_v1.py').read_bytes().decode('utf-8')
source=source.replace('carrand_texture_extension_sources_v1','carrand_texture_extension_sources_v2')
source=source.replace('carrand_texture_extended_contexts_v1','carrand_texture_extended_contexts_v2')
source=source.replace('carrand_texture_extended_contexts_verified_v1','carrand_texture_extended_contexts_verified_v2')
source=source.replace("    if a.stage=='export':\n        regions=[];tiles=[]", "    if a.stage=='export':\n        cfg['inputs']['diagnosed_export_attempt']=ref(E+'carrand_texture_extension_sources_v1.json')\n        terrain=read(cfg['inputs']['terrain']['path'])\n        for key in ('native_bank_control','native_valley_control'):\n            assert ref(terrain['inputs'][key]['path'])==cfg['inputs'][key]\n            cfg['inputs'][key]=terrain['inputs'][key]\n        regions=[];tiles=[]")
source=source.replace("        save(plan,dict(passed=True,requirements=cfg['inputs']['requirements'],regions=regions,tiles=tiles,parts=[dict(part=1,tiles=tiles)],\n            scope='Exact source strips needed to close two full native hill components and their contact halos. Existing contexts and ownership remain immutable.'))",
    "        saved=read(plan)\n        assert saved['passed'] and saved['regions']==regions and saved['tiles']==tiles and saved['parts']==[dict(part=1,tiles=tiles)]")
source=source.replace("sources[T+'prepare_carrand_texture_extensions_v1.py']=ref(T+'prepare_carrand_texture_extensions_v1.py')", "sources[T+'prepare_carrand_texture_extensions_v2.py']=ref(T+'prepare_carrand_texture_extensions_v2.py')\n    sources[T+'repair_carrand_texture_extension_profile_v1.py']=ref(T+'repair_carrand_texture_extension_profile_v1.py')")
compile(source,'<extension profile v2>','exec')
with (ROOT/T/'prepare_carrand_texture_extensions_v2.py').open('xb') as f:f.write(source.encode('utf-8'))
save(E+'carrand_texture_extension_schema_fix_v1.json',dict(failed_attempt=ref(E+'carrand_texture_extension_sources_v1.json'),
    diagnosis='Exporter v4 requires exact equality to terrain binding control dictionaries. Preparation profile used path/sha256/bytes; unchanged terrain binding stores path/sha256. File contents and SHA-256 are identical.',
    fix='For exporter profile only, independently check full identity then use exact declared terrain control dictionaries, matching all prior successful source-export profiles. Keep full identities for downstream bound() consumers.',
    numerical_state='Stopped before source export loop; no array payload was emitted. Fresh v2 profile retains original code, plan and failed v1 attempt.'))
print('Profile repair generated; original exporter unchanged.')
