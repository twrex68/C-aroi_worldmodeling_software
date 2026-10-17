"""Original spatial measurement block applied to certified computation masks."""
import numpy as np
from scipy import ndimage as ndi
from verify_carrand_fit_region_context_v5 import global_density
def measure(cfg,report,label,a,b,cb):
    h,w=a['candidate_growth_own'].shape
    yy,xx=np.indices((h,w));own=a['candidate_growth_own'];dom=a['post_saddle_domain']
    local={};step=(2.246173509136839+1.8429919900679752)/2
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
    geometry=report.parent/('growth_region_%03d_preparation_geometry_v1.npz'%label)
    with geometry.open('xb') as f:np.savez_compressed(f,
        native_bbox=np.asarray(b),water_row=(wi[0]+b[0]).astype(np.int32),water_col=(wi[1]+b[2]).astype(np.int32),
        upland_row=(ui[0]+b[0]).astype(np.int32),upland_col=(ui[1]+b[2]).astype(np.int32),stamp_density=density,
        packed_um=np.packbits(um,axis=1,bitorder='little'),packed_water_bad=np.packbits(water_bad,axis=1,bitorder='little'),
        packed_clock_bad=np.packbits(clock_bad,axis=1,bitorder='little'),packed_plateau_stamp=np.packbits(plateau_stamp,axis=1,bitorder='little'))
    return dict(geometry=geometry,checks={k:bool(v) for k,v in local.items()},preparation_context_checks={k:bool(v) for k,v in prep.items()},
        context_upland_cells=int(um.sum()),owned_upland_cells=int((own&um).sum()),needed_plateau_clock_cells=int(clock_needed.sum()),
        missing_water_donor_cells=int(water_bad.sum()),missing_clock_donor_cells=int(clock_bad.sum()),stamp_components=components,whole_sheet_stamp_density_max=maximum)
