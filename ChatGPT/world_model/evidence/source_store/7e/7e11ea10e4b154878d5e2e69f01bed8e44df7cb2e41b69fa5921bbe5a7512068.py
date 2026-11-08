"""Conservatively screen original type-3 owners for the proven generic path."""
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

SHAPE=(7572,8192)
FIELDS=('upl_type','upl_group','family','legacy_cls','saral_design_fixed',
        'driver_protect','canyon_trunk','carrand_selected_water')


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    full=load_json(bound(cfg['inputs']['full_native_control']))
    mapping=load_json(bound(cfg['inputs']['final_tile_map']))
    domain=load_json(bound(cfg['inputs']['final_domain_control']))
    raw=load_json(bound(cfg['inputs']['raw_control']))
    census=load_json(bound(cfg['inputs']['owner_census']))
    uplands=load_json(bound(cfg['inputs']['global_groups']))
    assert all(r['passed'] for r in (full,mapping,domain,raw,census,uplands))
    with np.load(bound(domain['payload']),allow_pickle=False) as f:
        final=f['final_domain'].copy()
        pass_masks={key:f[key].copy() for key in
                    ('pass_released','pass_crest','pass_held_spur_rim','saral_fixed')}
    with np.load(bound(raw['payload']),allow_pickle=False) as f:
        sparse=f['native_index'].copy()
    source_tiles=[]
    for batch in full['groups']:
        control=load_json(bound(batch['producer_control']))
        source_tiles.extend(control['tiles'])
    assert len(source_tiles)==1920
    candidates=[]
    for item in census['tiles']:
        c=item['counts']
        if c['missing']<=0 or c['type3']!=c['missing'] or c['pass_released']!=0:
            continue
        ti=item['tile_id'];box=item['native_bbox']
        row=next(r for r in mapping['affected_tile_boxes'] if r['tile_id']==ti)
        assert row['bbox']==box and row['group_ids']==item['group_ids']
        h,w=box[1]-box[0],box[3]-box[2]
        fields={key:np.empty((h,w),np.int64 if key=='upl_group' else np.int16)
                for key in FIELDS}
        filled=np.zeros((h,w),bool)
        for tile in source_tiles:
            y0,y1,x0,x1=tile['bbox']
            iy0,iy1=max(y0,box[0]),min(y1,box[1])
            ix0,ix1=max(x0,box[2]),min(x1,box[3])
            if iy0>=iy1 or ix0>=ix1:continue
            dest=np.s_[iy0-box[0]:iy1-box[0],ix0-box[2]:ix1-box[2]]
            src=np.s_[iy0-y0:iy1-y0,ix0-x0:ix1-x0]
            assert not filled[dest].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as saved:
                for key in FIELDS:fields[key][dest]=saved[key][src]
            filled[dest]=True
        assert filled.all()
        sl=np.s_[box[0]:box[1],box[2]:box[3]]
        dom=final[sl]
        assert int(dom.sum())>=c['growth']
        yy,xx=np.mgrid[box[0]:box[1],box[2]:box[3]]
        idx=(yy*SHAPE[1]+xx).ravel()
        pos=np.searchsorted(sparse,idx)
        found=pos<len(sparse)
        found[found]=sparse[pos[found]]==idx[found]
        codes=np.unique(fields['upl_group'][dom]).astype(int).tolist()
        matches=[g for g in uplands['groups'] if g['group'] in codes]
        bounds_complete=len(matches)==len(codes) and all(
            g['upl_type']==3 and g['bbox'][0]>=box[0] and g['bbox'][1]<=box[1] and
            g['bbox'][2]>=box[2] and g['bbox'][3]<=box[3] and
            int(np.count_nonzero(dom&(fields['upl_group']==g['group'])))==g['cells']
            for g in matches)
        reasons=[]
        if int(dom.sum())!=c['growth']:reasons.append('other_owner_growth_in_buffer')
        if len(codes)!=1:reasons.append('multiple_upland_groups')
        if not bounds_complete:reasons.append('global_group_not_complete_in_box')
        if np.any(found):reasons.append('old_raw_support_in_buffer')
        if any(pass_masks[k][sl].any() for k in pass_masks):reasons.append('pass_or_fixed_edit_in_buffer')
        if np.any(fields['saral_design_fixed']):reasons.append('saral_fixed_in_buffer')
        if np.any(fields['carrand_selected_water']):reasons.append('selected_water_in_buffer')
        if np.any(fields['canyon_trunk']):reasons.append('canyon_trunk_in_buffer')
        if np.any(dom&fields['driver_protect'].astype(bool)):reasons.append('protected_growth')
        if np.any(dom&np.isin(fields['family'],(3,5,18))):reasons.append('family_roughness_on_growth')
        if np.any(dom&np.isin(fields['legacy_cls'],(5,6))):reasons.append('stamp_on_growth')
        if np.any(dom&(fields['upl_type']!=3)):reasons.append('other_upland_type_on_growth')
        candidates.append(dict(tile_id=ti,bbox=box,group_ids=item['group_ids'],
                               missing_cells=int(c['missing']),upland_groups=codes,
                               ready_for_generic_type3_preparation=not reasons,
                               reasons=reasons))
    assert len(candidates)==48 and sum(r['missing_cells'] for r in candidates)==756263
    ready=[r for r in candidates if r['ready_for_generic_type3_preparation']]
    control=report.parent/'CARRAND_TYPE3_OWNER_SCREEN_v2.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],
                                candidates=candidates,candidate_tiles=len(candidates),
                                candidate_missing_cells=756263,
                                ready_tiles=len(ready),
                                ready_missing_cells=sum(r['missing_cells'] for r in ready),
                                tile14_and_tile25_ready=all(any(r['tile_id']==ti for r in ready) for ti in (14,25)),
                                raw_growth_complete=False,
                                scope='Conservative input-path screen; ready means eligible for per-tile exact proof, not a solved tile.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
