"""Verify carried saddle arrays and measure remaining preparation dependencies."""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_small_preparation_context_v1 import CASTS
from verify_carrand_fit_region_context_v5 import global_density

MAPPING=dict(z_start='zs',ceiling='ceil',u_shape='u',k_mult='km',d_mult='dmf',acc_crit_km2='accf',
             family='fam',driver_protect='prot',driver_outlets='outl',post_saddle_domain='dom')
PASS_KEYS=('ps_rel','ps_crest','ps_spur','ps_wapp','ps_uzone')


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));raw=load_json(bound(cfg['inputs']['raw_contexts']))
    raw_proof=load_json(bound(cfg['inputs']['raw_verified']))
    applied=load_json(bound(cfg['inputs']['saddle_application']));proof=load_json(bound(cfg['inputs']['saddle_verified']))
    assert all(d['passed'] for d in (candidate,raw,raw_proof,applied,proof))
    assert candidate['inputs']['raw_contexts']==cfg['inputs']['raw_contexts'] and raw_proof['inputs']['candidate']==cfg['inputs']['raw_contexts']
    assert candidate['inputs']['saddle_application']==cfg['inputs']['saddle_application'] and proof['inputs']['saddle_application']==cfg['inputs']['saddle_application']
    with np.load(bound(applied['payload']),allow_pickle=False) as f:saddle={k:f[k] for k in tuple(MAPPING.values())+PASS_KEYS}
    pb=applied['native_bbox'];raws={r['initial_region']:r for r in raw['regions']}
    checks={};rows=[];allowned=[];total_checks=0;unresolved=[]
    step=(2.246173509136839+1.8429919900679752)/2
    gy,gx=np.mgrid[-4:5,-4:5];disk=gy*gy+gx*gx<=16
    for row in candidate['regions']:
        label=row['initial_region'];prior=raws[label];b=row['context_bbox'];cb=row['native_bbox']
        assert row['raw_payload']==prior['payload'] and row['phase']=='post_saddle_before_native_preparation'
        assert row['saddle_context_applied'] and not row['saddle_effects_pending']
        with np.load(bound(prior['payload']),allow_pickle=False) as f:before={k:f[k] for k in f.files}
        with np.load(bound(row['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
        h,w=a['saved_own'].shape;yy,xx=np.indices((h,w));y=yy+b[0]-pb[0];x=xx+b[2]-pb[2]
        local={};contacts=bool(row['held_passes'])
        for k,value in before.items():
            if contacts and k in MAPPING:expected=saddle[MAPPING[k]][y,x]
            elif k in CASTS:expected=value.astype(CASTS[k])
            else:expected=value
            local[k+'_exact_source_or_original_cast']=a[k].dtype==expected.dtype and np.array_equal(a[k],expected,equal_nan=True)
        for k in PASS_KEYS:
            expected=saddle[k][y,x] if contacts else (np.ones((h,w),np.float64) if k=='ps_wapp' else np.zeros((h,w),bool))
            local[k+'_exact_original_saddle_field']=a[k].dtype==expected.dtype and np.array_equal(a[k],expected)
        own=a['saved_own'];dom=(~a['driver_protect']&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])|a['ps_rel'])&~a['ps_crest']&~a['ps_spur']
        labels,_=ndi.label(ndi.binary_dilation(dom,structure=disk),np.ones((3,3),bool))
        selected=np.unique(labels[own]);component=np.isin(labels,selected)&dom
        local.update(post_saddle_domain_independent=bool(np.array_equal(dom,a['post_saddle_domain'])),
            one_complete_original_growth_component=len(selected)==1 and selected[0]>0 and np.array_equal(component,own),
            ownership_unchanged=np.array_equal(own,before['saved_own']),
            fixed_water_island_bank_heights_original_cast=np.array_equal(a['z_start'][a['fixed']],before['z_start'][a['fixed']].astype(np.float32)),
            protected_cells_unowned=not bool((own&(a['driver_protect']|a['fixed'])).any()),
            native_dry_shore_floors_met=bool((a['z_start']>=a['carrand_minimum_land_height_m']-.002).all()))
        core=(slice(cb[0]-b[0],cb[1]-b[0]),slice(cb[2]-b[2],cb[3]-b[2]));core_mask=np.zeros((h,w),bool);core_mask[core]=True
        omitted=np.full((h,w),np.inf)
        if b[0]>0:omitted=np.minimum(omitted,yy+1)
        if b[1]<7572:omitted=np.minimum(omitted,h-yy)
        if b[2]>0:omitted=np.minimum(omitted,xx+1)
        if b[3]<8192:omitted=np.minimum(omitted,w-xx)
        bg=int(4*(10/step)+.5);shape_radius=int(4*(30/step)+.5);stamp_radius=int(4*(15/step)+.5)
        needed=ndi.binary_dilation(core_mask,np.ones((3,3),bool),iterations=bg)
        um=dom&(a['upl_type']>0);wd,wi=ndi.distance_transform_edt(~a['effective_water'],return_indices=True)
        ud,ui=ndi.distance_transform_edt(~um,return_indices=True)
        water_needed=needed&um&(a['upl_type']==1);water_bad=water_needed&(wd>=omitted)
        stamps=np.isin(a['cls'],(5,6));stamp_core=core_mask&stamps&dom
        near_up=ndi.binary_dilation(um,np.ones((3,3),bool),iterations=3);plateau_stamp=np.zeros((h,w),bool)
        prep=dict(composed_gaussian_support_complete=bool(np.min(omitted[core])>bg+max(shape_radius,stamp_radius)),
            all_needed_fjord_water_donors_proven=not bool(water_bad.any()),
            actual_local_transient_upland_present=bool(um.any()))
        components={}
        for klass,key in ((5,'lones'),(6,'hills')):
            lab,_=ndi.label(a['cls']==klass,np.ones((3,3),bool));want=np.unique(lab[stamp_core&(a['cls']==klass)]);want=want[want>0]
            sides=[]
            if b[0]>0:sides.append(lab[0])
            if b[1]<7572:sides.append(lab[-1])
            if b[2]>0:sides.append(lab[:,0])
            if b[3]<8192:sides.append(lab[:,-1])
            edge=np.unique(np.concatenate(sides)) if sides else np.empty(0,int)
            missing=np.intersect1d(want,edge[edge>0]);prep[key+'_whole_components_present']=len(missing)==0
            selected_mask=np.isin(lab,want)
            # The original driver uses the nearest-upland clock only for whole
            # stamps touching UM through its three-cell eight-neighbour halo.
            # Whole-component plus halo closure makes this contact decision
            # global; ordinary isolated stamps do not require a remote clock.
            prep[key+'_upland_contact_halo_complete']=not bool((selected_mask&(omitted<=3)).any())
            touched=np.intersect1d(want,np.unique(lab[near_up]));touched=touched[touched>0]
            plateau_stamp|=np.isin(lab,touched)&dom
            components[key]=dict(selected=len(want),omitted_edge_components=missing.tolist(),plateau_components=touched.tolist())
        clock_needed=core_mask&plateau_stamp;clock_bad=clock_needed&(ud>=omitted)
        prep['all_tile_plateau_stamp_clock_donors_proven']=not bool(clock_bad.any())
        original_stamps,density,maximum=global_density(cfg,b,step)
        local['current_classes_preserve_original_stamp_mask']=np.array_equal(original_stamps,stamps)
        geometry=report.parent/('texture_region_%03d_preparation_geometry_v1.npz'%label)
        with geometry.open('xb') as f:np.savez_compressed(f,
            native_bbox=np.asarray(b),water_row=(wi[0]+b[0]).astype(np.int32),water_col=(wi[1]+b[2]).astype(np.int32),
            upland_row=(ui[0]+b[0]).astype(np.int32),upland_col=(ui[1]+b[2]).astype(np.int32),stamp_density=density,
            packed_um=np.packbits(um,axis=1,bitorder='little'),packed_water_bad=np.packbits(water_bad,axis=1,bitorder='little'),
            packed_clock_bad=np.packbits(clock_bad,axis=1,bitorder='little'),packed_plateau_stamp=np.packbits(plateau_stamp,axis=1,bitorder='little'))
        local={k:bool(v) for k,v in local.items()};prep={k:bool(v) for k,v in prep.items()};total_checks+=len(local)
        failed=[k for k,v in prep.items() if not v]
        if failed:unresolved.append(dict(initial_region=label,failed_checks=failed,clock_donor_cells=int(clock_bad.sum()),water_donor_cells=int(water_bad.sum())))
        checks['region_%03d_all_saddle_data_and_ownership'%label]=all(local.values())
        allowned.append((yy[own]+b[0])*8192+xx[own]+b[2])
        dest=report.parent/('texture_region_%03d_saddle_context_verified_v1.json'%label)
        write_new_json(dest,dict(passed=all(local.values()),checks=local,initial_region=label,native_bbox=b,core_bbox=cb,
            payload=row['payload'],geometry=ref(geometry),preparation_context_checks=prep,preparation_context_complete=not failed,
            context_upland_cells=int(um.sum()),owned_upland_cells=int((own&um).sum()),
            needed_plateau_clock_cells=int(clock_needed.sum()),
            missing_water_donor_cells=int(water_bad.sum()),missing_clock_donor_cells=int(clock_bad.sum()),
            stamp_components=components,whole_sheet_stamp_density_max=maximum,full_driver_prepared=False))
        rows.append(dict(initial_region=label,control=ref(dest),payload=row['payload'],geometry=ref(geometry),
            owned_cells=int(own.sum()),context_cells=h*w,checks=len(local),preparation_context_complete=not failed))
    ids=np.concatenate(allowned)
    checks['all_owned_cells_once']=len(ids)==len(np.unique(ids))==candidate['owned_cells']==28670
    checks['all59_regions_verified']=[r['initial_region'] for r in rows]==[r['initial_region'] for r in raw['regions']]
    dest=report.parent/'CARRAND_TEXTURE_SADDLE_CONTEXTS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,
        regional_checks=total_checks,owned_cells=len(ids),context_cells=sum(r['context_cells'] for r in rows),
        all_preparation_context_gates_passed=not unresolved,unresolved_preparation_contexts=unresolved,
        saddle_application_verified=True,full_driver_prepared=False,terrain_grown=False,
        scope='Every carried field independently reconstructed by native index; original neutral casts and unchanged separate ownership verified with disk-based grouping. Preparation geometry and remaining nearest-donor/global-branch gates are reported separately and may remain unresolved. A passing data-transfer proof does not admit preparation when those gates are unresolved.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
