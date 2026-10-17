"""Canonicalize a legacy SHA-only partition reference without changing its identity."""
from prepare_carrand_region143_context_v3 import ROOT,T,P,E,read,ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy
held('growth_spatial_v1')
old='inspect_carrand_growth_requirements_v1.py';new='inspect_carrand_growth_requirements_v2.py';original=(ROOT/T/old).read_text(encoding='utf-8')
before="    with np.load(bound(binding['inputs']['partition']), allow_pickle=False) as f:"
after="    partition=binding['inputs']['partition'];partition_path=ROOT/partition['path']\n    actual=file_identity(partition_path);assert actual['sha256']==partition['sha256']\n    if 'bytes' in partition:assert actual['bytes']==partition['bytes']\n    canonical=dict(partition,bytes=actual['bytes'])\n    with np.load(bound(canonical), allow_pickle=False) as f:"
assert original.count(before)==1;text=original.replace(before,after);assert text.replace(after,before)==original;compile(text,new,'exec')
with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
diagnostic=E+'carrand_growth_requirements_partition_reference_fix_v2.json'
save(diagnostic,dict(passed=True,metadata_only=True,failed_attempt=ref(E+'carrand_growth_driver_requirements_v1.json'),original=ref(T+old),adapted=ref(T+new),before=before,after=after,reverse_source_exact=True,source_identity_unchanged=True,numerical_arithmetic_unchanged=True,scope='The retained partition binding has SHA256 but no byte-count field. Confirm its original SHA, optionally verify existing byte count, then supply measured bytes to the strict reference checker. Preserve failed v1 and original binding unchanged.'))
cfg=read(P+'carrand_growth_driver_requirements_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for name in (new,'repair_carrand_growth_requirements_v2.py'):sources[T+name]=ref(T+name)
stem='carrand_growth_driver_requirements_v2';deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps)
cfg['inputs'].update(provenance_dependencies=ref(P+stem+'_dependencies.json'),partition_reference_fix=ref(diagnostic));cfg.update(worker_module=new[:-3],worker_source=ref(T+new))
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
