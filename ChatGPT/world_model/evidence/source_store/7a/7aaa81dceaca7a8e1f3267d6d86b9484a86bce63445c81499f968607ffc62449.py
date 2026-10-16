"""Prepare a new all-owner inventory; preserve every earlier source and result."""
from pathlib import Path
from prepare_carrand_region143_context_v3 import ROOT, T


def replace_once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def write_new(name, text):
    with (ROOT / T / name).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text)


producer = (ROOT / T / 'survey_carrand_postfit_context_v5.py').read_text(encoding='utf-8')
producer = producer.replace('all67_preparations_accounted=len(region_rows)==67',
                            'all126_preparations_accounted=len(region_rows)==126')
producer = producer.replace('Reads all67 original prepared sources and masks.',
                            'Reads all126 original prepared sources and masks.')
producer = replace_once(producer,
    "with np.load(bound(followers['payload']),allow_pickle=False) as f:assert np.array_equal(np.flatnonzero(follows),f['native_index'])",
    """with np.load(bound(followers['payload']),allow_pickle=False) as f:
        prior_followers=f['native_index']
        assert follows.ravel()[prior_followers].all()
    extra_followers=np.setdiff1d(np.flatnonzero(follows),prior_followers,assume_unique=True)
    arrays['additional_follower_native_index']=extra_followers
    previous=load_json(bound(cfg['inputs']['previous_inventory']))
    with np.load(bound(previous['payload']),allow_pickle=False) as f:
        oldowners=f['owners']; oldown=oldowners>0
        assert np.array_equal(owners[oldown],oldowners[oldown])
        for kind in component_sets:
            assert np.array_equal(arrays[kind+'_labels'],f[kind+'_labels'])
            assert set(r['component'] for r in previous['components'][kind]['records']) <= set(r['component'] for r in component_sets[kind]['records'])
        oldmargin=f['margin_native_index'];positions=np.searchsorted(arrays['margin_native_index'],oldmargin)
        assert np.array_equal(arrays['margin_native_index'][positions],oldmargin)
        assert np.array_equal(arrays['margin_nearest_range_native_index'][positions],f['margin_nearest_range_native_index'])
    with np.load(bound(cfg['inputs']['owned_columns_payload']),allow_pickle=False) as f:
        ids=np.flatnonzero(own)
        assert np.array_equal(ids,f['native_index'])
        assert np.array_equal(owners.ravel()[ids],f['initial_growth_region'])
        assert np.array_equal(cls.ravel()[ids],f['source_class'])
        assert np.array_equal(typ.ravel()[ids],f['source_upland_type'])
        assert np.array_equal(group.ravel()[ids],f['source_upland_group'])""")
producer = producer.replace('saved_follower_membership_exact=True,',
                            'prior_followers_retained=True,all_owned_column_identities_exact=True,prior_global_component_ids_retained=True,')
producer = replace_once(producer, 'actual_complete_postfit_support=False,whole_fits_complete=False,',
    'additional_follower_cells=len(extra_followers),actual_complete_postfit_support=False,whole_fits_complete=False,')
write_new('survey_carrand_postfit_context_v6.py', producer)

verifier = (ROOT / T / 'verify_carrand_postfit_context_v5.py').read_text(encoding='utf-8')
verifier = replace_once(verifier,
    "assert np.array_equal(np.flatnonzero(follow),f['native_index'])",
    """original_followers=f['native_index']
        assert follow.ravel()[original_followers].all()
    extra_followers=np.setdiff1d(np.flatnonzero(follow),original_followers,assume_unique=True)
    assert np.array_equal(extra_followers,saved['additional_follower_native_index'])
    assert len(extra_followers)==candidate['additional_follower_cells']
    previous=load_json(bound(cfg['inputs']['previous_inventory']))
    with np.load(bound(previous['payload']),allow_pickle=False) as f:
        original_owners=f['owners'];original_mask=original_owners>0
        assert np.array_equal(owners[original_mask],original_owners[original_mask])
        for kind in candidate['components']:
            assert np.array_equal(saved[kind+'_labels'],f[kind+'_labels'])
            assert set(r['component'] for r in previous['components'][kind]['records']) <= set(r['component'] for r in candidate['components'][kind]['records'])
        original_ids=f['margin_native_index']
        positions=np.searchsorted(saved['margin_native_index'],original_ids)
        assert np.array_equal(saved['margin_native_index'][positions],original_ids)
        assert np.array_equal(saved['margin_nearest_range_native_index'][positions],f['margin_nearest_range_native_index'])
    with np.load(bound(cfg['inputs']['owned_columns_payload']),allow_pickle=False) as f:
        assert np.array_equal(f['native_index'],np.flatnonzero(owners))
        assert np.array_equal(f['initial_growth_region'],owners.ravel()[f['native_index']])
        for key,full in (('source_class',cls),('source_upland_type',typ),('source_upland_group',groups)):
            assert np.array_equal(f[key],full.ravel()[f['native_index']])""")
verifier = verifier.replace('all67_owned_preparations_exact=True,',
    'all126_owned_preparations_exact=len(membership[\'regions\'])==126,all_owned_column_identities_exact=True,prior_global_component_ids_retained=True,prior_followers_retained=True,')
verifier = replace_once(verifier, 'actual_complete_postfit_support=False,whole_fits_complete=False,',
    'additional_follower_cells=len(extra_followers),actual_complete_postfit_support=False,whole_fits_complete=False,')
write_new('verify_carrand_postfit_context_v6.py', verifier)
print('Wrote new producer/verifier sources; no arrays opened and no numerical job run.')
