"""Keep original fitting targets distinct from complete computational contexts."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save

m,_=passed('carrand_context_growth_dependencies_v1_verified');i,_=passed('carrand_postfit_context_v6')
save(P+'carrand_context_ownership_scope_v1.json',dict(passed=True,metadata_only=True,
    registered_target_inventory=i['result']['control'],active_unowned_context_verified=m['result']['control'],
    registered_target_cells=7098556,registered_target_regions=126,
    context_only_original_regions=read(m['result']['control']['path'])['additional_initial_regions'],
    raw_context_may_require_complete_growth_components=True,raw_context_completion_reseeds_height_envelope=False,
    raw_context_completion_promotes_new_fitting_targets=False,existing_owner_ids_must_remain_unchanged=True,
    new_erosion_admitted=False,authoritative_fitting_targets_expanded=False,
    required_before_context_erosion=['Actual source/physical/post-saddle component closure','Complete original transient preparation and global operands','Bounded working-grid and resource proof','Separate context ownership with no existing-owner overlap'],
    required_before_any_target_expansion='Explicit numerical dependency evidence and a new bound contract; full-component raw context alone is insufficient.',
    scope='Implementation distinction derived from the current registered target set and verified unowned-context map. Context needed to compute existing targets must remain separate from new target selection. This does not narrow the author goal or approve terrain; it prevents circular context expansion without dependency evidence.'))
old=T+'record_carrand_context_growth_v1.py';source=(ROOT/old).read_text(encoding='utf-8')
needle="new['next_work'][0]='After final delivery/local commit"
assert source.count(needle)==1
source=source.replace(needle,"new['context_post_saddle_dependencies_v127']['context_ownership_scope']=ref(P+'carrand_context_ownership_scope_v1.json')\n"+needle)
needle="No source-region bound automatically admits erosion. Preserve current126 owners"
assert source.count(needle)==1
source=source.replace(needle,"No source-region bound automatically admits erosion. Keep full raw computational context separate from the existing7098556 target cells; raw context must not automatically reseed the fitting-height envelope or expand target ownership. Preserve current126 owners")
needle="Whole fitting-group statistics and finite ordered dependency requirements still need resolution before any new ownership/erosion is registered."
assert source.count(needle)==1
source=source.replace(needle,needle+" The explicit context-ownership scope profile keeps complete raw computation regions separate from the current7098556 registered fitting targets. Completing a raw context region must not itself reseed the height envelope or promote all its cells to new fitting targets; any target expansion needs explicit dependency evidence and a new bound contract. This prevents circular widening without narrowing the author goal.")
with (ROOT/T/'record_carrand_context_growth_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
save(E+'carrand_context_scope_record_v1.json',dict(passed=True,scope_contract=ref(P+'carrand_context_ownership_scope_v1.json'),
    preserved_original_writer=ref(old),successor_writer=ref(T+'record_carrand_context_growth_v2.py'),
    numeric_arrays_changed=False,new_erosion_admitted=False,
    finding='Complete raw computational component closure and final fitting target closure are distinct. Re-seeding target closure from every context component would create avoidable circular scope expansion.',
    fix='Bind separate context-only scope to contract127; preserve existing targets and require explicit dependency evidence for any target enlargement.'))
print('Staged separate context-ownership scope and writer v2; no arrays changed.')
