"""Read the mature trough, the signed shelf route and the exact shoreline under its geological apron."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from common import HERE,EV,FRAME,AREA,ALONG,ACROSS,cli,save,inputs,module,yx

def run(work,out):
    declared.require_inside('lp',AREA,root=Path(os.environ['CEAROI_ROOT']))
    data,store,tr,d,s,bed,opt,flanks=inputs()
    sea=module('ud_survey_northern',EV/'sj30/survey.py')
    old=module('ud_revised_northern',EV/'of28/build.py')
    _,cls,lakes,image,reg=sea.inputs()
    face=np.array(d['face_native_yx']);r,c=np.floor(face-[130,200]).astype(int)
    local=(r,c,old.signed(cls[r:r+261,c:c+401]<=1))
    # Extend beyond the desired samples before measuring shore distance.
    fc=np.arange(ACROSS[0]-2000,ACROSS[-1]+2001,50.)
    fl=np.arange(ALONG[0]-2000,ALONG[-1]+2001,50.)
    aa,cc=np.meshgrid(fl,fc);pos=yx(d,aa,cc)
    row,col=pos.transpose(2,0,1);ix=np.floor(pos+.5).astype(int).transpose(2,0,1)
    wet=old.coastline(row,col,cls,local,image,reg['revised'],d['circled_region_native_yxyx']) & (lakes[ix[0],ix[1]]==0)
    shore=ndimage.distance_transform_edt(np.pad(wet,2,constant_values=True))[2:-2,2:-2]*50-25
    cut=np.s_[40:-40:5,40:-40:5]
    water=wet[cut];clear=shore[cut];assert water.shape==(len(ACROSS),len(ALONG))
    edge=np.full_like(water,np.nan,dtype=float);prev=edge.copy()
    src=s['across_m'];valid=(ACROSS>=src[0])&(ACROSS<=src[-1])
    rows=np.round((ACROSS[valid]-src[0])/250).astype(int)
    for j,x in enumerate(ALONG[:3]):edge[valid,j]=bed[rows,np.flatnonzero(s['along_m']==x).item()]
    assert int(np.sum(np.isfinite(edge[:,2])))==int(np.isfinite(bed[:,-1]).sum())
    core=s['axis'][:,-1];center=float(np.median(src[core]))
    choice=[o for o in opt['solutions'] if o['side']==1][0]['passes_at_checked_clearances'][-1]
    assert choice['checked_clearance_radius_m']==5650.
    guide=(np.array(choice['route_sample_native_yx'])-face)@np.array(d['native_to_along_across_m'])
    assert np.allclose(guide[0],[22500.,center],atol=.01)
    lasts=[float(np.median(src[s['axis'][:,i]])) for i in range(len(s['along_m'])-17,len(s['along_m']))]
    np.savez_compressed(out/'COAST.npz',along=ALONG,across=ACROSS,wet=water,shore_m=clear,
        legacy_bed=edge,older_across=src,older_end=bed[:,-1],older_neighbour=bed[:,-2],guide=guide,tail_across=lasts,
        full_wet_subgrid=wet[40:-40,40:-40])
    new_axis=[]
    for xx,yy in guide:
        i=np.abs(ACROSS-yy).argmin();j=np.abs(ALONG-xx).argmin();new_axis.append(dict(along_m=float(xx),across_m=float(yy),water=bool(water[i,j]),shore_distance_m=float(clear[i,j])))
    column=[dict(across_m=float(src[i]),bed_m=float(bed[i,-1]),previous_bed_m=float(bed[i,-2]) if np.isfinite(bed[i,-2]) else None) for i in np.flatnonzero(np.isfinite(bed[:,-1]))]
    save(out/'SOURCE.json',dict(status='PASS',active_registry=declared.record()['registry_sha256'],source_rulings=['D-119','D-120','D-122','D-123','R117-3','R117-6'],
        input=file_identity(out/'COAST.npz'),tail_cross_m=lasts,candidate=new_axis,mature_face=column,
        inherited_full_bed_points=len(column),inherited_flanks=flanks['product'],coast_source=d['shore_source_sha256'],
        maximum_native_corner_coordinates=np.max(pos,axis=(0,1)).tolist(),minimum_native_corner_coordinates=np.min(pos,axis=(0,1)).tolist()))
if __name__=='__main__':cli(run)
