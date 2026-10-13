"""Consolidate the physical repair and verified regional preparation milestone."""
import copy
from datetime import datetime,timezone
import json
import re
from prepare_carrand_region143_context_v3 import ROOT,read,ref,save,P,E,T
from prepare_carrand_region143_noise_v2 import NAMES
from record_carrand_time_and_context_progress_v1 import job
from launch_carrand_scoped_worker_v5 import bound


def main():
    stems=['carrand_pocket_support_v1','carrand_pocket_bed_v1','carrand_pocket_bed_verified_v1']
    stems += ['carrand_fit_region_143_context_part_%02d_v3'%i for i in (3,4,5)]
    stems += ['carrand_fit_region_143_context_verified_v1','carrand_fit_region_143_donors_v1','carrand_fit_region_143_donors_verified_v1']
    stems += ['carrand_fit_region_143_noise_'+n+'_v2' for n in NAMES]
    stems += ['carrand_fit_region_143_preparation_part_1_v2','carrand_fit_region_143_preparation_part_2_v2','carrand_fit_region_143_preparation_verified_v2','carrand_fit_region_143_geometry_v1']
    stems += ['carrand_northern_segment_%03d_v2'%i for i in range(26,31)]
    jobs=[job(s) for s in stems]
    assert [s for s,j in zip(stems,jobs) if not j['passed']]==['carrand_fit_region_143_context_verified_v1']
    controls={s:read(j['control']['path']) for s,j in zip(stems,jobs)}
    pocket=controls['carrand_pocket_bed_v1'];pv=controls['carrand_pocket_bed_verified_v1']
    donors=controls['carrand_fit_region_143_donors_v1'];dv=controls['carrand_fit_region_143_donors_verified_v1']
    prep=controls['carrand_fit_region_143_preparation_verified_v2'];geo=controls['carrand_fit_region_143_geometry_v1']
    pres=read(E+'carrand_data_preservation_v40.json');assert pres['passed'] and pres['summary']['asset_count']==1358
    chain=read(E+'carrand_northern_growth_chain_v2/START.json')
    for r in chain['sources']:bound(r)
    assert not (ROOT/E/'carrand_northern_growth_chain_v2/STOPPED.json').exists()
    finding=dict(schema='carrand-region143-preparation-progress-v1',written_utc=datetime.now(timezone.utc).isoformat(),
        previous_goal_turn_classification='progress: corrected catalogue checkpoint discovery, verified 1342 assets, retained the status audit, and resumed the existing controller without restarting growth.',
        jobs=jobs,physical_repair=dict(terrain=ref(P+'carrand_saral_terrain_v17.json'),reader=ref(T+'carrand_saral_terrain_reader_v14.py'),
            control=ref(E+'carrand_pocket_bed_v1.work/CARRAND_POCKET_BED_v1.json'),verification=ref(E+'carrand_pocket_bed_verified_v1.work/CARRAND_POCKET_BED_VERIFIED_v1.json'),
            cells=pocket['pocket_native_yx'],native_depth_m=pocket['native_depth_m'],surface_m=pocket['surface_m'],method=pocket['method'],
            area_km2=pocket['area_km2'],native_quadrature_volume_km3=pocket['native_quadrature_volume_km3'],mean_accounting_change_m=pocket['mean_change_m'],
            existing_named_lake_reader_fields_exact=True,existing_bed_refitted=False,water_footprint_changed=False,migration_guard_relaxed=False,new_geography_approved=False),
        nonlocal_operands=dict(control=ref(E+'carrand_fit_region_143_donors_v1.work/CARRAND_REGION143_NONLOCAL_DONORS_v1.json'),
            verification=ref(E+'carrand_fit_region_143_donors_verified_v1.work/CARRAND_REGION143_NONLOCAL_DONORS_VERIFIED_v1.json'),
            water_queries=donors['water_needed_cells'],water_search_extra_cells=donors['extra_sampled_cells'],water_margin_px=donors['minimum_water_donor_clearance_px'],
            actual_clock_queries=donors['actual_clock_cells'],potential_external_uplands=donors['potential_external_upland_cells'],clock_squared_margin=donors['minimum_actual_clock_squared_separation'],
            irrelevant_unproven_stamps=donors['all_stamp_unproven_cells'],actual_queries_unproven=donors['actual_clock_unproven_cells'],independent_checks=len(dv['checks']),
            original_clock_predicate_preserved=True),
        preparation=dict(control=ref(E+'carrand_fit_region_143_preparation_verified_v2.work/CARRAND_FIT_REGION_PREPARATION_VERIFIED_v2.json'),
            checks=len(prep['checks']),owned_cells=prep['owned_cells'],native_shape=prep['native_shape'],native_cells=prep['source_cells'],
            fixed_water_cells=prep['fixed_water_cells'],movable_floor_cells=prep['movable_floor_cells'],upland_share=prep['upland_share'],
            inherited_steps=prep['inherited_tile_steps'],inherited_upland_scale=prep['inherited_upland_scale'],
            primary_and_secondary=prep['payloads'],six_primary_arrays_exactly_replayed=True,all_five_saddle_fields_retained=True,
            original_noise_arithmetic_unchanged=True,noise_fields=11,full_region_native_preparation_verified=True),
        fine_geometry=dict(control=ref(E+'carrand_fit_region_143_geometry_v1.work/CARRAND_FIT_REGION_GEOMETRY_v1.json'),
            model_shape=geo['model_shape'],model_cells=geo['model_cells'],memory_lower_bound_bytes=geo['inherited_pre_sediment_memory_lower_bound_bytes'],
            uncompressed_checkpoint_bytes=geo['model_checkpoint_float64_uncompressed_bytes'],actual_growth_peak_measured=False),
        next_implementation_constraints=[
            'Fine-start, return-rounding and growth diagnostics must represent zero native floor constraints explicitly (null minima, zero sparse bounds); existing Region 12 helpers call min/max on nonempty arrays.',
            'Fine source ownership must read verified post-saddle saved ownership, not the old pre-saddle regional saved_own. Preserve the saved release, crest, spur, approach and uplift-zone arrays for later fitting.',
            'Use the verified 600-step schedule and coefficient scale 1.0 for this 58.58% upland tile; do not copy the Region 12 300-step/double-coefficient selection.',
            'Fine inputs, original-driver resampling replay, first actual growth step and exact recovery remain before a continuing Region 143 chain.'
        ],
        preservation=dict(catalogue=ref(E+'carrand_data_preservation_v40.json'),**pres['summary'],stable_northern_step=30,stable_region12_steps=2,independent_backup_verified=False),
        audit_discovery_repair=dict(failed=ref(E+'carrand_data_preservation_v38.json'),passed=ref(E+'carrand_data_preservation_v39.json'),source=ref(T+'audit_carrand_preservation_v26.ps1'),
            explanation='Committed step-25 initial checkpoint was outside catalogue v37 and missed by the v1-only filename filter. The original journal binds it; v26 discovers all versions. Existing asset bytes remained unchanged.'),
        controller=dict(pid=28784,start=ref(E+'carrand_northern_growth_chain_v2/START.json'),hold=ref(E+'carrand_northern_growth_chain_v2/HOLD_carrand_region143_donors_v1.json'),
            acknowledgement=ref(E+'carrand_northern_growth_chain_v2/ACK_carrand_region143_donors_v1.json'),next_step=31,cooperative_release_after_delivery=True),
        no_new_native_fault=True,terrain_complete=False,whole_fits_complete=False,hydrology_complete=False)
    finding_path=E+'carrand_region143_preparation_progress_v1.json';save(finding_path,finding)
    oldpath=P+'carrand_system_contract_v89.json';old=read(oldpath);c=copy.deepcopy(old)
    c['supersedes']=ref(oldpath);c['region143_preparation_progress_v90']=ref(finding_path)
    c['previous_terrain_reader_v89']=old['current_terrain_reader'];c['current_terrain_reader']=finding['physical_repair']['terrain']
    c['status']='Carrand six-cell physical carry repaired and independently verified without changing existing lake fields. Region 143 post-saddle native preparation is independently verified with complete nonlocal operands and eleven original noise inputs; actual fine geometry measured. Northern step 30 complete. Fine resampling, remaining regional growth, whole fits, final terrain, review and hydrology remain.'
    c['data_retention']['previous_audit']=old['data_retention']['audit'];c['data_retention']['audit']=finding['preservation']['catalogue']
    c['next_work']=[
        'Continue northern controller v2 after verified step 30 using cooperative HOLD/ACK/RELEASE boundaries and policy v4 / launcher v5 (1800 seconds, four cores, 12 decimal GB, 256 MiB output, serial, one attempt, no retry). Region 143 native preparation is complete: build exact fine inputs on its 2330x2134 model grid, handle zero native floor constraints explicitly, carry post-saddle ownership, verify original driver resampling, then measure actual growth and checkpoint recovery. Its original schedule is 600 steps with coefficient scale 1. Region 12 remains at step 2/300; Region 121 and other complete fitting dependencies remain.',
        'Use current physical reader v14 / terrain manifest v17 for the six-cell Carrand carry completion; existing northern and Region 12 saved domains are disjoint and remain exact. Do not overwrite or renormalize approved named-lake beds. Preserve the strict water-identity guard.',
        'Use C29/glacial15 with the exact complete receiving pack and source seal contract. Supply complete per-feature terrain context for capping and monotonicity before windowed carving; never clamp missing control points to a crop edge or reset upstream bed context. Preserve all 3941 feature identities and 26 exact seal cells.',
        'Complete remaining regional growth and whole fits, source lake-ID migration, accepted valley grading, and dry-shore constraints through full glacial/seam/interior/integrity stages. Verify final terrain joins, fine islands, separate water/bed identities and full-chain recovery.',
        'Finish subcell estuary/coastal interfaces, tailwater, current catchments, compatible forcing and independent lake/system ledgers; then representative other-plate checks and final author visual review.',
        'Catalogue v40 verifies all 1358 assets / 6866064049 bytes through northern step 30, Region 12 step 2 and Region 143 native preparation/geometry. Retain every attempt and later output. Prior native-fault causes and independent backup remain unverified; stop and preserve on a new native fault. No runtime changes or automatic retries.'
    ]
    save(P+'carrand_system_contract_v90.json',c)
    status=('**Current Saral integration:** [Contract v90](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v90.json>) '
        'binds the independently verified six-cell Carrand physical repair and Region 143 native preparation. All existing lake fields remain exact; water and upland-clock dependencies are closed. '
        f'Region 143 has {prep["owned_cells"]:,} movable native cells, eleven original noise fields, {len(prep["checks"])} passing preparation checks and measured 2,330 x 2,134 fine geometry. '
        'Its inherited run requires 600 steps. Northern step 30 and Region 12 step 2 are preserved in catalogue v40. Fine resampling, remaining growth, whole fits, final terrain, review and hydrology remain.')
    for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
        path=ROOT/'ChatGPT/world_model'/name
        with path.open('r',encoding='utf-8',newline='') as f:text=f.read()
        text,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',status,text);assert n==1
        text=re.sub(r'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)',
            '[integrity catalogue v40](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v40.json>)',text)
        if name=='HANDOFF_CARRAND_PILOT.md':
            runtime=('**Runtime follow-up:** Contract v90 / SI-223-227. Northern controller v2 PID 28784 (start 2026-10-13T02:00:09.0507367Z) completed step 30; cooperative hold carrand_region143_donors_v1 releases for step 31 after delivery. '
                'Inspect the actual live process and newest chain result before acting; never restart on a stale observation. Old controller 51192 is retired. Use HOLD/ACK/RELEASE boundary records, not worker suspension. '
                'Policy v4 / launcher v5: 1,800 seconds, four cores, 12 decimal GB, 256 MiB, serial, one attempt, no automatic retry. '
                'Region 143 native preparation and geometry are verified; fine inputs must carry post-saddle ownership and handle zero native floor constraints without empty reductions. Its original schedule is 600 steps. '
                'Catalogue v40 covers through northern step 30 and all current completed/failed arrays. Current reader v14 / manifest v17 repairs the six assigned Carrand pocket cells; old checkpoints remain exact and disjoint.')
            text,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',runtime,text);assert n==1
        with path.open('w',encoding='utf-8',newline='') as f:f.write(text)
    audit=f'''

## SI-224: six-cell repair preserved without refitting approved beds

SI-223's harmonic completion preserves all existing reader fields at 1,296,128 named-lake native centres and every tested existing subcell. It adds physical support only for the six already-assigned Carrand cells, an existing-water footprint of {pocket['area_km2']:.9f} km2. New native-centre depths are {pocket['native_depth_m']}; the individual surface remains {pocket['surface_m']:.13f} m. Native quadrature adds {pocket['native_quadrature_volume_km3']:.12f} km3 to accounting; including those cells changes the expanded native mean by {pocket['mean_change_m']:.12f} m. Original accepted beds are not renormalized. Subcell volume is a separate quantity. No new geography or author depth choice is claimed. Terrain reader v14 / manifest v17 is the current physical carry; previous manifests remain.

## SI-225: both nonlocal dependencies independently closed

The original combined context verifier's failed geometry payload is retained. Water-only support expands by 3,638,016 explicitly sampled current-physical cells. All 3,582 actual fjord pre-raise/background-halo queries have certified nearest water, with 296.850678 pixels minimum clearance to omitted edges. Source terrain was not re-exported. For clocks, the original component-touch predicate selects 107,591 core cells; all current donors lie strictly closer than any of 6,455,894 possible positive-upland cells outside the context. The minimum integer squared-distance margin is 8,810. The 759 still-uncertified cells under the earlier all-stamps test do not use the inherited upland clock.

A separate verifier uses whole-sheet EDT for the outside-upland superset, whole-sheet stamp components plus possible outside touches, differently batched physical-water replay, and a KD-tree for water distances. All ten checks pass. This proves the actual original dependency set without weakening the strict identity guard or assuming arbitrary outside elevations.

## SI-226: actual Region 143 native preparation and geometry verified

Eleven original full-LP noise operands are saved with global float32 moments and raw values. The eight previously measured fields match original full-sheet hashes/moments. The three family-K operands at 16/8/4 km remain unclipped individually; the original driver combines them before clipping. The new adapter keeps the original normalization arithmetic, applies the verified saved saddle fields and retains post-saddle domain membership.

Both preparation halves passed, with exact six-primary-array replay. Independent verification passes {len(prep['checks'])} checks and retains all five saddle fields, post-saddle domain, original ownership and fixed water. The tile has {prep['source_cells']:,} native cells, {prep['owned_cells']:,} owned cells, {prep['fixed_water_cells']:,} fixed water cells and zero movable native-floor constraints. Its upland share is {prep['upland_share']:.12f}, so the inherited schedule is 600 steps and coefficient scale 1. Geometry is independently byte-replayed: the fine grid is 2,330 x 2,134 = 4,972,220 cells; its allocation lower bound is 1,167,844,304 bytes and a float64 state is 39,777,760 bytes. These are not measured solver peaks.

Next, adapt the fine-input helpers' empty floor reductions and preserve actual post-saddle ownership (the pre-saddle source reader's saved_own is no longer authoritative). Then prove original fine resampling, actual growth and checkpoint recovery. No Region 143 erosion step has run, and no whole fitting or final terrain is claimed.

## SI-227: preservation, continuation and audit boundaries

The preceding status turn made concrete progress by fixing catalogue discovery, verifying saved data and resuming the existing northern controller. This turn completed donor closure, original noise preparation, actual native preparation and geometry. Northern step 30 passed before its acknowledged cooperative hold. All jobs remained serial and terminal; no new native fault occurred.

Catalogue v40 verifies 1,358 assets / 6,866,064,049 bytes: all 1,342 prior assets plus 16 new saved payloads/checkpoints, comprising 1,115 array containers, 177 checkpoint blobs and 66 images. Earlier failed context and catalogue attempts remain retained. Sources/configurations and receipts are preserved in Git; numerical assets remain managed outside Git. This is not independent backup. Contract v90 changes only current status, reader, retention and continuation pointers; all prior author geography and resource decisions remain intact. Release the existing controller for step 31 after the stable delivery; continue fine preparation without another author prompt.
'''
    with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a',encoding='utf-8',newline='') as f:f.write(audit)
    with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a',encoding='utf-8',newline='') as f:f.write('\n\n## 12 October: Region 143 native preparation verified\n\nContract v90 / SI-223-227 binds the pocket repair, full nonlocal dependency proof, eleven saved original noise inputs, native preparation and actual fine geometry. Policy v4 remains unchanged. Northern controller v2 is held after step 30 only for the stable delivery, then resumes through its exact RELEASE record. No worker was interrupted. Region 143 needs fine-input null-floor handling and post-saddle ownership before actual 600-step growth. Catalogue v40 preserves 1,358 assets including all failed attempts.\n')
    print(json.dumps(dict(passed=True,contract='v90',jobs=len(jobs),preparation_checks=len(prep['checks']),assets=1358)))


if __name__=='__main__':main()
