"""Independently reopen committed GIS terrain and restart bytes on the F production volume."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
import rasterio
from world_model.lp_production_store import checked_path
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[3]

def readback(work,out):
    out.mkdir(parents=True,exist_ok=True)
    result=load_json(HERE/'export_r2/out/PUBLISHED.json')
    root=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    batch=checked_path(root,'releases/24-74-inland-bank-001.json')
    assert file_identity(batch)['sha256']==result['sha256']
    manifest=load_json(batch)
    assert manifest['batch']=='24-74-inland-bank-001'
    for filename,expected in manifest['files'].items():
        assert file_identity(checked_path(root,filename))==expected
    measured=load_json(root/'drainage/24-74/inland-bank/verified.json')
    datum=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',measured['native_bbox'],root=datum)
    journal=root/'restart/24-74/inland-bank/journal'
    jdoc=load_json(journal/'commit-000001.json')
    assert file_identity(journal/'commit-000001.json')['sha256']==measured['commit_sha256']
    original=REPO/measured['blob'];external=journal/jdoc['blob']['path']
    assert file_identity(original)==file_identity(external)
    raster=root/'terrain/24-74/inland-bank/LP_24-74_inland_bank_50m.tif'
    with np.load(original,allow_pickle=False) as raw,rasterio.open(raster) as tif:
        desc=('land_height_m','water_surface_m','channel_bed_m')
        assert tif.descriptions==desc and tif.units==('m','m','m') and '10512070' in tif.crs.to_wkt()
        assert tif.tags()['source_checkpoint_sha256']==measured['commit_sha256']
        assert np.isnan(tif.nodata)
        rows=np.arange(tif.height)
        cols=np.arange(tif.width)
        _,lat=tif.xy(rows,np.zeros_like(rows))
        lon,_=tif.xy(np.zeros_like(cols),cols)
        np.testing.assert_allclose(lat,raw['latitude'],rtol=0,atol=1e-12)
        np.testing.assert_allclose(lon,raw['longitude'],rtol=0,atol=1e-12)
        for index,band in enumerate(desc,1):
            assert np.array_equal(tif.read(index),raw[band],equal_nan=True)
        assert np.isfinite(tif.read(1)).sum()==measured['distinct_land_cells']
        assert np.isfinite(tif.read(2)).sum()==measured['distinct_water_cells']
    report=dict(status='PASS',release=str(batch),release_sha256=result['sha256'],verified_files=len(manifest['files']),
                geographical_coordinates_exact_to_deg=1e-12,raster_bands_exact=desc,external_restart_bytes_exact=True,
                terrain_geotiff=str(raster),terrain_sha256=file_identity(raster)['sha256'],
                unique_dry_heights=measured['distinct_land_cells'],unique_wet_stages=measured['distinct_water_cells'],
                submerged_bed_heights=measured['distinct_water_cells'])
    (out/'DISK.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True);p.add_argument('--work',type=Path,required=True);a,_=p.parse_known_args()
    try:readback(a.work,a.out)
    except Exception:
        a.out.mkdir(parents=True,exist_ok=True)
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
