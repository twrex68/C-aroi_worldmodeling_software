"""Fresh-process current-source and owner/edit proof for a general driver tile."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from check_carrand_combined_carry_seams_v1 import Carry, exact
from map_carrand_initial_driver_tiles_v1 import original_make_tiles

SHAPE = (7572, 8192)
EDIT_KEYS = ('pass_released', 'pass_crest', 'pass_held_spur_rim', 'saral_fixed')


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    saved = load_json(bound(cfg['inputs']['tile_context']))
    counted = load_json(bound(cfg['inputs']['owner_census']))
    domain = load_json(bound(cfg['inputs']['final_domain_control']))
    raw = load_json(bound(cfg['inputs']['raw_control']))
    assert all(item['passed'] for item in (saved, counted, domain, raw))
    ti = int(cfg['selection']['tile_id'])
    row = next(item for item in counted['tiles'] if item['tile_id'] == ti)
    box = saved['native_bbox']
    assert box == row['native_bbox'] and saved['group_ids'] == row['group_ids']
    height, width = box[1]-box[0], box[3]-box[2]
    with np.load(bound(saved['payload']), allow_pickle=False) as archive:
        fields = {key: archive[key] for key in archive.files if key not in
                  ('native_bbox', 'final_domain', 'owner_mask', 'prior_raw_support', *EDIT_KEYS)}
        final = archive['final_domain']
        own = archive['owner_mask']
        prior = archive['prior_raw_support']
        edits = {key: archive[key] for key in EDIT_KEYS}
        assert archive['native_bbox'].tolist() == box
    assert len(fields) == 60 and all(field.shape == (height,width) for field in fields.values())
    reader = Carry(cfg)
    source_equal = True
    calls = []
    source=reader.source
    smooth_radius=int(4*(5./source.px)+.5)
    blend_radius=int(4*(12./source.px)+.5)
    donor_bound=10.+np.hypot(smooth_radius*source.dy,smooth_radius*source.dx)
    halo=max(blend_radius,smooth_radius+int(np.ceil(donor_bound/min(source.dy,source.dx)))+2)
    rows=min(height,250000//(width+2*halo)-2*halo)
    assert rows>=1 and (rows+2*halo)*(width+2*halo)<=250000
    for start in range(box[0], box[1], rows):
        stop = min(start+rows, box[1])
        current, counts = reader.query([start,stop,box[2],box[3]])
        calls.append(counts)
        if set(current) != set(fields):
            source_equal = False
            break
        local = np.s_[start-box[0]:stop-box[0],:]
        for key in fields:
            if not exact(fields[key][local],current[key]):
                source_equal = False
                break
        if not source_equal:
            break
    assert source_equal, 'Current carry does not match all 60 saved fields'
    with np.load(bound(domain['payload']), allow_pickle=False) as archive:
        whole_final = archive['final_domain']
        assert np.array_equal(final,whole_final[box[0]:box[1],box[2]:box[3]])
        for key in EDIT_KEYS:
            assert np.array_equal(edits[key],archive[key][box[0]:box[1],box[2]:box[3]])
    make_tiles = original_make_tiles(bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8'))
    labels, owner_of_group, tiles = make_tiles(whole_final,*SHAPE)
    assert tuple(tiles[ti]['bbox']) == tuple(box)
    assert [int(value) for value in tiles[ti]['groups']] == saved['group_ids']
    local_labels = labels[box[0]:box[1],box[2]:box[3]]
    expected_owner = (local_labels>0) & (owner_of_group[local_labels]==ti)
    assert np.array_equal(own,expected_owner)
    with np.load(bound(raw['payload']),allow_pickle=False) as archive:
        sparse = archive['native_index']
    yy,xx=np.mgrid[box[0]:box[1],box[2]:box[3]]
    indices=(yy*SHAPE[1]+xx).ravel()
    pos=np.searchsorted(sparse,indices)
    expected_prior=pos<len(sparse)
    expected_prior[expected_prior]=sparse[pos[expected_prior]]==indices[expected_prior]
    expected_prior=expected_prior.reshape((height,width))
    assert np.array_equal(prior,expected_prior)
    assert not (own & ~final).any()
    assert not (own & edits['saral_fixed']).any()
    assert not (own & fields['driver_protect'] & ~edits['pass_released']).any()
    checks=dict(all_60_current_source_fields_exact=True,final_domain_and_edits_exact=True,
                original_make_tiles_owner_exact=True,prior_support_membership_exact=True,
                protected_owner_only_by_pass_release=True,
                no_fixed_owner=True,owner_counts_exact=True)
    counts=dict(owned_growth=int(own.sum()),owned_missing=int((own & ~prior).sum()),
                owned_inside_prior_support=int((own & prior).sum()),
                owned_protected_pass_released=int((own & fields['driver_protect']).sum()),
                owner_type0=int((own & (fields['upl_type']==0)).sum()),
                owner_type1=int((own & (fields['upl_type']==1)).sum()),
                owner_type2=int((own & (fields['upl_type']==2)).sum()),
                owner_type3=int((own & (fields['upl_type']==3)).sum()))
    for key,value in counts.items():
        assert value == saved['counts'][key],(key,value,saved['counts'][key])
    assert counts['owned_growth']==row['counts']['growth']
    assert counts['owned_missing']==row['counts']['missing']
    control=report.parent/f'CARRAND_GENERAL_OWNER_{ti:04d}_VERIFIED_v2.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],selection=cfg['selection'],
                                native_bbox=box,counts=counts,checks=checks,
                                source_query_count=len(calls),source_query_core_rows=rows,
                                source_query_halo=halo,source_query_context_cell_limit=250000,
                                numerical_preparation_complete=False,raw_growth_complete=False,
                                scope='Independent source, final edits, original owner and prior-support proof; no erosion.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
