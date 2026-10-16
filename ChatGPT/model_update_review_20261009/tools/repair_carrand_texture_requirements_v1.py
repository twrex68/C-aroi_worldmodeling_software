"""Repair a legacy partition identity schema mismatch without changing input data."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v1 import held
from launch_carrand_scoped_worker_v5 import validate_policy

held('texture_dependencies_v1')
failed=read(E+'carrand_texture_driver_requirements_v1.json')
assert not failed['passed'] and failed['accounting']['active_processes']==0 and not failed['changed']
assert "KeyError: 'bytes'" in failed['result']['error']
source=(ROOT/T/'inspect_carrand_texture_requirements_v1.py').read_bytes().decode('utf-8')
old="    with np.load(bound(binding['inputs']['partition']), allow_pickle=False) as f:\n        cls = f['cls']"
new="    partition = binding['inputs']['partition']\n    partition_path = ROOT/partition['path']\n    assert file_identity(partition_path)['sha256'] == partition['sha256']\n    with np.load(partition_path, allow_pickle=False) as f:\n        cls = f['cls']"
assert source.count(old)==1
source=source.replace(old,new).replace('CARRAND_TEXTURE_DRIVER_REQUIREMENTS_v1','CARRAND_TEXTURE_DRIVER_REQUIREMENTS_v2')
with (ROOT/T/'inspect_carrand_texture_requirements_v2.py').open('xb') as f:f.write(source.encode('utf-8'))
cfg=read(P+'carrand_texture_driver_requirements_v1.json')
cfg['inputs']['diagnosed_attempt']=ref(E+'carrand_texture_driver_requirements_v1.json')
cfg['worker_module']='inspect_carrand_texture_requirements_v2';cfg['worker_source']=ref(T+'inspect_carrand_texture_requirements_v2.py')
deps=read(cfg['inputs']['provenance_dependencies']['path'])
sources={r['path']:r for r in deps['sources']}
for name in ('inspect_carrand_texture_requirements_v2.py','repair_carrand_texture_requirements_v1.py'):
    sources[T+name]=ref(T+name)
deps['sources']=[sources[k] for k in sorted(sources)]
save(P+'carrand_texture_driver_requirements_v2_dependencies.json',deps)
cfg['inputs']['provenance_dependencies']=ref(P+'carrand_texture_driver_requirements_v2_dependencies.json')
validate_policy(cfg);save(P+'carrand_texture_driver_requirements_v2.json',cfg)
save(E+'carrand_texture_requirements_schema_fix_v1.json',dict(failed_attempt=ref(E+'carrand_texture_driver_requirements_v1.json'),
    diagnosis='Legacy source partition identity has path/sha256 but no bytes. The new generic bound call expected bytes and failed before loading native arrays.',
    fix='Use the established source-reader partition SHA-256 validation, then load the identical partition file. Original v1 code and failure retained; no numerical data or recipe changed.',
    early_setup_observation='A setup invocation before ACK existed failed at held(), before any profile or numerical launch. Same live controller subsequently acknowledged completed step144; no interrupted step.',
    draft_repair_syntax='The unpinned repair builder initially had an extra closing parenthesis; Python rejected it before any code executed. Corrected before generating or binding the v2 worker.'))
print(E+'carrand_texture_driver_requirements_v2.json')
