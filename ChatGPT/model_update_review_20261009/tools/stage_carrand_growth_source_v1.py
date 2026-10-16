"""Adapt proven source operators for computation-only regions, preserving originals."""
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save

edits={
 'plan_carrand_texture_sources_v1.py':('plan_carrand_growth_sources_v1.py',[
  ("assert skip==deps['existing_prepared_regions']", "assert skip==cfg['registered_target_regions']"),
  ("assert len(regions)==len(deps['source_regions']) and not any(r['touching_held_passes'] for r in regions)", "assert len(regions)==52==len(deps['source_regions']); assert sorted(r['label'] for r in regions)==deps['required_initial_regions']"),
  ("row['source_domain_cells']", "row['initial_source_domain_cells']"),
  ("no_held_pass_dependency=not row['touching_held_passes']", "held_pass_dependencies_explicit=set(row['possible_held_passes']).issubset(set(deps['required_passes']))"),
  ("held_pass_dependencies=[],saddle_preparation_pending=False", "held_pass_dependencies=row['possible_held_passes'],saddle_preparation_pending=bool(row['possible_held_passes']),computation_only=True,target_ownership_admitted=False"),
  ("CARRAND_TEXTURE_SOURCE_PLANS_v1.json", "CARRAND_GROWTH_SOURCE_PLANS_v1.json"),
  ("independent_verified=False,numeric_source_exported=False", "computation_only=True,target_ownership_admitted=False,scope_binding=cfg['inputs']['ownership_scope'],independent_verified=False,numeric_source_exported=False"),
  ("All additional texture source regions remain separate with complete membership, physical exclusions and source export schedules. Complete native bank/valley packs are bound. Driver grouping, numeric source and nonlocal preparation are still pending.", "All 52 computational source regions remain separate after physical exclusions. These masks are source candidates, not new fitting targets or admitted erosion ownership. Passes 19, 21 and 22 remain explicit dependencies. Numeric export, post-saddle grouping and original transient preparation are still pending.")]),
 'verify_carrand_texture_sources_v1.py':('verify_carrand_growth_sources_v1.py',[
  ("assert certified==deps and certified['checks']['candidate_membership_independently_replayed']", "assert certified['inputs']['candidate']==cfg['inputs']['dependencies'] and all(certified['checks'].values())"),
  ("deps['existing_prepared_regions']", "cfg['registered_target_regions']"),
  ("row['source_domain_cells']", "row['initial_source_domain_cells']"),
  ("r['source_domain_cells']", "r['initial_source_domain_cells']"),
  ("no_held_passes=not row['touching_held_passes'] and not doc['held_pass_dependencies']", "held_passes_explicit=doc['held_pass_dependencies']==row['possible_held_passes'] and doc['saddle_preparation_pending']==bool(row['possible_held_passes'])"),
  ("ix=np.concatenate(allowned)", "ix=np.concatenate(allowned)\n    inventory=load_json(bound(cfg['inputs']['inventory']))\n    with np.load(bound(inventory['payload']),allow_pickle=False) as f:assert not f['owners'].ravel()[ix].any()\n    scope=load_json(bound(cfg['inputs']['ownership_scope']));assert scope['registered_target_cells']==7098556 and scope['registered_target_regions']==126\n    assert scope['context_only_original_regions']==sorted(rows) and not scope['raw_context_completion_promotes_new_fitting_targets']\n    checks['all_context_masks_disjoint_from_existing_target_owners']=True\n    checks['target_set_unchanged_and_bound']=plan['scope_binding']==cfg['inputs']['ownership_scope'] and plan['computation_only'] and not plan['target_ownership_admitted']"),
  ("CARRAND_TEXTURE_SOURCE_PLANS_VERIFIED_v1.json", "CARRAND_GROWTH_SOURCE_PLANS_VERIFIED_v1.json"),
  ("numeric_source_exported=False,full_driver_prepared=False", "computation_only=True,target_ownership_admitted=False,numeric_source_exported=False,full_driver_prepared=False"),
  ("Every remaining region independently grouped with integer-disk morphology and replayed in different physical-query batches. Original native control packs independently match every owned bank/valley contact. All masks remain separate; source export and numerical preparation are pending.", "All 52 computational source masks independently grouped by integer-disk morphology and checked against original physical controls in different query batches. Existing target owners remain disjoint. Pending held passes are retained explicitly; no extra erosion or target admission is implied.")])}
records=[]
for old,(new,replacements) in edits.items():
    original=(ROOT/T/old).read_text(encoding='utf-8-sig');source=original
    for before,after in replacements:
        assert source.count(before)==1,(old,before,source.count(before))
        source=source.replace(before,after)
    compile(source,new,'exec')
    restored=source
    for before,after in reversed(replacements):
        assert restored.count(after)==1,(new,after)
        restored=restored.replace(after,before)
    assert restored==original
    with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(source)
    records.append(dict(original=ref(T+old),adapted=ref(T+new),replacements=[dict(before=b,after=a) for b,a in replacements],reverse_source_exact=True))
save(E+'carrand_growth_source_adaptation_v1.json',dict(passed=True,metadata_only=True,records=records,scope='Generalize established physical source plans to 52 context-only regions. Preserve pending saddles and existing target ownership. No terrain formula changed.'))
print('Created computation-only source planning and independent verification operators.')
