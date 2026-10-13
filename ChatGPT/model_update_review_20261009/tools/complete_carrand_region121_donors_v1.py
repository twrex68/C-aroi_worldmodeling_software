"""Certify D47's actual nonlocal operands without altering its recipes.

Water gets an explicitly sampled extension. For clocks, every positive source
upland outside the saved context is a potential donor, including cells that
later fixed controls or saddles may exclude. Strict separation from this
superset proves the original context donor without assuming outside heights.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_fit_region_context_reader_v3 import context
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain


def worker(report, profile):
    cfg = load_json(profile)
    for r in cfg['inputs'].values(): bound(r)
    prior = load_json(bound(cfg['inputs']['context_attempt']))
    assert [k for k,v in prior['checks'].items() if not v] == [
        'all_needed_fjord_water_donors_inside_complete_context',
        'all_tile_stamp_clock_donors_complete']
    a, b, core, _ = context(cfg); h,w = a['cls'].shape
    assert prior['native_bbox'] == b
    whole = (7572,8192); um = a['post_saddle_domain'] & (a['upl_type']>0)
    core_mask = np.zeros((h,w),bool); core_mask[core] = True
    step = (2.246173509136839+1.8429919900679752)/2
    radius = int(4*(10/step)+.5)
    needed = ndi.binary_dilation(core_mask,structure=np.ones((3,3),bool),iterations=radius)
    relevant = needed & um & (a['upl_type']==1)
    with np.load(bound(prior['payload']),allow_pickle=False) as f:
        py=f['upland_row'].copy(); px=f['upland_col'].copy()
        same_um=np.array_equal(um,np.unpackbits(f['packed_um'],axis=1,count=w,bitorder='little').astype(bool))

    # Exactly the original component-touch predicates; component closure was
    # independently proved for every stamp intersecting the actual core.
    near = ndi.binary_dilation(um,np.ones((3,3),bool),3)
    lm = np.zeros((h,w),bool)
    component_rows=[]
    for code in (5,6):
        lab,n=ndi.label(a['cls']==code,np.ones((3,3),bool))
        touch=np.zeros(n+1,bool);touch[np.unique(lab[near & (lab>0)])]=True;touch[0]=False
        take=touch[lab] & a['post_saddle_domain']
        if code==6: take &= ~um
        lm |= take
        selected=np.unique(lab[core_mask & (a['cls']==code)]);selected=selected[selected>0]
        component_rows.append(dict(cls=code,core_components=len(selected),touched_core_components=int(touch[selected].sum())))
    clock_need=core_mask & lm
    stamps=core_mask & np.isin(a['cls'],(5,6)) & a['post_saddle_domain']
    cy,cx=np.nonzero(stamps);gy=cy+b[0];gx=cx+b[2]
    local2=(py[cy,cx].astype(np.int64)-gy)**2+(px[cy,cx].astype(np.int64)-gx)**2
    local_donors_valid=bool(um[py[cy,cx]-b[0],px[cy,cx]-b[2]].all())
    groups=load_json(bound(cfg['inputs']['global_groups']));assert groups['passed']
    with np.load(bound(groups['payloads']['type']),allow_pickle=False) as f: typ=f['upl_type']
    assert typ.shape==whole
    types_exact=np.array_equal(typ[b[0]:b[1],b[2]:b[3]],a['upl_type'])
    potential=typ>0;potential[b[0]:b[1],b[2]:b[3]]=False;del typ
    sy,sx=np.nonzero(potential);outside_count=len(sy)
    tree=cKDTree(np.column_stack((sy,sx)))
    distance,index=tree.query(np.column_stack((gy,gx)),workers=1)
    outside_y=sy[index];outside_x=sx[index]
    outside2=(outside_y.astype(np.int64)-gy)**2+(outside_x.astype(np.int64)-gx)**2
    separation=outside2-local2
    actual=clock_need[cy,cx]
    del tree,sy,sx,potential

    pad=int(cfg['search_padding_px']);assert pad==384
    cb=[max(0,b[0]-pad),min(whole[0],b[1]+pad),max(0,b[2]-pad),min(whole[1],b[3]+pad)]
    binding=load_json(bound(cfg['inputs']['source_binding']));part=binding['inputs']['partition']
    assert file_identity(ROOT/part['path'])['sha256']==part['sha256']
    with np.load(ROOT/part['path'],allow_pickle=False) as f: full=np.isin(f['cls'][cb[0]:cb[1],cb[2]:cb[3]],(0,1,2))
    sl=(slice(b[0]-cb[0],b[1]-cb[0]),slice(b[2]-cb[2],b[3]-cb[2]))
    full[sl]=a['effective_water'];terrain=SaralSystemTerrain(bound(cfg['inputs']['terrain']))
    queried=extra_water=extra_islands=0;island_dry=True
    rects=((cb[0],b[0],cb[2],cb[3]),(b[1],cb[1],cb[2],cb[3]),(b[0],b[1],cb[2],b[2]),(b[0],b[1],b[3],cb[3]))
    for ya,yb,xa,xb in rects:
        for y in range(ya,yb,8):
            yy,xx=np.mgrid[y:min(y+8,yb),xa:xb];yy,xx=yy.ravel(),xx.ravel()
            for start in range(0,len(yy),1024):
                ry,rx=yy[start:start+1024],xx[start:start+1024]
                v=terrain.sample_native(ry,rx);wet=v['kind']==1;island=v['kind']==2;bank=v['bank_core']&(v['bank_contributors']>0)
                ly,lx=ry-cb[0],rx-cb[2];full[ly[wet],lx[wet]]=True;full[ly[island|bank],lx[island|bank]]=False
                island_dry &= not bool(full[ly[island|bank],lx[island|bank]].any())
                queried+=len(ry);extra_water+=int(wet.sum());extra_islands+=int(island.sum())
    distance,idx=ndi.distance_transform_edt(~full,return_indices=True)
    yy,xx=np.ogrid[b[0]:b[1],b[2]:b[3]];outside=np.full((h,w),np.inf)
    for valid,value in ((cb[0]>0,yy-cb[0]+1),(cb[1]<whole[0],cb[1]-yy),(cb[2]>0,xx-cb[2]+1),(cb[3]<whole[1],cb[3]-xx)):
        if valid:np.minimum(outside,value,out=outside)
    margin=(outside-distance[sl])[relevant]
    wy=idx[0][sl].copy()+cb[0];wx=idx[1][sl].copy()+cb[2]
    checks=dict(same_context_upland_mask=same_um,whole_source_types_equal_saved_context=types_exact,
        original_local_clock_donors_valid=local_donors_valid,
        actual_stamp_clock_donors_strictly_closer_than_every_possible_external_donor=bool((separation[actual]>0).all()),
        original_core_stamp_component_closure=prior['checks']['lones_whole_components_present'] and prior['checks']['hills_whole_components_present'],
        original_water_mask_preserved=np.array_equal(full[sl],a['effective_water']),
        expanded_water_ring_completely_sampled=queried==full.size-h*w,
        all_needed_fjord_donors_strictly_inside_expanded_support=bool((margin>0).all()),
        every_selected_water_donor_is_water=bool(full[wy-cb[0],wx-cb[2]].all()),
        actual_islands_and_inner_banks_dry=island_dry,
        original_other_context_checks_pass=all(v for k,v in prior['checks'].items() if k not in ('all_needed_fjord_water_donors_inside_complete_context','all_tile_stamp_clock_donors_complete')))
    out=report.parent/'CARRAND_REGION121_NONLOCAL_DONORS_v1.npz'
    with out.open('xb') as f:np.savez_compressed(f,native_bbox=np.array(b),water_support_bbox=np.array(cb),
        packed_water_support=np.packbits(full,axis=1,bitorder='little'),water_row=wy,water_col=wx,
        clock_query_row=gy,clock_query_col=gx,clock_actual_need=actual,clock_donor_row=py[cy,cx],clock_donor_col=px[cy,cx],
        clock_distance_squared=local2,potential_external_row=outside_y,potential_external_col=outside_x,potential_external_distance_squared=outside2)
    dest=report.parent/'CARRAND_REGION121_NONLOCAL_DONORS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_bbox=b,water_support_bbox=cb,
        water_needed_cells=int(relevant.sum()),water_unproven_cells=int((margin<=0).sum()),minimum_water_donor_clearance_px=float(margin.min()) if margin.size else None,
        extra_sampled_cells=queried,extra_water_cells=extra_water,extra_island_cells=extra_islands,
        core_stamp_cells=len(cy),actual_clock_cells=int(actual.sum()),potential_external_upland_cells=outside_count,
        all_stamp_unproven_cells=int((separation<=0).sum()),actual_clock_unproven_cells=int((separation[actual]<=0).sum()),
        minimum_actual_clock_squared_separation=int(separation[actual].min()) if actual.any() else None,components=component_rows,
        payload=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),full_driver_prepared=False,
        scope='Exact D47 component-touch clock predicate. Positive source uplands outside the saved post-saddle context form a conservative potential-donor superset; strict integer squared-distance separation certifies internal clock donors without inventing outside terrain. Water extension samples current physical controls and certifies all fjord dependencies in the original background halo.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
