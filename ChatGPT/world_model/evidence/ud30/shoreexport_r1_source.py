"""Install the geographically complete P9 coast and read back every elevation, stage and flow direction."""
import argparse,json,os,tempfile,traceback
from pathlib import Path
import numpy as np
import rasterio
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from export import write

HERE=Path(__file__).resolve().parent

def run(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json');store=Path(policy['destination'])
    vpath=sorted(HERE.glob('shorecheck_r*/out/CHECK.json'))[-1];v=load_json(vpath);assert v['status']=='PASS'
    src=HERE/v['production_inputs'];diag=load_json(src);delta=src.parent/'SHORE.npz';assert file_identity(delta)==v['overlay']==diag['overlay']
    lower=load_json(store/'restart/P9/east-shore/build.json');upper=load_json(store/'restart/P9/upper-hills/build.json')
    a,b,c,d=upper['native_bbox'];ia,ib,ic,id_=lower['inputs']['native_bbox'];f=upper['frame'];bf=lower['frame']
    declared.require_inside('lp',[a,b,c,d],root=root)
    old_parent=store/'terrain/P9/P9-hills-and-east-shore-50m.vrt'
    with rasterio.open(old_parent) as original:
        height,water=original.read()
        profile=dict(driver='GTiff',width=original.width,height=original.height,crs=original.crs,transform=original.transform,
            compress='deflate',tiled=True,blockxsize=256,blockysize=256)
    with np.load(store/'restart/P9/upper-hills/hills.npz') as up:route=up['receiver_code']
    with np.load(store/'restart/P9/east-shore/terrain.npz') as core:core_route=core['receiver_code']
    dy,dx=(ia-a)*f['sub_y'],(ib-b)*f['sub_x']
    view=route[dy:dy+bf['H'],dx:dx+bf['W']];view[core_route<255]=core_route[core_route<255]
    with np.load(delta) as z:
        pos=z['changed_land_flat'];sea=z['new_sea_flat']
        assert np.isfinite(height.ravel()[pos]).all() and np.isnan(water.ravel()[pos]).all()
        height.ravel()[pos]=z['regraded_land_m']
        assert np.isnan(water.ravel()[sea]).all() and np.isnan(height.ravel()[sea]).all()
        water.ravel()[sea]=0.;route.ravel()[z['changed_receiver_flat']]=z['changed_receiver_code']
    assert (np.isfinite(height)&~np.isfinite(water)).sum()==v['distinct_dry_cells']
    assert np.sum(water==0)==v['true_full_native_shoreline_recipient_cells']
    assert np.all(route[np.isfinite(water)&(water==0)]==8)
    geo='terrain/P9/P9-hills-river-and-coast-50m.tif';drain='drainage/P9/P9-hills-river-and-coast-50m.tif'
    path='restart/P9/coastal-joins/';work.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=work) as td:
        temp=Path(td);tif=temp/'height.tif';directions=temp/'receiver.tif';index=temp/'catalog.json'
        with rasterio.open(tif,'w',**profile,count=2,dtype='float64',predictor=3,nodata=np.nan) as ds:
            for i,(name,array) in enumerate((('terrain_m',height),('water_surface_m',water)),1):
                ds.write(array,i);ds.set_band_description(i,name);ds.set_band_unit(i,'m')
            ds.update_tags(basin='P9',role='Combined active river, all verified upper hills and actual coastal face stages',
                vertical_datum='Cearoi mean sea level',offshore_bed='unresolved outside the original receiving river mouth')
        with rasterio.open(directions,'w',**profile,count=1,dtype='uint8',nodata=255) as ds:
            ds.write(route,1);ds.set_band_description(1,'downstream_fine_cell')
            ds.update_tags(direction_codes='0=N,1=W,2=E,3=S,4=NW,5=NE,6=SW,7=SE,8=marine terminal,255=outside')
        spec=dict(active_p9_terrain=geo,active_p9_drainage=drain,active_tributary_profiles=path+'tributaries.json',
            previous_assembled_hills='terrain/P9/P9-hills-and-east-shore-50m.vrt',
            receiving_shore_edits=path+'shore.npz',original_inner_release='releases/p9-east-shore-hill-valley-001.json',
            original_upper_release='releases/p9-east-shore-upper-hills-001.json',
            offshore_scope='Marine surface samples at zero on the adjacent registered native coast; extend the coastal bed from its separate shelf controls.')
        write(index,spec)
        names={geo:tif,drain:directions,**{path+k:p for k,p in [('shore.npz',delta),('geometry.json',src),('verification.json',vpath),
            ('tributaries.json',vpath.parent/'TRIBUTARIES.json'),('catalog.json',index)]}}
        summary=dict(active_p9_terrain=geo,active_p9_drainage=drain,catalog=path+'catalog.json',
            corrected_dry_elevations=diag['changed_dry'],new_dry_samples=0,true_coast_marine_stage_samples=v['true_full_native_shoreline_recipient_cells'],
            east_shore_source_starts=v['all_original_basin_dry_starts_to_signed_mouth'],fine_source_river_starts=v['all_freshwater_starts_to_signed_mouth'],
            source_instance='P9',dry_at_other_coast=v['dry_donors_to_other_coast'],geographic_coverage='Included once in original inner and upper hill releases')
        receipt=publish(store,'p9-all-hills-actual-coast-001',{n:(p,file_identity(p)) for n,p in names.items()},summary,policy,work)
        for n,identity in load_json(store/receipt['manifest'])['files'].items():assert file_identity(store/n)==identity
        with rasterio.open(store/geo) as ds,rasterio.open(store/drain) as df:
            assert ds.transform==df.transform and ds.crs==df.crs and '10512070' in ds.crs.to_wkt()
            assert ds.descriptions==('terrain_m','water_surface_m') and ds.units==('m','m')
            assert np.array_equal(ds.read(1),height,equal_nan=True) and np.array_equal(ds.read(2),water,equal_nan=True)
            assert np.array_equal(df.read(1),route)
        write(out/'PUBLISHED.json',dict(status='PASS',receipt=receipt,summary=summary,read_all_terrain_water_and_drains=True))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    try:run(a.work,a.out)
    except Exception:
        a.out.mkdir(exist_ok=True,parents=True);(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
