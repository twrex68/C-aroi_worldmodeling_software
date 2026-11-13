"""Adapt the established sa13 administrative CAS closure for this checkpoint."""
from pathlib import Path
D=Path(__file__).resolve().parent
source=(D.parent/'sa13/close_round.py').read_text(encoding='utf-8')

def replace(old,new):
    global source
    assert old in source,old
    source=source.replace(old,new)

replace('.sa13.tmp','.ci13.tmp')
replace("assert len(j['owners']) == 926","assert len(j['owners']) == 938")
replace("cl['owned_seconds_remaining'] == 880.07 and cl['new_output_bytes_remaining'] == 4015744170", "cl['owned_seconds_remaining'] == 532.09 and cl['new_output_bytes_remaining'] == 3952976051")
begin=source.index("roles = read(D / 'roles_r2/out/REPORT.json')")
end=source.index('owners = []',begin)
source=source[:begin]+'''lineage = read(D / 'lineage_r1/out/REPORT.json')
assert verify['passed'] and verify['complete_request_set']
assert verify['metadata_verified'] == verify['image_tiles_read'] == 345
assert verify['independently_checked_image_pixels'] == 4131056
assert verify['complete_overview_study_cells'] == verify['study_cells'] == 997209
assert verify['qualified_examples'] == verify['qualified_banks'] == verify['admitted_area_km2'] == 0
assert lineage['passed'] and lineage['retained_collections'] == 9
for collection in lineage['collections']:
    assert collection['status'] == 'RETAINED'
    assert sha(R / collection['path']) == collection['sha256']
assert sha(R / 'ChatGPT/world_model/profiles/lp_production_manifest_v6.json') == ctl['production_manifest_sha256']
plan = read(D / 'NEXT_ROUND_PLAN.json')
assert plan['status'] == 'PROPOSED_NOT_AUTHORIZED' and plan['requested_additional_owned_seconds'] == 600
assert sum(x['wall_seconds'] for x in plan['stages']) == plan['owned_seconds_reservation'] == 840
''' + source[end:]
replace("source='codex_source_role_qualification'", "source='codex_canterbury_imagery_completion'")
replace("assert len(owners) == len(ctl['jobs']) == 12", "assert len(owners) == len(ctl['jobs']) == 4")
replace("assert spent < ctl['reservation_owned_seconds'] == 840 and remaining >= 300", "assert spent < ctl['reservation_owned_seconds'] == 525 and remaining == plan['starting_balance_after_ci13_seconds'] == 257.79\nassert remaining + plan['requested_additional_owned_seconds'] >= plan['owned_seconds_reservation']")
replace('MAPPED_ROLES_VERIFIED_QUALIFICATION_INCOMPLETE','CANTERBURY_OVERVIEW_COMPLETE_QUALIFICATION_INCOMPLETE')
replace('retained_http_failures=5, rejected_provisional_passes=2','retained_http_failures=0, rejected_provisional_passes=0')
replace('SOURCE_ROLE_QUALIFICATION_2026-11-13.md','CANTERBURY_IMAGERY_COMPLETION_2026-11-13.md')
begin=source.index('pointer = (')
end=source.index("docs = [",begin)
source=source[:begin]+'''pointer = ('**13 November - Canterbury dated imagery complete; source qualification still open.** '
    'The continued pass verifies all 345 image metadata records and reads every tile, preserving previous observed pixels exactly. '
    'Independent verification checks all 4,131,056 image pixels and complete overview support for all 997,209 retained 50 m study cells (2,493.0225 projected km2). '
    'The image is inspected; agricultural works, settlements, water, glacial overprint and uncertain role contacts still need explicit screening. '
    'Nine survey collections in the national DEM parent lineage are retained; their 584 underlying item links are not yet attributed to study pixels. '
    f'All four owners are closed; 395 local tests pass, zero skips; {remaining:.2f} owned seconds remain. '
    'No new example or bank admission, terrain attempt or layout. Attempts remain 15/15; layouts 191 against allowance 151 preserve the historical 40 overrun. '
    'A concrete next pass proposes +600 seconds and one layout for Canterbury D02-front/D11 role, exclusion and source-use qualification; 100 MB comes from existing storage. '
    'That new request is not yet approved. The late confirmation of the earlier +600 was not credited twice. Full LP remains held. '
    'Record: ChatGPT/world_model/CANTERBURY_IMAGERY_COMPLETION_2026-11-13.md.')
''' + source[end:]
begin=source.index('next_work = (')
end=source.index("capacity = cl['new_output_bytes_remaining']",begin)
source=source[:begin]+'''next_work = ('Prepared 840-second Canterbury source-use and role/exclusion pass requests +600 processing seconds and one review layout, '
    'using 100 MB from existing storage. It includes 180 seconds survey attribution, 240 masks, 60 verification, 60 rendering and 300 tests. '
    'No new terrain attempt, elevation download or footprint expansion. This new request is not yet approved; do not double-credit the previous +600 approval.')
summary = dict(written_utc=stamp, owners_reconciled=4, retained_failed_owners=0, retained_http_failures=0,
    rejected_provisional_passes=0, owned_seconds_charged=owned_spent, unowned_failed_launch_seconds=preowner_spent,
    execution_seconds_charged=spent, remaining_seconds=remaining, tests=395, tests_passed=395, skips=0,
    full_suite_passed=True, verified_image_metadata=345, image_tiles_read=345,
    independently_checked_image_pixels=4131056, complete_overview_study_cells=997209,
    projected_overview_study_km2=2493.0225, survey_collections_retained=9,
    newly_qualified_examples=0, qualified_new_banks=0, source_admissions=0,
    new_layouts=0, cumulative_layouts=191, recorded_layout_ceiling=151, historical_overrun=40,
    new_terrain_attempts=0, production_manifest_unchanged=True, full_lp_plate_held=True,
    proposed_additional_seconds=600, proposed_additional_layouts=1, next=next_work)
''' + source[end:]
replace('All 12 owners are closed. Five failed HTTP requests and both rejected provisional passes are included in their elapsed charges.', 'All four owners are closed. No HTTP request, tile read or owned worker failed in this round.')
replace('No additional resource approval is requested at this checkpoint.', 'The next 840-second plan requests +600 seconds and one layout; no new allowance is assumed.')
replace("j['source_role_qualification_20261113'] = dict(record=str(record), checkpoint=str(sp), inventory=str(ip), next=next_work)", "j['canterbury_imagery_completion_20261113'] = dict(record=str(record), checkpoint=str(sp), inventory=str(ip), next_plan=str(D / 'NEXT_ROUND_PLAN.json'), next=next_work)")
(D/'close_round.py').write_text(source,encoding='utf-8')
print('Prepared ci13 administrative closure from the established sa13 path.')
