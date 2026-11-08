"""Inventory original v48 pre-growth before the late fixed-Saral mask."""
import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

FAMILY_ROUGH={3,5,18}


def counts(mask,values):
    keys,num=np.unique(values[mask],return_counts=True)
    return {str(int(k)):int(n) for k,n in zip(keys,num)}


def owner_row(control):
    assert control['passed'] and control['tile_id'] in (23,24)
    with np.load(bound(control['payload']),allow_pickle=False) as d:
        dom=d['final_domain'].astype(bool)
        own=d['owner_mask'].astype(bool)
        cls=d['legacy_cls'];upl=d['upl_type'];fam=d['family']
        fixed=d['saral_design_fixed'].astype(bool)
        assert not np.any(own & ~dom) and not np.any(own & fixed)
        # Original initial domain before pass release, as reconstructed globally.
        initial=(~d['driver_protect'] & (d['u_shape']>0) &
                 (np.isin(cls,(4,5,6,11))|d['lem_extra']))
        pre_fix=(initial|d['pass_released']) & ~d['pass_crest'] & ~d['pass_held_spur_rim']
        assert np.array_equal(pre_fix & ~fixed,dom)
        UM=pre_fix & (upl>0)
        source=(initial & (cls==4))
        if not source.any():source=initial
        # Domain and pre-growth branches are evaluated over the full buffered box.
        rough=pre_fix & (upl==0) & ~d['pass_released']
        rough&=np.isin(fam,tuple(FAMILY_ROUGH))
        lone_lab,lone_count=ndimage.label(cls==5,np.ones((3,3),bool))
        hill_lab,hill_count=ndimage.label(cls==6,np.ones((3,3),bool))
        near=ndimage.binary_dilation(UM,np.ones((3,3),bool),3) if UM.any() else np.zeros_like(UM)
        lone_touch=np.unique(lone_lab[near & (lone_lab>0)])
        hill_touch=np.unique(hill_lab[near & (hill_lab>0)])
        masks=dict(initial=initial,pre_fix_domain=pre_fix,pre_fix_on_fixed=pre_fix & fixed,
                   final=dom,owner=own,owner_missing=own & ~d['prior_raw_support'],
                   owner_prior_support=own & d['prior_raw_support'],pass_release=d['pass_released'],
                   pass_crest=d['pass_crest'],pass_spur_rim=d['pass_held_spur_rim'],
                   fixed=fixed,transient_upland=UM,transient_type1=UM & (upl==1),
                   transient_type2=UM & (upl==2),transient_type3=UM & (upl==3),
                   transient_type4=UM & (upl==4),
                   family_rough=rough,pass_col_upland=UM & d['pass_col'],
                   headroom_type2=pre_fix & (upl==2) & ~d['pass_released'] &
                   ~d['pass_crest'] & ~d['pass_held_spur_rim'])
        result=dict(tile_id=control['tile_id'],native_bbox=control['native_bbox'],
                    native_box_cells=int(dom.size),source_fields=len(d.files)-8,
                    counts={name:int(mask.sum()) for name,mask in masks.items()},
                    owner_upland_types=counts(own,upl),buffer_upland_types=counts(pre_fix,upl),
                    owner_families=counts(own,fam),buffer_families=counts(pre_fix,fam),
                    active_rough_families=counts(rough,fam),
                    active_region_groups=counts(UM & (upl==2),d['upl_group']),
                    active_island_groups=counts(UM & (upl==3),d['upl_group']),
                    pass_nearest_source_cells=int(source.sum()),
                    lone_components=int(lone_count),hill_components=int(hill_count),
                    touching_lone_components=int(len(lone_touch)),
                    touching_hill_components=int(len(hill_touch)))
        assert result['counts']['owner']==control['counts']['owned_growth']
        assert result['counts']['owner_missing']==control['counts']['owned_missing']
        assert result['counts']['owner_prior_support']==control['counts']['owned_inside_prior_support']
        assert result['counts']['final']==control['counts']['final_domain_in_buffer']
        return result


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    contexts=[load_json(bound(cfg['inputs'][f'tile{tile}_context'])) for tile in (23,24)]
    passes=load_json(bound(cfg['inputs']['pass_rows_control']))
    assert passes['passed']
    rows=[owner_row(item) for item in contexts]
    control=report.parent/'CARRAND_LARGE_OWNER_PREGROWTH_INVENTORY_v2.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],owners=rows,
                                global_pass_rows_verified=True,
                                pre_fix_domain_order_preserved=True,
                                pre_growth_complete=False,raw_growth_complete=False,
                                scope='Exact buffered branch inventory only; no pre-growth heights or erosion.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
