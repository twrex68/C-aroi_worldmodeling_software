"""Independently reopen both released shorelines, including their passage to exterior LP ocean."""
import argparse
import os
from pathlib import Path
import sys
import traceback
import numpy as np
from PIL import Image
from scipy import ndimage
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from build import HERE,FR,NATIVE,POLICY,save

def main(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    root=Path(load_json(POLICY)['destination'])
    reg=load_json(FR/'locate_r1/out/REGISTRATION.json')
    with np.load(data/NATIVE) as z:
        cls=z['cls']; lakes=z['lake_id']
    marine=cls<=1
    manifests=[]
    for i in (1,2):
        rec=load_json(root/f'releases/r13-revised-shore-and-trough-{i}.json')
        for fn,identity in rec['files'].items():
            assert file_identity(root/fn)==identity
        d=load_json(root/rec['summary']['products']['restart'])
        assert d['registry_sha256']==declared.record()['registry_sha256']
        assert d['shore_source_sha256']==file_identity(FR/'REVISED.png')['sha256']
        with np.load(root/d['products']['native']) as patch:
            y,x=patch['origin_yx']; wet=patch['wet']; h,w=wet.shape
            before=marine[y:y+h,x:x+w]
            np.testing.assert_array_equal(patch['source_class'],cls[y:y+h,x:x+w])
            np.testing.assert_array_equal(patch['changed'],before!=wet)
            assert not (wet & (lakes[y:y+h,x:x+w]>0)).any()
            assert (wet & ~before).sum()==d['native_blocker_cells_cleared']>0
            assert np.array_equal(wet[[0,-1]],before[[0,-1]]) and np.array_equal(wet[:,[0,-1]],before[:,[0,-1]])
            before[:]=wet
        manifests.append(d)
    # An exterior marine component derived from sheet edges, after both local mask corrections.
    connected,_=ndimage.label(marine)
    outer=np.unique(np.concatenate((connected[0],connected[-1],connected[:,0],connected[:,-1])))
    outer=outer[outer!=0]
    rgb=np.array(Image.open(FR/'REVISED.png').convert('RGB')).astype(float)
    water_rgb=np.array([83.,172.,229.])
    image_wet=(np.linalg.norm(rgb-water_rgb,axis=-1)<26.)
    results=[]
    for m,d in zip(reg['mouths'],manifests):
        i=d['body']
        with np.load(root/d['products']['mouth']) as z, np.load(root/d['products']['shelf']) as shelf:
            af=shelf['across_m']; al=shelf['along_m']; aa,ll=np.meshgrid(af,al,indexing='ij')
            face=np.array(m['native_face']); mat=np.array(d['native_to_along_across_m'])
            pos=np.stack((ll,aa),axis=-1)@np.linalg.inv(mat)+face
            iy,ix=np.floor(pos+.5).astype(int).transpose(2,0,1)
            ar,ac=np.nonzero((aa==0)&(ll==0));sill=int(ar[0]),int(ac[0])
            wet=shelf['wet'];bed=shelf['bed_m'];stage=shelf['stage_m'];axis=shelf['axis']
            assert np.all(np.isfinite(stage)==wet) and np.all(stage[wet]==0)
            assert np.isfinite(bed).sum()==d['shelf_250m_bed_samples']
            assert np.array_equal(np.isfinite(bed),shelf['has_valley_bed'])
            assert np.all(bed[np.isfinite(bed)]<0) and not np.any(np.isfinite(bed)&~wet)
            assert bed[sill]==-170. and stage[sill]==0.
            assert axis[sill] and np.all(np.isfinite(bed[axis]))
            fine_rs=np.searchsorted(af,z['across_m'][::5])
            fine_cs=np.searchsorted(al,z['along_m'][::5])
            for field in ['bed_m','stage_m','wet','has_valley_bed','axis']:
                np.testing.assert_array_equal(z[field][::5,::5],shelf[field][np.ix_(fine_rs,fine_cs)])
            comp,n=ndimage.label(np.isfinite(bed)); reach=comp==comp[sill]
            fj=reach&(shelf['native_class']==1)&(ll<=-6000)
            sea=reach&(ll==al[-1])&(shelf['native_class']==0)&np.isin(connected[iy,ix],outer)
            assert fj.any() and sea.any(),(i,int(fj.sum()),int(sea.sum()))
            eligible=axis&(aa*0+ll>=0)&(shelf['shore_distance_m']>=100)
            residual=abs(bed[eligible]-(-170.-ll[eligible]*.001))
            assert residual.max()<.0001 and (eligible&(ll==al[-1])).any()
            # Verify cross-valley relief against the saved dimensional bed on a full offshore section.
            flank=[]
            for col in np.flatnonzero(al>=5000):
                row=bed[:,col]; valid=np.isfinite(row)&(shelf['shore_distance_m'][:,col]>100)
                if valid.sum()>12:
                    flank.append(float(np.percentile(row[valid],90)-np.min(row[valid])))
            assert flank and np.median(flank)>3
            lo,hi=np.array(d['circled_region_native_yxyx']).reshape(2,2)
            inner=((pos>=lo)&(pos<=hi)).all(axis=-1)
            pix=(pos-reg['revised']['native_yx_at_image_origin'])/reg['revised']['native_yx_per_pixel']
            py,px=np.rint(pix).astype(int).transpose(2,0,1)
            agree=float(np.mean(wet[inner]==image_wet[py[inner],px[inner]]))
            # Require exact agreement for original image pixel interiors, clear of the one-pixel raster edge.
            same=ndimage.maximum_filter(image_wet,3)==ndimage.minimum_filter(image_wet,3)
            core=inner & same[py,px]
            assert core.sum()>500 and np.all(wet[core]==image_wet[py[core],px[core]])
            results.append(dict(body=i,revised_map_core_samples=int(core.sum()),core_agreement=1.,
               map_nearest_pixel_agreement=agree,cleared_native_cells=d['native_blocker_cells_cleared'],
               restored_native_bank_cells=d['native_shore_cells_restored'],mouth_bed_centres_50m=int(np.isfinite(z['bed_m']).sum()),
               shelf_bed_centres_250m=int(np.isfinite(bed).sum()),wet_sill_and_bed_m=[0.,-170.],
               last_verified_offshore_km=float(al[-1]/1000),outer_axis_bed_m=float(np.min(bed[eligible&(ll==al[-1])])),
               median_offshore_flank_relief_m=float(np.median(flank)),continuous_from_fjord_to_exterior_ocean=True))
    save(out/'CHECK.json',dict(status='PASS',mouths=results))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args();args.out.mkdir(parents=True,exist_ok=True)
    try:
        main(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
