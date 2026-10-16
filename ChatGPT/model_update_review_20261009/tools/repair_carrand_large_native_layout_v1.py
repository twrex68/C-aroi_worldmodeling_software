"""Retain v1 and admit only explicitly proven legacy source layouts in v2."""
from prepare_carrand_region143_context_v3 import ROOT, T, E, read, ref
from carrand_durable_metadata_v1 import save


def change(text, before, after, count=1):
    assert text.count(before) == count, (before, text.count(before))
    return text.replace(before, after)


producer = (ROOT/(T+'return_carrand_large_region_v1.py')).read_text(encoding='utf-8')
producer = change(producer,
    "    source_key = 'source' if region == 4 else 'regional_source'\n    assert growth['inputs'][source_key] == cfg['inputs']['regional_source']\n    assert prep['inputs'][source_key] == cfg['inputs']['regional_source']",
    "    source_key = 'source' if region == 4 else 'regional_source'\n    growth_source = growth['inputs'].get('regional_source', growth['inputs'].get('source'))\n    assert growth_source == cfg['inputs']['regional_source']\n    assert prep['inputs'][source_key] == cfg['inputs']['regional_source']")
producer = change(producer,
    "        assert growth['inputs']['preparation'] == cfg['inputs']['preparation']",
    """        if 'preparation' in growth['inputs']:
            assert growth['inputs']['preparation'] == cfg['inputs']['preparation']
        else:
            assert region == 12
            growth_profile = load_json(bound(cfg['inputs']['growth_profile']))
            assert any(r['stage'] == 'driver_preparation' and r['control'] == cfg['inputs']['preparation']
                for r in growth_profile['execution']['prerequisites'])""")
producer = change(producer, "    if region == 4:\n        raw = assemble", "    bank_schema = 'northern_tiled_fixed_controls' if region == 4 else 'explicit_inner_bank_fields'\n    absence_tiles = 0\n    if region == 4:\n        raw = assemble")
producer = change(producer,
    """        src = source_fields(cfg, prep, ('z_start', 'wet', 'island', 'saral_native_inner_bank',
            'saral_native_land_target_m', 'carrand_minimum_land_height_m'))
        src['banks'] = src.pop('saral_native_inner_bank')
        src['bank_targets'] = src.pop('saral_native_land_target_m')""",
    """        source_doc = load_json(bound(cfg['inputs']['regional_source']))
        with np.load(bound(source_doc['payload']), allow_pickle=False) as archive:
            present = [k in archive.files for k in ('saral_native_inner_bank', 'saral_native_land_target_m')]
        assert present[0] == present[1], 'Partial bank schema is invalid'
        if present[0]:
            src = source_fields(cfg, prep, ('z_start', 'wet', 'island', 'saral_native_inner_bank',
                'saral_native_land_target_m', 'carrand_minimum_land_height_m'))
            src['banks'] = src.pop('saral_native_inner_bank')
            src['bank_targets'] = src.pop('saral_native_land_target_m')
        else:
            assert region in (12, 143) and source_doc['passed'] and all(source_doc['checks'].values())
            assert source_doc['checks']['complete_source_buffer_covered'] and source_doc['checks']['all_scheduled_tiles_once']
            tiles = source_doc['source_tiles']
            assert tiles and all(source_doc['checks'][r['id']+'_no_unintegrated_land_controls'] for r in tiles)
            src = source_fields(cfg, prep, ('z_start', 'wet', 'island', 'fixed', 'carrand_minimum_land_height_m'))
            assert np.array_equal(src.pop('fixed'), src['wet'] | src['island'])
            src['banks'] = np.zeros_like(src['wet'])
            src['bank_targets'] = src['z_start']
            bank_schema = 'legacy_absence_proven_by_every_physical_source_tile'
            absence_tiles = len(tiles)""")
producer = change(producer, "        completed_steps=done, inherited_total_steps=total, raw_native_return_complete=terminal and all(checks.values()),", "        bank_source_schema=bank_schema, bank_absence_physical_source_tiles=absence_tiles,\n        completed_steps=done, inherited_total_steps=total, raw_native_return_complete=terminal and all(checks.values()),")

verifier = (ROOT/(T+'verify_carrand_large_native_return_v1.py')).read_text(encoding='utf-8')
verifier = change(verifier, "    if region == 4:\n        assert b == source['native_bbox']", "    bank_schema = 'northern_tiled_fixed_controls' if region == 4 else 'explicit_inner_bank_fields'\n    absence_tiles = 0\n    if region == 4:\n        assert b == source['native_bbox']")
verifier = change(verifier,
    """            water, island, banks = f['wet'][sl], f['island'][sl], f['saral_native_inner_bank'][sl]
            bank_targets = f['saral_native_land_target_m'][sl]""",
    """            water, island = f['wet'][sl], f['island'][sl]
            if 'saral_native_inner_bank' in f.files:
                banks = f['saral_native_inner_bank'][sl]
                bank_targets = f['saral_native_land_target_m'][sl]
            else:
                assert region in (12, 143) and 'saral_native_land_target_m' not in f.files
                assert source['passed'] and source['checks']['complete_source_buffer_covered'] and source['checks']['all_scheduled_tiles_once']
                assert source['source_tiles'] and all(source['checks'][r['id']+'_no_unintegrated_land_controls'] for r in source['source_tiles'])
                assert np.array_equal(f['fixed'][sl], water | island)
                banks = np.zeros_like(water)
                bank_targets = target
                bank_schema = 'legacy_absence_proven_by_every_physical_source_tile'
                absence_tiles = len(source['source_tiles'])""")
verifier = change(verifier, "        completed_steps=done, inherited_total_steps=total)", "        bank_source_schema=bank_schema, bank_absence_physical_source_tiles=absence_tiles,\n        completed_steps=done, inherited_total_steps=total)")

builder = (ROOT/(T+'prepare_carrand_large_native_return_v1.py')).read_text(encoding='utf-8')
builder = change(builder,
    "        assert growth['initial_region'] == a.region and growth['inputs']['preparation'] == prep_ref\n    source_key = 'source' if a.region == 4 else 'regional_source'\n    assert prep['inputs'][source_key] == growth['inputs'][source_key]",
    """        assert growth['initial_region'] == a.region
        if 'preparation' in growth['inputs']:
            assert growth['inputs']['preparation'] == prep_ref
        else:
            assert a.region == 12
            old_profile = read(P+a.growth_stem+'.json')
            assert any(r['stage'] == 'driver_preparation' and r['control'] == prep_ref for r in old_profile['execution']['prerequisites'])
    source_key = 'source' if a.region == 4 else 'regional_source'
    source_ref = growth['inputs'].get('regional_source', growth['inputs'].get('source'))
    assert prep['inputs'][source_key] == source_ref
    growth_profile_ref = ref(P+a.growth_stem+'.json')
    assert any(r['path'].replace('\\\\', '/') == growth_profile_ref['path'] and r['sha256'] == growth_profile_ref['sha256']
        for r in receipt['identities'])""")
builder = change(builder, "regional_source=growth['inputs'][source_key], driver=growth['inputs']['driver'],", "regional_source=source_ref, driver=growth['inputs']['driver'], growth_profile=growth_profile_ref,")
builder = builder.replace('return_carrand_large_region_v1', 'return_carrand_large_region_v2')
builder = builder.replace('verify_carrand_large_native_return_v1', 'verify_carrand_large_native_return_v2')
builder = builder.replace('prepare_carrand_large_native_return_v1', 'prepare_carrand_large_native_return_v2')
builder = change(builder, "'carrand_native_return_v1', 'carrand_controller_identity_v2', 'carrand_process_identity_v2'):", "'carrand_native_return_v1', 'carrand_controller_identity_v2', 'carrand_process_identity_v2',\n        'return_carrand_large_region_v1', 'verify_carrand_large_native_return_v1',\n        'prepare_carrand_large_native_return_v1', 'repair_carrand_large_native_layout_v1'):")

outputs = []
for name, text in (('return_carrand_large_region_v2.py', producer),
    ('verify_carrand_large_native_return_v2.py', verifier), ('prepare_carrand_large_native_return_v2.py', builder)):
    compile(text, name, 'exec')
    path = T+name
    with (ROOT/path).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text)
    outputs.append(ref(path))
save(E+'carrand_large_native_layout_fix_v1.json', dict(passed=True,
    failed_receipt=ref(E+'carrand_region143_native_return_qualification_v1.json'),
    failure=ref(E+'carrand_region143_native_return_qualification_v1.work/worker.json'),
    layout_diagnostic=ref(E+'carrand_large_native_layout_diagnostic_v1.json'), sources=outputs,
    reason='Region143 uses the preserved pre-bank-schema source; Region12 also has an older growth input binding. V2 accepts missing bank fields only for12/143 with every physical source tile proving no unintegrated land controls and actual fixed mask equal to water|island. Region12 preparation is bound through its original receipt-pinned growth profile prerequisite. No field is guessed merely from absence.',
    numerical_return_arithmetic_changed=False, growth_inputs_changed=False, original_attempt_retained=True))
print([r['path'] for r in outputs])
