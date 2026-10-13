"""Post-saddle context closure and complete subsequent D47 operands."""
import hashlib
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_fit_region_context_reader_v3 import context
from verify_carrand_context_land_v2 import verify_land


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    a,b,core,rows=context(cfg);h,w=a['cls'].shape;dy,dx=2.246173509136839,1.8429919900679752;step=(dy+dx)/2
    plan=load_json(bound(cfg['inputs']['plan']));applied=load_json(bound(cfg['inputs']['saddle_application']))
    dom=a['post_saddle_domain'];um=dom&(a['upl_type']>0)
    own=a['saved_own'];checks=dict(all_context_cells_covered=h*w==plan['source_cells']+plan['missing_context_cells'],post_saddle_selected_cells=own.sum()==plan['owned_cells'],all_owned_cells_still_eligible=bool(dom[own].all()),
                                  current_water_all_outlets=bool(a['driver_outlets'][a['wet']].all()),islands_not_outlets=not a['driver_outlets'][a['island']].any(),islands_not_water=not a['effective_water'][a['island']].any())
    pb=applied['native_bbox'];ps=(slice(pb[0]-b[0],pb[1]-b[0]),slice(pb[2]-b[2],pb[3]-b[2]))
    with np.load(bound(applied['payload']),allow_pickle=False) as f:
        checks['all_saddle_fields_and_dtypes_exact']=all(a[target].dtype==f[key].dtype and np.array_equal(a[target][ps],f[key],equal_nan=True) for target,key in dict(z_start='zs',ceiling='ceil',u_shape='u',k_mult='km',d_mult='dmf',acc_crit_km2='accf',family='fam',driver_protect='prot',driver_outlets='outl',saved_own='post_saddle_selected',post_saddle_domain='dom',ps_rel='ps_rel',ps_crest='ps_crest',ps_spur='ps_spur',ps_wapp='ps_wapp',ps_uzone='ps_uzone').items())
    land_checks,land_counts=verify_land(cfg,a,b,rows)
    checks.update(land_checks)
    checks['released_passes_retained_in_domain']=bool(dom[a['ps_rel']].all())
    checks['held_crests_and_spurs_excluded']=not bool((dom&(a['ps_crest']|a['ps_spur'])).any())
    # True sheet edges reflect; every interior context edge omits source cells.
    yy,xx=np.ogrid[:h,:w];omitted=np.full((h,w),np.inf)
    if b[0]>0:omitted=np.minimum(omitted,yy+1)
    if b[1]<7572:omitted=np.minimum(omitted,h-yy)
    if b[2]>0:omitted=np.minimum(omitted,xx+1)
    if b[3]<8192:omitted=np.minimum(omitted,w-xx)
    bg_radius=int(4*(10/step)+.5);shape_radius=int(4*(30/step)+.5);stamp_radius=int(4*(15/step)+.5)
    checks['combined_gaussian_support_complete_for_tile']=bool(np.min(omitted[core])>bg_radius+max(shape_radius,stamp_radius))
    water_dist,water_idx=ndi.distance_transform_edt(~a['effective_water'],return_indices=True)
    # Pre-raise values in the tile's 10-km background halo need valid donors too.
    needed=np.zeros((h,w),bool);needed[core]=True;needed=ndi.binary_dilation(needed,structure=np.ones((3,3),bool),iterations=bg_radius)
    relevant=needed&um&(a['upl_type']==1)
    water_bad=relevant&(water_dist>=omitted)
    checks['all_needed_fjord_water_donors_inside_complete_context']=not bool(water_bad.any())
    up_dist,up_idx=ndi.distance_transform_edt(~um,return_indices=True)
    stamps=np.isin(a['cls'],(5,6));stamp_core=np.zeros((h,w),bool);stamp_core[core]=stamps[core]&dom[core]
    checks['all_tile_stamp_clock_donors_complete']=not bool((stamp_core&(up_dist>=omitted)).any())
    closures={}
    for code,key in ((5,'lones'),(6,'hills')):
        lab,n=ndi.label(a['cls']==code,np.ones((3,3),bool));selected=np.unique(lab[stamp_core&(a['cls']==code)]);selected=selected[selected>0]
        sides=[]
        if b[0]>0:sides.append(lab[0])
        if b[1]<7572:sides.append(lab[-1])
        if b[2]>0:sides.append(lab[:,0])
        if b[3]<8192:sides.append(lab[:,-1])
        edge=np.unique(np.concatenate(sides)) if sides else np.empty(0,int);bad=np.intersect1d(selected,edge[edge>0]);checks[key+'_whole_components_present']=len(bad)==0
        closures[key]=dict(selected=len(selected),omitted_edge_components=bad.tolist())
    binding=load_json(bound(cfg['inputs']['source_binding']));r=binding['inputs']['partition']
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:whole_cls=f['cls']
    stamp_mask=np.isin(whole_cls,(5,6));checks['current_water_island_edits_do_not_change_stamp_mask']=np.array_equal(stamp_mask[b[0]:b[1],b[2]:b[3]],stamps)
    density=ndi.gaussian_filter(stamp_mask.astype(np.float32),max(1.,15/step));maximum=float(density.max());local_density=(density[b[0]:b[1],b[2]:b[3]]/max(maximum,1e-6)).copy();del density,whole_cls,stamp_mask
    distance_keys=dict(water_row=(water_idx[0]+b[0]).astype(np.int32),water_col=(water_idx[1]+b[2]).astype(np.int32),upland_row=(up_idx[0]+b[0]).astype(np.int32),upland_col=(up_idx[1]+b[2]).astype(np.int32),stamp_density=local_density,
                       packed_effective_water=np.packbits(a['effective_water'],axis=1,bitorder='little'),packed_driver_outlets=np.packbits(a['driver_outlets'],axis=1,bitorder='little'),packed_um=np.packbits(um,axis=1,bitorder='little'),native_bbox=np.array(b))
    payload=report.parent/'CARRAND_FIT_REGION_CONTEXT_GEOMETRY_v4.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**distance_keys)
    checks={k:bool(v) for k,v in checks.items()}
    dest=report.parent/'CARRAND_FIT_REGION_CONTEXT_VERIFIED_v4.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],parts=cfg['parts'],native_bbox=b,cells=h*w,ring_cells=sum(r['cells'] for r in rows),land_controls=land_counts,
                           fixed_water_cells=int(a['wet'].sum()),fixed_island_cells=int(a['island'].sum()),corrected_legacy_island_outlets=int((a['outlets']&a['island']).sum()),current_water_missing_from_classes=int((a['wet']&~np.isin(a['cls'],(0,1,2))).sum()),
                           missing_water_donor_cells=int(water_bad.sum()),needed_water_donor_cells=int(relevant.sum()),minimum_water_donor_clearance_px=float(np.min((omitted-water_dist)[relevant])) if relevant.any() else None,gaussian_radii=dict(upland=shape_radius,background=bg_radius,stamp=stamp_radius),stamp_components=closures,whole_sheet_stamp_density_max=maximum,
                           payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),full_driver_prepared=False,terrain_grown=False,
                           scope='Saved surrounding source assembled with exact verified saddle fields/dtypes and post-saddle domain. Current water/island and fixed native-bank precedence preserved; finite Gaussian support and nearest donor closure measured after saddle application. Full-sheet stamp-density maximum from original classes. No transient pre-raise, final erosion ownership or growth yet.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
