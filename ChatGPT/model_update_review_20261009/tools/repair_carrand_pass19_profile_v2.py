"""Retain the failed v1 binding and supply required byte identities in v2."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held

state=held('pass19_context_v1')
failed=read(E+'carrand_pass19_source_verified_v1.json');assert not failed['passed'] and failed['accounting']['active_processes']==0
cfg=read(P+'carrand_pass19_source_verified_v1.json')
missing={k:r for k,r in cfg['inputs'].items() if 'bytes' not in r}
assert missing
fixed={}
for k,r in missing.items():
    value=ref(r['path']);assert value['sha256']==r['sha256'];fixed[k]=value
source_path=T+'prepare_carrand_pass19_context_v1.py';source=(ROOT/source_path).read_text(encoding='utf-8')
old="cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-pass19-original-context-v1|'+cfg['inputs']['plan']['sha256'])"
assert source.count(old)==1
replacement="""# Older exporter profiles use SHA-only references. Numeric bound() requires
    # byte counts too; canonicalize only after verifying the original hashes.
    for key,value in list(cfg['inputs'].items()):
        complete=ref(value['path']);assert complete['sha256']==value['sha256'],key
        if 'bytes' in value:assert complete['bytes']==value['bytes'],key
        cfg['inputs'][key]=complete
    """+old
source=source.replace(old,replacement).replace('carrand_pass19_source_verified_v1','carrand_pass19_source_verified_v2')
source=source.replace("T+'prepare_carrand_pass19_context_v1.py'","T+'prepare_carrand_pass19_context_v2.py'")
new_path=T+'prepare_carrand_pass19_context_v2.py'
with (ROOT/new_path).open('x',encoding='utf-8',newline='\n') as f:f.write(source)
save(E+'carrand_pass19_profile_identity_fix_v1.json',dict(passed=True,failed_receipt=ref(E+'carrand_pass19_source_verified_v1.json'),
    failed_profile=ref(P+'carrand_pass19_source_verified_v1.json'),old_builder=ref(source_path),new_builder=ref(new_path),
    missing_byte_identity_inputs=missing,verified_complete_identities=fixed,controller_boundary=state,
    diagnosis='The inherited exporter profile allows SHA-only identities; the verifier bound() requires both sha256 and bytes and stopped before reading numeric payloads. All missing byte counts now measured with original SHA256 equality. No numerical source/worker/array or terrain changes.',
    original_failed_source_and_receipt_retained=True,terrain_changed=False))
print(dict(fixed_inputs=sorted(missing),next_profile='carrand_pass19_source_verified_v2'))
