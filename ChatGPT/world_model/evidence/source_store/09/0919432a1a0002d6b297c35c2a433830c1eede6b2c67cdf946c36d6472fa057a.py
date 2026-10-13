"""Assemble complete context while retaining explicit native-bank routing."""
import numpy as np
from carrand_bounded_job_v1 import load_json
from launch_carrand_scoped_worker_v5 import bound
from inspect_carrand_driver_preparation_v3 import KEYS

LAND_KEYS = ('saral_native_bank_active', 'saral_native_valley_active', 'saral_native_land_target_m',
             'saral_native_land_shift_m', 'saral_native_inner_bank')
ROUTING_KEYS = ('driver_protect', 'driver_outlets', 'effective_water')


def context(cfg):
    source = load_json(bound(cfg['inputs']['regional_source']))
    verified = load_json(bound(cfg['inputs']['complete_sources']))
    plan = load_json(bound(cfg['inputs']['plan']))
    assert source['passed'] and verified['passed'] and plan['passed']
    assert any(r['control']==cfg['inputs']['regional_source'] for r in verified['regions'])
    assert source['initial_region'] == plan['initial_region']
    b = source['native_bbox']; cb = plan['proposed_context_bbox']; tile = plan['native_bbox']
    shape = (cb[1]-cb[0], cb[3]-cb[2])
    source_slice = (slice(b[0]-cb[0], b[1]-cb[0]), slice(b[2]-cb[2], b[3]-cb[2]))
    core = (slice(tile[0]-cb[0], tile[1]-cb[0]), slice(tile[2]-cb[2], tile[3]-cb[2]))
    with np.load(bound(source['payload']), allow_pickle=False) as f:
        fields = {k: np.empty(shape, f[k].dtype) for k in KEYS+LAND_KEYS+ROUTING_KEYS}
        for k in fields:
            fields[k][source_slice] = f[k]
        for k in ('saved_own', 'fixed', 'wet', 'island'):
            fields[k] = np.zeros(shape, bool); fields[k][source_slice] = f[k]
    seen = np.zeros(shape, bool); seen[source_slice] = True; records = []
    names = dict(fixed='saral_design_fixed', wet='carrand_selected_water',
                 island='carrand_island_active', effective_water='carrand_effective_water')
    for pair in cfg['parts']:
        receipt = load_json(bound(pair['receipt'])); doc = load_json(bound(pair['control']))
        assert receipt['passed'] and receipt['accounting']['active_processes'] == 0
        assert receipt['result']['control'] == pair['control'] and doc['passed']
        assert doc['inputs']['plan'] == cfg['inputs']['context_schedule']
        for row in doc['tiles']:
            if row['initial_region']!=source['initial_region']:continue
            bb = row['bbox']; sl = (slice(bb[0]-cb[0], bb[1]-cb[0]), slice(bb[2]-cb[2], bb[3]-cb[2]))
            assert cb[0] <= bb[0] < bb[1] <= cb[1] and cb[2] <= bb[2] < bb[3] <= cb[3]
            assert not seen[sl].any(); seen[sl] = True
            with np.load(bound(row['payload']), allow_pickle=False) as f:
                assert list(f['native_bbox']) == bb
                for k in fields:
                    if k == 'saved_own':
                        continue
                    v = f[names.get(k, k)]
                    assert v.shape == (bb[1]-bb[0], bb[3]-bb[2]) and v.dtype == fields[k].dtype, k
                    fields[k][sl] = v
            records.append(row)
    assert seen.all() and sum(r['cells'] for r in records) == plan['missing_context_cells']
    bank = fields['saral_native_inner_bank']
    assert np.array_equal(fields['fixed'], fields['wet'] | fields['island'] | bank)
    assert fields['driver_protect'][bank].all()
    assert not (fields['driver_outlets'][bank].any() or fields['effective_water'][bank].any())
    assert not (fields['saved_own'] & fields['fixed']).any()
    assert not plan['held_pass_overlaps']
    fields['post_saddle_domain']=~fields['driver_protect']&(fields['u_shape']>0)&(np.isin(fields['cls'],(4,5,6,11))|fields['lem_extra'])
    return fields, cb, core, records
