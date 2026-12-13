"""Install the verified river-bank DEM, hydraulic bands and exact restart in the shared LP store."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import Affine
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[3]
PLAN=HERE/'plan_r2/out/FRAME.json'
PLAN_SHA='a55f55a31954f1619ce92be7e8ce98724b47b92250e36b29e58c2a6d9113290c'
CHECK=HERE/'check_r4/out/CHECK.json'
CHECK_SHA='9799178c4c1c5d57cd84e21d2af5b6d86c96b3351cad8898ec0098fb71ac1ed6'
BATCH='24-74-inland-bank-001'
RASTER='terrain/24-74/inland-bank/LP_24-74_inland_bank_50m.tif'
RESTART='restart/24-74/inland-bank/journal'
BANDS=('land_height_m','water_surface_m','channel_bed_m')
CRS_WKT='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'
POLICY=HERE.parent/'rg28/EXTERNAL_RETENTION.json'

def checked_sha(path,expected):
    assert file_identity(path)['sha256']==expected

def run(work,out):
    out.mkdir(parents=True,exist_ok=True)
    work.mkdir(parents=True,exist_ok=True)
    checked_sha(CHECK,CHECK_SHA)
    data=load_json(CHECK)
    assert data['status']=='PASS' and data['exact_fresh_resume'] and all(data['plain_in_range'].values())
    declared.require_inside('lp',data['native_bbox'],root=Path(os.environ['CEAROI_ROOT']))
    journal=REPO/data['journal']
    commit=journal/'commit-000001.json';blob=REPO/data['blob']
    checked_sha(commit,data['commit_sha256']);checked_sha(blob,data['blob_sha256']);checked_sha(PLAN,PLAN_SHA)
    frame=data['frame'];h,w=frame['H'],frame['W']
    tr=Affine(frame['dlon_deg'],0.,frame['lon_w'],0.,-frame['dlat_deg'],frame['lat_n'])
    raster=work/'inland-bank.tif'
    with np.load(blob,allow_pickle=False) as z,rasterio.open(raster,'w',driver='GTiff',height=h,width=w,count=len(BANDS),dtype='float64',
          transform=tr,crs=CRS.from_wkt(CRS_WKT),nodata=np.nan,tiled=True,blockysize=64,blockxsize=64,compress='deflate',predictor=3) as dst:
        for i,name in enumerate(BANDS,1):
            dst.write(z[name],i)
            dst.set_band_description(i,name);dst.set_band_unit(i,'m')
        dst.update_tags(planet_radius_m='10512070',vertical_datum='Cearoi planetary mean sea level',
                        source_lake_stage_m=str(data['absolute_source_lake_stage_m']),dry_nodata='mapped water',
                        water_nodata='mapped land',channel_bed_nodata='mapped land',source_checkpoint_sha256=data['commit_sha256'])
    summary=dict(sheet='LP',block='24/74',dimensions=[h,w],dry_samples=data['distinct_land_cells'],water_samples=data['distinct_water_cells'],
                 dry_area_km2=data['dry_area_km2'],water_stage_up_down_m=data['water_stage_up_down_m'],bed_up_down_m=data['bed_up_down_m'],
                 four_plain_measures_pass=True,fresh_restart_exact=True)
    paths={RASTER:raster,RESTART+'/commit-000001.json':commit,RESTART+'/'+blob.relative_to(journal).as_posix():blob,
           'drainage/24-74/inland-bank/verified.json':CHECK,'restart/24-74/inland-bank/physical-frame.json':PLAN}
    files={destination:(source,file_identity(source)) for destination,source in paths.items()}
    policy=load_json(POLICY)
    receipt=publish(Path(policy['destination']),BATCH,files,summary,policy,work)
    (out/'PUBLISHED.json').write_text(json.dumps(dict(status='PASS',**receipt,**summary),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--work',type=Path,required=True);a,_=p.parse_known_args()
    try:run(a.work,a.out)
    except Exception:
        a.out.mkdir(parents=True,exist_ok=True)
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
