"""Extract the bound original post-growth source without AST traversal.

This source-only fallback prepares code for a future scoped fit. It does not
provide numerical inputs, execute the code, or qualify output equivalence.
The caller must bind the original driver's globals and full fit context.
"""
import hashlib


FIRST = 2869
LAST = 4103
NONLOCAL_LINE = 3626
EXPECTED_SOURCE_SHA256 = '1b227fd700c89356e02fc5d95a6ca95660a26e07dc6455bd37ca264f949b907f'
EXPECTED_ADAPTED_SHA256 = '9bb440d64e4b2441058f738f50ae64bc2e0fa3c19469e2ba4782b0f4255f107d'
EXPECTED_HELPERS_SHA256 = 'adac3ad75cc166164e54967a1422c569e0215022a55e5d839b09a6dba99a2969'
STAGES = (
    ('raw_snapshot', 2869, 2870),
    ('range_envelopes', 2872, 2942),
    ('nearest_range_margins', 2943, 2985),
    ('upland_groups_and_followers', 2986, 3527),
    ('lone_setup_and_deferral', 3528, 3669),
    ('ordinary_hills', 3672, 3685),
    ('plateau_hills', 3689, 3712),
    ('pass_approaches', 3719, 3758),
    ('lone_prominence_and_cones', 3765, 4006),
    ('soft_ceiling_and_held_cells', 4010, 4039),
    ('pass_ramps', 4047, 4076),
    ('guarded_texture', 4077, 4102),
    ('restore_authored_water_and_banks', 4103, 4103),
)
EXPECTED_HELPERS = (
    '_fill_from_edge', '_grid_graph', '_parse_ftp', '_slope_max',
    '_smooth01', 'hh_local_s', 'lone_cap', 'lone_checks', 'lone_ring',
    'pass_ramp_floor', 'pass_route_proof', 'sc_keep_fit', 'sc_lowpass',
    'sc_split_apply', 'sc_tex_fit', 'texture_preserving_fit',
)


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def packet(source, source_plan):
    """Return a compiled, unexecuted copy of the original ordered fit block.

    The plan binds every stage's exact text and the original full source.
    Its helper locations came from the previously verified AST packet; this
    fallback slices those locations without invoking ast.walk or ast.unparse.
    """
    assert source_plan['schema'] == 'carrand-whole-fit-source-plan-v3'
    assert source_plan['passed'] and source_plan['metadata_only']
    binding = source_plan['source_packet']
    assert binding['original_source_text_sha256'] == EXPECTED_SOURCE_SHA256
    source = source.replace('\r\n', '\n').replace('\r', '\n')
    assert digest(source) == EXPECTED_SOURCE_SHA256
    lines = source.splitlines()
    assert len(lines) >= LAST
    stages = binding['stages']
    assert tuple(row['name'] for row in stages) == tuple(row[0] for row in STAGES)
    for row, (_, lo, hi) in zip(stages, STAGES):
        assert FIRST <= lo <= hi <= LAST
        assert digest('\n'.join(lines[lo - 1:hi])) == row['text_sha256']
    assert lines[FIRST - 1].strip().startswith('z_raw = z.copy()')
    assert lines[LAST - 1].strip() == 'z = SARAL.restore(z, saral_controls)'
    assert lines[NONLOCAL_LINE - 1].strip() == 'nonlocal n_sec'
    assert lines[NONLOCAL_LINE - 1].startswith('        ')

    helper_rows = binding['transitive_driver_helpers']
    assert tuple(row['name'] for row in helper_rows) == EXPECTED_HELPERS
    helpers = []
    for row in sorted(helper_rows, key=lambda item: item['start_line']):
        lo, hi = row['start_line'], row['end_line']
        assert 1 <= lo <= hi < FIRST
        assert lines[lo - 1].startswith('def ' + row['name'] + '(')
        helpers.append('\n'.join(lines[lo - 1:hi]))

    block = []
    changes = 0
    for line_no in range(FIRST, LAST + 1):
        line = lines[line_no - 1]
        assert not line.strip() or line.startswith('    ')
        if line_no == NONLOCAL_LINE:
            line = line.replace('nonlocal n_sec', 'global n_sec', 1)
            changes += 1
        block.append(line[4:] if line.strip() else '')
    assert changes == 1
    adapted = '\n'.join(block) + '\n'
    helpers_text = '\n\n'.join(helpers) + '\n'
    assert digest(adapted) == EXPECTED_ADAPTED_SHA256
    assert digest(helpers_text) == EXPECTED_HELPERS_SHA256
    return dict(
        helpers=compile(helpers_text, '<Carrand original driver helpers>', 'exec'),
        body=compile(adapted, '<Carrand original post-growth fit>', 'exec'),
        source_text_sha256=binding['original_source_text_sha256'],
        adapted_text_sha256=EXPECTED_ADAPTED_SHA256,
        helpers_text_sha256=EXPECTED_HELPERS_SHA256,
        original_line_span=(FIRST, LAST),
        scope_change=dict(line=NONLOCAL_LINE, before='nonlocal n_sec',
                          after='global n_sec'),
        numerical_execution_performed=False,
        numerical_equivalence_qualified=False,
    )
