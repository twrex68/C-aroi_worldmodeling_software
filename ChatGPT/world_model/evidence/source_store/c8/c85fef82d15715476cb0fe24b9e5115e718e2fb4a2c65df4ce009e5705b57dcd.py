"""Classify every missing growth cell by its exact original driver owner."""
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from map_carrand_initial_driver_tiles_v1 import original_make_tiles

SHAPE=(7572,8192)


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    full=load_json(bound(cfg['inputs']['full_native_control']))
    domain=load_json(bound(cfg['inputs']['final_domain_control']))
    mapping=load_json(bound(cfg['inputs']['final_tile_map']))
    raw=load_json(bound(cfg['inputs']['raw_control']))
    assert all(row['passed'] for row in (full,domain,mapping,raw))
    with np.load(bound(domain['payload']),allow_pickle=False) as saved:
        final=saved['final_domain'].copy()
        pass_masks={key:saved[key].copy() for key in
                    ('pass_released','pass_crest','pass_held_spur_rim','saral_fixed')}
    make_tiles=original_make_tiles(bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8'))
    labels,owner_of_group,tiles=make_tiles(final,*SHAPE)
    assert len(tiles)==153 and int(labels.max())==490
    with np.load(bound(raw['payload']),allow_pickle=False) as saved:
        sparse=saved['native_index']
    support=np.zeros(final.size,bool)
    support[sparse]=True
    support=support.reshape(SHAPE)
    missing=final & ~support
    assert int(missing.sum())==3401922
    N=len(tiles)
    counts={name:np.zeros(N,np.int64) for name in
            ('growth','missing','type0','type1','type2','type3',
             'class4','class5','class6','class11','class12',
             'family3','family5','family18','other_family',
             'pass_released','pass_crest','pass_held_spur_rim','saral_fixed')}

    def tally(name,tile_ids,mask):
        counts[name][:]+=np.bincount(tile_ids[mask],minlength=N)[:N]

    source_cells=0
    for batch in full['groups']:
        control=load_json(bound(batch['producer_control']))
        for tile in control['tiles']:
            y0,y1,x0,x1=tile['bbox']
            sl=np.s_[y0:y1,x0:x1]
            own_label=labels[sl]
            tid=owner_of_group[own_label]
            growth=own_label>0
            miss=missing[sl]
            assert not (miss & ~growth).any()
            with np.load(bound(tile['payload']),allow_pickle=False) as fields:
                assert fields['native_bbox'].tolist()==tile['bbox']
                upl=fields['upl_type'];cls=fields['legacy_cls'];fam=fields['family']
                tally('growth',tid,growth)
                tally('missing',tid,miss)
                for code in range(4):
                    tally('type'+str(code),tid,miss & (upl==code))
                for code in (4,5,6,11,12):
                    tally('class'+str(code),tid,miss & (cls==code))
                for code in (3,5,18):
                    tally('family'+str(code),tid,miss & (fam==code))
                tally('other_family',tid,miss & ~np.isin(fam,(3,5,18)))
                for name in pass_masks:
                    tally(name,tid,miss & pass_masks[name][sl])
            source_cells+=(y1-y0)*(x1-x0)
    assert source_cells==np.prod(SHAPE)
    assert int(counts['growth'].sum())==int(final.sum())==11005281
    assert int(counts['missing'].sum())==int(missing.sum())
    assert sum(counts['type'+str(code)].sum() for code in range(4))==counts['missing'].sum()
    assert sum(counts['family'+str(code)].sum() for code in (3,5,18))+counts['other_family'].sum()==counts['missing'].sum()
    expected={row['tile_id']:row for row in mapping['affected_tile_boxes']}
    affected=np.flatnonzero(counts['missing']>0)
    assert len(affected)==100 and set(affected)==set(expected)
    rows=[]
    for tid in affected:
        item=expected[int(tid)]
        assert item['bbox']==tiles[tid]['bbox']
        row=dict(tile_id=int(tid),native_bbox=item['bbox'],group_ids=item['group_ids'],
                 box_cells=item['box_cells'],
                 counts={name:int(values[tid]) for name,values in counts.items()})
        rows.append(row)
    totals={name:int(values.sum()) for name,values in counts.items()}
    assert totals['missing']==mapping['outside_support_cells']==3401922
    control=report.parent/'CARRAND_OWNED_MISSING_TILES_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],native_shape=list(SHAPE),
                                original_make_tiles_executed=True,complete_native_source_coverage=True,
                                final_growth_cells=totals['growth'],missing_growth_cells=totals['missing'],
                                affected_tiles=len(rows),totals=totals,tiles=rows,
                                numerical_preparation_complete=False,raw_growth_complete=False,
                                scope='Disjoint owner-based operator inventory for all current missing growth cells; planning counts only.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
