"""Install the independently verified P9 land, stream and restart terrain at native fine spacing."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import Affine
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
CRS_WKT='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'
BANDS=('terrain_m','water_surface_m')

def write(path,doc):
    path.write_text(json.dumps(doc,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def run(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json');store=Path(policy['destination'])
    verified=sorted(HERE.glob('check_r*/out/VERIFIED.json'))[-1];v=load_json(verified)
    build=HERE/v['build'];b=load_json(build);assert b['grade_lifts']==0 and v['status']=='PASS'
    declared.require_inside('lp',b['inputs']['native_bbox'],root=root)
    journal=build.parent/'TERRAIN.npz';assert file_identity(journal)==v['source']==b['terrain']
    geo='terrain/P9/east-shore/P9-hill-valley-50m.tif'
    rec='drainage/P9/east-shore/P9-receivers-50m.tif'
    prefix='restart/P9/east-shore/'
    out.mkdir(exist_ok=True,parents=True);work.mkdir(exist_ok=True,parents=True)
    frame=b['frame']
    transform=Affine(frame['dlon_deg'],0,frame['lon_w'],0,-frame['dlat_deg'],frame['lat_n'])
    with tempfile.TemporaryDirectory(dir=work) as folder:
        temp=Path(folder);tif=temp/'valley.tif';directions=temp/'receivers.tif'
        common=dict(driver='GTiff',height=frame['H'],width=frame['W'],transform=transform,crs=CRS.from_wkt(CRS_WKT),
            compress='deflate',tiled=True,blockxsize=256,blockysize=256)
        with np.load(journal) as z:
            with rasterio.open(tif,'w',**common,count=2,dtype='float64',predictor=3,nodata=np.nan) as ds:
                for i,k in enumerate(BANDS,1):
                    ds.write(z[k],i);ds.set_band_description(i,k);ds.set_band_unit(i,'m')
                ds.update_tags(district='LP-4 fin-and-valley country',basin='P9',vertical_datum='Cearoi mean sea level',
                    source=build.as_posix().split('/evidence/')[-1],build_hash=file_identity(build)['sha256'])
            with rasterio.open(directions,'w',**common,count=1,dtype='uint8',nodata=255) as ds:
                ds.write(z['receiver_code'],1);ds.set_band_description(1,'downstream_fine_cell')
                ds.update_tags(direction_codes='0=N,1=W,2=E,3=S,4=NW,5=NE,6=SW,7=SE,8=marine terminal,255=outside')
        index=temp/'index.json'
        write(index,dict(elevation_and_water=geo,receiver_grid=rec,journal=prefix+'terrain.npz',
            source_controls=prefix+'native-inputs.npz',resolved_rulings=prefix+'geography.json',
            verified_build=prefix+'verified.json',source_ruling='R127-1 P9 east coast',
            scope='P9 receiving stream and adjoining LP-4 hill-valley. Remaining source ranges and uplands require their own terrain.',
            native_bbox=b['inputs']['native_bbox'],source_yx=b['inputs']['source_yx'],receiving_sea_yx=v['native_east_shore']))
        files={geo:tif,rec:directions,prefix+'terrain.npz':journal,prefix+'native-inputs.npz':HERE/'census_r1/out/CONTROLS.npz',
               prefix+'geography.json':HERE/'census_r1/out/GEOGRAPHY.json',prefix+'build.json':build,prefix+'verified.json':verified,
               prefix+'index.json':index}
        summary=dict(**{k:v[k] for k in ('dry_samples_by_block','dry_area_by_block_km2','dry_area_km2','source_water_m','water_samples','native_east_shore')},
            dry_samples=v['raw_drained_dry'],verified_tiles=1,reach_km=b['reach_m']/1000.,marine_terminals=v['actual_marine_terminal_count'],
            terrain=geo,drainage=rec,catalog=prefix+'index.json')
        receipt=publish(store,'p9-east-shore-hill-valley-001',{k:(p,file_identity(p)) for k,p in files.items()},summary,policy,work)
        manifest=load_json(store/receipt['manifest'])
        for k,i in manifest['files'].items():assert file_identity(store/k)==i
        with rasterio.open(store/geo) as ds,rasterio.open(store/rec) as flows,np.load(store/(prefix+'terrain.npz')) as z:
            assert ds.crs==flows.crs and ds.descriptions==BANDS and ds.units==('m','m') and ds.transform==flows.transform
            for i,k in enumerate(BANDS,1):
                assert np.array_equal(ds.read(i),z[k],equal_nan=True)
            assert np.array_equal(flows.read(1),z['receiver_code'])
            x,y=ds.xy([0,frame['H']-1],[0,frame['W']-1])
            assert np.allclose(x,z['longitude'][[0,-1]],rtol=0,atol=1e-10) and np.allclose(y,z['latitude'][[0,-1]],rtol=0,atol=1e-10)
            for _,window in ds.block_windows(1):
                assert ds.read(1,window=window).shape==flows.read(1,window=window).shape
        write(out/'PUBLISHED.json',dict(status='PASS',receipt=receipt,summary=summary,all_installed_bands_reopened=True))

if __name__=='__main__':
    import traceback
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    try:run(a.work,a.out)
    except Exception:
        a.out.mkdir(exist_ok=True,parents=True);(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
