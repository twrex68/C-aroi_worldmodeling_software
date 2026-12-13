"""Replace the erroneous lake fringe in the one prior-unissued native dry cell."""
import os
import tempfile
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window
from scipy.spatial import cKDTree
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch,write,POLICY
from world_model.lp_production_store import publish
from world_model.safe_io import load_json,file_identity
from export import vrt,codes

HERE=Path(__file__).resolve().parent
OLD='northeastern-drawn-river/north-arm-v2'
NEW='northeastern-drawn-river/north-arm-v2-shore-mask'
BATCH='northeastern-divergent-north-arm-v2-registered-lake-shore'
CELL=np.array([2034,6410])


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);store=Path(policy['destination'])
    old=load_json(HERE/'export_r2/out/PUBLISHED.json');receipt=old['release']
    assert file_identity(store/receipt['manifest'])['sha256']==receipt['sha256']
    source=load_json(store/receipt['manifest'])
    pack=f'restart/{OLD}/terrain.npz';assert file_identity(store/pack)==source['files'][pack]
    with np.load(store/pack) as f:
        p=f['coords'];z=f['ground_or_bed_m'];w=f['stage_m'];occ=f['sea_wet'];lake=f['lake_wet'];div=f['subdivisions']
        lat,lon,dy,dx=f['transform']
    sy,sx=div;lo=p.min(axis=0);hi=p.max(axis=0)+1;k=int(np.flatnonzero((p==CELL).all(axis=1))[0])
    assert int(lake[k,sy//2,sx//2])==1 and not occ[k].any()
    with np.load(HERE/'survey_r1/out/CONTROL.npz') as f:
        i,j=CELL-f['bbox'][:2]
        assert f['cls'][i,j]==12 and not f['old_water'][i,j] and not f['prior_land'][i,j] and not f['rift'][i,j]
    census=load_json(HERE/'census_r4/out/CENSUS.json')
    assert census['native_shore_margin_exceptions'][0]['native_yx']==CELL.tolist()
    # Withhold the unissued bank and erroneous lake fringe only inside the registered dry source cell.
    remove=lake[k].copy()
    dry_removed=np.isfinite(z[k])&~np.isfinite(w[k])
    held=remove|dry_removed
    assert remove.any() and np.all(np.isfinite(w[k])==remove)
    yy,xx=np.where(held);yx=CELL+np.stack(((yy-sy//2)/sy,(xx-sx//2)/sx),axis=1)
    with np.load(store/f'drainage/{OLD}/fitted-grade.npz') as f:
        axis=f['yx'];width=f['half_width_m'];s=f['measure'];scale=f['scale']
    dist,j=cKDTree(axis*scale).query(yx*scale)
    clearance=dist-width[j]*1.085
    assert clearance.min()>0.
    before_dry=int((np.isfinite(z[k])&~np.isfinite(w[k])).sum())
    z[k,held]=np.nan;w[k,held]=np.nan;lake[k,remove]=False
    wet=np.isfinite(w);dry=np.isfinite(z)&~wet
    ns=10512070*np.radians(-dy/sy);ew=10512070*np.cos(np.radians(lat+p[:,0]*dy))*np.radians(dx/sx)
    wc=codes(np.where(lake,np.nan,w),occ,p,ns,ew)
    bc=codes(np.where(wet,w,z),wet,p,ns,ew)
    lat_fine=lat+CELL[0]*dy+(np.arange(sy)-sy//2)*dy/sy
    ar=10512.070**2*np.radians(dx/sx)*(np.sin(np.radians(lat_fine-dy/sy/2))-np.sin(np.radians(lat_fine+dy/sy/2)))
    retired=float(np.sum(remove.sum(axis=1)*ar));retired_dry=float(np.sum(dry_removed.sum(axis=1)*ar))
    import copy
    areas=copy.deepcopy(old['areas']);by=copy.deepcopy(old['physical_blocks'])
    block='/'.join(map(str,CELL//96))
    for rec in (areas['wet'],areas['lake'],by[block]['wet']):
        rec['samples']-=int(remove.sum());rec['area_km2']-=retired
    for row in (areas['dry'],by[block]['dry']):
        row['samples']-=int(dry_removed.sum());row['area_km2']-=retired_dry
    assert areas['wet']['samples']==wet.sum() and areas['dry']['samples']==dry.sum()
    with tempfile.TemporaryDirectory(dir=args.work) as temporary:
        work=Path(temporary);geom=load_json(store/f'restart/{OLD}/geometry.json')
        tiles=[];files={};matched=0
        origin=(CELL-lo)*div
        for item in geom['tiles_info']:
            it=dict(item);a=np.array(it['offset']);size=np.array(it['shape'])
            if ((origin>=a)&(origin+div<=a+size)).all():
                matched+=1;tile=work/it['name'];oldtile=store/f'water/{OLD}'/it['name']
                with rasterio.open(oldtile) as ds:
                    data=ds.read();y,x=origin-a
                    before=data.copy()
                    data[0,y:y+sy,x:x+sx][held]=np.nan;data[1,y:y+sy,x:x+sx][remove]=np.nan
                    changed=np.isfinite(before)!=np.isfinite(data)
                    assert changed.sum()==remove.sum()+held.sum()
                    with rasterio.open(tile,'w',**ds.profile) as out:
                        out.write(data);out.update_tags(**ds.tags())
                        for num in (1,2):out.set_band_description(num,ds.descriptions[num-1]);out.set_band_unit(num,'m')
                files[f'water/{NEW}/{tile.name}']=(tile,file_identity(tile))
            else:it['name']='../north-arm-v2/'+it['name']
            tiles.append(it)
        assert matched==1
        with rasterio.open(store/old['vrt']) as ds:aff=ds.transform;shape=(ds.height,ds.width)
        v=work/'river-and-banks.vrt';vrt(v,aff,shape,tiles)
        dest=f'water/{NEW}/river-and-banks.vrt';files[dest]=(v,file_identity(v))
        dirs=work/'receivers.npz';np.savez_compressed(dirs,coords=p,channel_to_sea=wc,bank_to_water=bc)
        files[f'drainage/{NEW}/receivers.npz']=(dirs,file_identity(dirs))
        restore=work/'single-cell.npz';np.savez_compressed(restore,native_cell=CELL,remove_lake_wet=remove,held_dry=dry_removed,subdivisions=div)
        files[f'restart/{NEW}/single-cell.npz']=(restore,file_identity(restore))
        summary=dict(vrt=dest,base_manifest=receipt['manifest'],base_manifest_identity=file_identity(store/receipt['manifest']),base_restart=pack,
               source_mask='class 12 dry with zero previous issued ground at this location',original_native_cell=CELL.tolist(),
               masked_lake_samples=int(remove.sum()),masked_lake_km2=retired,retained_dry_in_cell=0,held_new_bank_fine=before_dry,held_new_bank_area_km2=retired_dry,
               minimum_distance_to_fitted_axis_m=float(dist.min()),minimum_clearance_from_wider_modeled_bank_m=float(clearance.min()),
               all_wet_and_dry_route=True,areas=areas,physical_blocks=by,unchanged_source_geotiffs=len(tiles)-1,replaced_source_geotiffs=1,
               grade_guide_km=census['registered_grade_chainage_km'],fitted_centerline_km=census['fitted_centerline_km'])
        record=work/'correction.json';write(record,summary);files[f'restart/{NEW}/correction.json']=(record,file_identity(record))
        release=publish(store,BATCH,files,summary,policy,work)
    write(args.out/'CORRECTION.json',dict(status='PASS',release=release,**summary))


if __name__=='__main__':dispatch(main)
