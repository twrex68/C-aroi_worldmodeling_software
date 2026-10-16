"""Bind original post-growth source and saved operands while erosion continues."""
import datetime
import json
from carrand_original_postgrowth_v1 import packet
from plan_carrand_native_assembly_v1 import ROOT, E, ref, read
from carrand_durable_metadata_v1 import save

T = 'ChatGPT/model_update_review_20261009/tools/'
DRIVER = 'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'


def candidate(name, leaf):
    value = ref(E+name+'.work/'+leaf+'.json')
    data = read(value)
    assert data['passed']
    return value, data


def build():
    driver = ref(DRIVER)
    _, source = packet((ROOT/DRIVER).read_text(encoding='utf-8'))
    inputs = dict(driver=driver, adapter=ref(T+'carrand_original_postgrowth_v1.py'),
                  assembly_plan=ref(E+'carrand_native_assembly_plan_v1.json'))
    operands = {}
    specs = (
        ('followers', 'carrand_fit_followers_v2', 'CARRAND_FIT_FOLLOWERS_v2'),
        ('followers_verified', 'carrand_fit_followers_verified_v2', 'CARRAND_FIT_FOLLOWERS_VERIFIED_v2'),
        ('spread', 'carrand_expanded_spread_v1', 'CARRAND_EXPANDED_SPREAD_v1'),
        ('spread_verified', 'carrand_expanded_spread_verified_v1', 'CARRAND_EXPANDED_SPREAD_VERIFIED_v1'),
        ('postfit_inventory', 'carrand_postfit_context_v5', 'CARRAND_POSTFIT_CONTEXT_v1'),
        ('texture_closed', 'carrand_texture_dependencies_closed_v1', 'CARRAND_TEXTURE_DEPENDENCIES_CLOSED_v1'),
        ('texture_preparations_verified', 'carrand_texture_preparation_verified_v2', 'CARRAND_TEXTURE_PREPARATION_VERIFIED_v1'),
    )
    for key, name, leaf in specs:
        inputs[key], operands[key] = candidate(name, leaf)
    f = operands['followers']; s = operands['spread']; setup = f['setup']
    assert f['inputs']['driver'] == driver and s['inputs']['driver'] == driver
    assert operands['followers_verified']['inputs']['candidate'] == inputs['followers']
    assert operands['spread_verified']['inputs']['candidate'] == inputs['spread']
    assert f['expanded_core_cells'] == s['prepared_fit_cells'] == 5300166
    assert len(f['expanded_core_groups']) == len(s['windows']) == 55
    assert setup['hill_groups_in_selected_core'] == [40004, 40005]
    assert setup['hill_headroom']['sloc'] == 30 and setup['no_selected_type4_canyon_cells']
    assert setup['small_cell_case'] is None and setup['fjord_detail'] is None
    assert setup['ftp_guard'] and setup['fit_texture_preserve'] == dict(env=10.0, types=[1, 2])
    assert all(setup['flags'].values())
    assembly = read(inputs['assembly_plan'])
    assert not assembly['assembly_admissible'] and assembly['missing_native_return_regions'] == [4,12,121,143]
    stage_notes = {
        'raw_snapshot': 'Keep original float32 native raw heights independently; fits use float64 zz.',
        'range_envelopes': 'Complete global class-4 connected components, prepared start and ceilings; whole-component p99.',
        'nearest_range_margins': 'Saved full-native unweighted nearest-range identities; pass exclusions and approach weights.',
        'upland_groups_and_followers': 'All55 groups, original15-km spread, complete30-km global block fitting for hill groups40004/40005, island stamp caps, then10-km changes on followers.',
        'lone_setup_and_deferral': 'Original global lone IDs and order; complete fitted rings, native metric adapter and source targets.',
        'ordinary_hills': 'Complete original nontransient hill components, record and grown p99, original relief clip.',
        'plateau_hills': 'Complete plateau-hill components; per-cell original base plus the preceding follower change.',
        'pass_approaches': 'Original entire pass records, nearest-side indices, crest and spur constraints.',
        'lone_prominence_and_cones': 'Preserve global component order, lowering, cone skirts, fill, exclusions, and second-pass checks; independent windows cannot imply equivalence.',
        'soft_ceiling_and_held_cells': 'Original knees and updated ceilings, float32 conversion, held-cell restoration and floor order.',
        'pass_ramps': 'Original route proof and conditional raise, with ceiling updates kept for later texture.',
        'guarded_texture': 'Original10-km envelope and12-km amplitude filters with composed finite support; both raw and fully fitted context, global masks and ceilings.',
        'restore_authored_water_and_banks': 'Actual SARAL.restore at the original position; prove approved separate waters, islands, dry banks and shore floors on final values.',
    }
    for stage in source['stages']:
        stage['required_context'] = stage_notes[stage['name']]
    return dict(schema='carrand-whole-fit-source-plan-v1', passed=True, metadata_only=True,
        written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), inputs=inputs,
        source_packet=source,
        bound_operand_summary=dict(core_groups=55, core_cells=f['expanded_core_cells'],
            follower_cells=f['follower_cells'], plateau_hill_cells=f['plateau_hill_cells'],
            spread_radius_pixels=s['kernel_radius_pixels'], follower_radius_pixels=f['kernel_radius_pixels'],
            hill_headroom=setup['hill_headroom'], hill_groups=setup['hill_groups_in_selected_core'],
            selected_type_counts=setup['selected_type_counts'], flags=setup['flags'],
            texture=setup['fit_texture_preserve'], ftp_guard=setup['ftp_guard'],
            inherited_worker_count_not_execution_authority=True),
        missing_terminal_regions=assembly['missing_native_return_regions'],
        numerical_execution_admissible=False, whole_fits_complete=False,
        pending_gates=[
            'Four terminal raw schedules and independent native returns, then complete126-region ownership assembly and independent proof.',
            'Assemble actual prepared fields and held context at original coordinates; verify masks, caps, complete component identities, pass records and overlap equality.',
            'Run bounded numerical equivalence of the scope adapter against the untouched original enclosing-function form; the static AST check alone is not numerical qualification.',
            'Prove bounded execution of whole-group and spatial operators using original global origin, boundaries, dtype sequence and ordering; do not replace full reductions with tile statistics.',
            'Measure real peak memory/time/output under policyv4; stage or crop only with an exact-context proof if the complete source sequence exceeds limits.',
            'Run actual whole fitting and independent final gates, preserving each input/output and diagnostic before later terrain consumers.',
        ],
        execution_policy='Serial bounded policyv4: maximum4 affinity slots,12,000,000,000bytes memory,1800seconds per job,268435456bytes output. No auxiliary numerical run during live erosion.',
        scope='Original source extraction and verified-operand binding only. It creates no fitted terrain, does not qualify a full-native invocation, and does not alter the running driver, controller or author geography.')


if __name__ == '__main__':
    result = build()
    path = E+'carrand_whole_fit_source_plan_v1.json'
    save(path, result)
    print(json.dumps(dict(path=path, stages=len(result['source_packet']['stages']),
                         original_statements=result['source_packet']['original_statements'],
                         numerical_execution_admissible=False, operands=result['bound_operand_summary'])))
