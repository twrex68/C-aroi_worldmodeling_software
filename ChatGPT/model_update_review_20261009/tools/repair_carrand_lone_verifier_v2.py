"""Retain v1 failure and supply the unchanged original cone signature's reason."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy

identity=held('lone_spatial_dependencies_v1')
failed_ref=ref(E+'carrand_lone_spatial_dependencies_verified_v1.json');failed=read(failed_ref['path'])
assert not failed['passed'] and failed['accounting']['active_processes']==0
error=failed['result']['error'];assert "TypeError: lp_cone() missing 1 required positional argument: 'reason_'" in error
old_path=T+'verify_carrand_lone_dependencies_v1.py';old=(ROOT/old_path).read_text(encoding='utf-8')
before="env['lp_cone'](i,s,dict(r_eq_km=rounded),0.0,False,dy,dx)"
after="env['lp_cone'](i,s,dict(r_eq_km=rounded),0.0,False,dy,dx,'extent-proof')"
assert old.count(before)==1
new=old.replace(before,after);compile(new,'verify_carrand_lone_dependencies_v2.py','exec')
tree=ast.parse((ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py').read_text(encoding='utf-8'))
cone=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='lp_cone')
assert cone.args.args[-1].arg=='reason_'
prefix=[]
for n in cone.body:
    prefix.append(n)
    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='s3_' for t in n.targets):break
assert not any(isinstance(n,ast.Name) and n.id=='reason_' for root in prefix for n in ast.walk(root))
new_path=T+'verify_carrand_lone_dependencies_v2.py'
with (ROOT/new_path).open('x',encoding='utf-8',newline='\n') as f:f.write(new)
diagnosis=E+'carrand_lone_verifier_signature_fix_v1.json'
save(diagnosis,dict(passed=True,metadata_only=True,failed_receipt=failed_ref,original_verifier=ref(old_path),corrected_verifier=ref(new_path),
    exact_error=error,replacement=dict(before=before,after=after,count=1),
    original_reason_parameter_not_read_by_geometry_prefix=True,numerical_recipe_changed=False,terrain_changed=False,
    scope='Verifier-only missing original function argument. Preserve the failed receipt and source unmodified; use a fresh versioned verifier job. The reason string is not used by the geometry prefix, and no geometry arithmetic changes.'))
cfg=read(P+'carrand_lone_spatial_dependencies_verified_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs']['verifier_signature_fix']=ref(diagnosis);cfg.update(worker_module='verify_carrand_lone_dependencies_v2',worker_source=ref(new_path))
sources={r['path']:r for r in deps['sources']}
for name in ('verify_carrand_lone_dependencies_v2.py','repair_carrand_lone_verifier_v2.py'):sources[T+name]=ref(T+name)
deps['sources']=[sources[k] for k in sorted(sources)]
stem='carrand_lone_spatial_dependencies_verified_v2'
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg)
print(dict(report=E+stem+'.json',boundary=identity['next_task'],geometry_arithmetic_changed=False))
