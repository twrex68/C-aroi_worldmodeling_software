"""Adapt the measured original tile inventory to verified post-saddle candidates."""
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
old='inspect_carrand_fit_region_preparation_v3.py'
new='inspect_carrand_growth_preparation_support_v1.py'
original=(ROOT/T/old).read_text(encoding='utf-8-sig');source=original
changes=[
 ("owned=a['saved_own']", "owned=a['candidate_growth_own']"),
 ("dom=~a['driver_protect']&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])", "dom=a['post_saddle_domain']"),
 ("source['movable_source_cells']", "source['counts']['post_saddle_candidate_cells']"),
 ("entire_extended_context_clear_of_held_pass_effects=not overlapping,", "all_extended_context_pass_contacts_registered=all(r['label'] in range(1,23) for r in overlapping),"),
 ('CARRAND_FIT_REGION_PREPARATION_SUPPORT_v3','CARRAND_GROWTH_PREPARATION_SUPPORT_v1'),
 ("full_driver_prepared=False,complete_nonlocal_operands_verified=False,terrain_grown=False,", "full_driver_prepared=False,complete_nonlocal_operands_verified=False,terrain_grown=False,computation_only=True,new_erosion_admitted=False,existing_fitting_targets_unchanged=True,expanded_saddle_context_verified=False,"),
 ("Actual complete source component and original 24-cell tile buffer measured.", "Verified post-saddle computation component and original 24-cell tile buffer measured. Registered pass contacts require exact expanded-context carry before preparation; no no-pass exemption is claimed.")]
for before,after in changes:
    expected=2 if before=='CARRAND_FIT_REGION_PREPARATION_SUPPORT_v3' else 1
    assert source.count(before)==expected,(before,source.count(before));source=source.replace(before,after)
compile(source,new,'exec');restored=source
for before,after in reversed(changes):restored=restored.replace(after,before)
assert restored==original
with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(source)
save(E+'carrand_growth_preparation_support_adaptation_v1.json',dict(passed=True,metadata_only=True,original=ref(T+old),adapted=ref(T+new),changes=[dict(before=b,after=a) for b,a in changes],reverse_source_exact=True,original_group_radius_and_tile_buffer_unchanged=True,expanded_context_passes_are_pending_not_waived=True))
print('Post-saddle computation support inspector staged.')
