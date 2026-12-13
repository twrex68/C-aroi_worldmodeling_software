"""Compare actual 19/63 ground footprints with the corrected northern arm wet and dry raster squares."""
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window
from world_model.safe_io import load_json,file_identity

def compare(store,here,p,marine,lat,lon,dy,dx,h,w):
    ref=load_json(here.parent/'nr34/maskcheck_r1/out/CHECK.json')
    fresh=load_json(here.parent/'nr34/exclude_r2/out/CORRECTION.json')
    assert file_identity(store/ref['release'])['sha256']==ref['manifest_sha256']
    with np.load(store/fresh['base_restart']) as f:
        pos=f['coords'];z=f['ground_or_bed_m'];stage=f['stage_m']
        H,W=z.shape[1:]
    dry=np.isfinite(z)&~np.isfinite(stage)
    with np.load(store/'restart/northeastern-drawn-river/north-arm-v2-shore-mask/single-cell.npz') as f:
        j=np.flatnonzero((pos==f['native_cell']).all(axis=1)).item()
        dry[j,f['held_dry']|f['remove_lake_wet']]=False
    geom=load_json(store/'restart/northeastern-drawn-river/north-arm-v2/geometry.json')
    owned=p[~marine]
    # Compare every native square using its complete outer edges. Only close pairs
    # require the finer irregular riverbank mask to determine the exact shortest gap.
    rows=np.flatnonzero(dry.any(axis=(1,2)))
    shortest=np.full(len(pos),np.inf)
    for i in rows:
        offset=np.maximum(0.,np.abs(owned-pos[i])-1.)
        shortest[i]=np.hypot(offset[:,0],offset[:,1]).min()
    cutoff=shortest.min()+np.sqrt(2.)+.00001
    candidates=np.flatnonzero(shortest<=cutoff)
    best=np.inf;nearest=None;read=np.zeros(len(pos),bool);gis_count=0
    dark=pos.min(axis=0)
    with rasterio.open(store/ref['recommended_vrt']) as ds:
        assert abs(ds.transform.a*W-dx*w)<1e-11 and abs(ds.transform.e*H+dy*h)<1e-11
        assert abs(ds.transform.c-(lon+(dark[1]-.5)*w*dx))<1e-10
        assert abs(ds.transform.f-(lat-(dark[0]-.5)*h*dy))<1e-10
        for tile in geom['tiles_info']:
            y,x=tile['offset'];ht,wd=tile['shape']
            data=ds.read(window=Window(x,y,wd,ht));mask=np.isfinite(data[0])&~np.isfinite(data[1])
            before=(pos-dark)*[H,W]-[y,x]
            cells=np.flatnonzero(((before>=0)&(before+[H,W]<=[ht,wd])).all(axis=1))
            covered=np.zeros((ht,wd),bool)
            for k in cells:
                ry,rx=before[k];sl=np.s_[ry:ry+H,rx:rx+W]
                assert np.array_equal(mask[sl],dry[k])
                covered[sl]=True;read[k]=True
            assert np.all(~mask|covered)
            gis_count+=int(mask.sum())
        for k in candidates:
            y,x=np.where(dry[k])
            top=pos[k,0]-.5+y/H;left=pos[k,1]-.5+x/W
            bottom=top+1/H;right=left+1/W
            offset=np.maximum(0.,np.abs(owned-pos[k])-1.)
            current=owned[np.hypot(offset[:,0],offset[:,1])<=cutoff]
            for rr,cc in current:
                v=np.maximum(0,np.maximum(top-(rr+.5),rr-.5-bottom))
                u=np.maximum(0,np.maximum(left-(cc+.5),cc-.5-right))
                distance=np.hypot(v,u);j=int(np.argmin(distance))
                if distance[j]<best:
                    best=float(distance[j]);nearest=dict(new_native_yx=[int(rr),int(cc)],north_arm_native_yx=pos[k].tolist(),
                        north_arm_within_native_yx=[int(y[j]),int(x[j])])
    assert np.all(read) and gis_count==int(dry.sum())==ref['coverage']['dry']['samples']
    assert 0.<best<=cutoff
    shared=sorted({'%d/%d'%tuple(v) for v in (owned//96)}.intersection(ref['physical_blocks']))
    return dict(recommended_vrt=ref['recommended_vrt'],checked_north_arm_gis_dry_samples=gis_count,
           candidate_native_pairs_by_source=len(candidates),exact_minimum_dry_footprint_gap_native=best,
           physical_blocks_in_common=shared,overlap_dry_samples=0,closest_dry_pair=nearest)
